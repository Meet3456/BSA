import argparse
import json
import os
import sys
import time
from io import BytesIO
from typing import Any, Dict, List, Optional, Tuple

import requests


class AzureDIError(Exception):
    pass


def _read_bytes(path: str) -> bytes:
    try:
        with open(path, "rb") as f:
            return f.read()
    except Exception as e:
        raise AzureDIError(f"Failed to read file: {path}: {e}") from e


def _mkdir_parent(path: str) -> None:
    try:
        d = os.path.dirname(os.path.abspath(path))
        if d:
            os.makedirs(d, exist_ok=True)
    except Exception as e:
        raise AzureDIError(f"Failed to create output directory for: {path}: {e}") from e


def _write_json(path: str, obj: Any) -> None:
    _mkdir_parent(path)
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
    except Exception as e:
        raise AzureDIError(f"Failed to write JSON: {path}: {e}") from e


def _guess_content_type(path: str) -> str:
    p = path.lower().strip()
    if p.endswith(".pdf"):
        return "application/pdf"
    if p.endswith(".tif") or p.endswith(".tiff"):
        return "image/tiff"
    if p.endswith(".png"):
        return "image/png"
    if p.endswith(".jpg") or p.endswith(".jpeg"):
        return "image/jpeg"
    if p.endswith(".bmp"):
        return "image/bmp"
    return "application/octet-stream"


def _session(http_timeout_s: int) -> requests.Session:
    s = requests.Session()
    adapter = requests.adapters.HTTPAdapter(pool_connections=20, pool_maxsize=20, max_retries=0)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    old_request = s.request

    def request_with_timeout(*args, **kwargs):
        if "timeout" not in kwargs:
            kwargs["timeout"] = http_timeout_s
        return old_request(*args, **kwargs)

    s.request = request_with_timeout
    return s


def _post_analyze(session: requests.Session, analyze_url: str, api_key: str, data: bytes, content_type: str) -> str:
    headers = {"Ocp-Apim-Subscription-Key": api_key, "Content-Type": content_type}
    try:
        r = session.post(analyze_url, headers=headers, data=data)
    except requests.RequestException as e:
        raise AzureDIError(f"Analyze request failed: {e}") from e

    if r.status_code == 202:
        op = r.headers.get("operation-location") or r.headers.get("Operation-Location")
        if not op:
            raise AzureDIError("Analyze returned 202 but missing operation-location header.")
        return op

    detail: Any
    try:
        detail = r.json()
    except Exception:
        detail = r.text[:2000] if r.text else None
    raise AzureDIError(f"Analyze returned status {r.status_code}. Details: {detail}")


def _poll(session: requests.Session, operation_url: str, api_key: str, interval_s: float, timeout_s: int) -> Dict[str, Any]:
    headers = {"Ocp-Apim-Subscription-Key": api_key}
    t0 = time.time()
    last: Any = None

    while True:
        if time.time() - t0 > timeout_s:
            raise AzureDIError(f"Polling timed out after {timeout_s}s. Last payload: {last}")

        try:
            r = session.get(operation_url, headers=headers)
        except requests.RequestException as e:
            raise AzureDIError(f"Polling request failed: {e}") from e

        if r.status_code != 200:
            detail: Any
            try:
                detail = r.json()
            except Exception:
                detail = r.text[:2000] if r.text else None
            raise AzureDIError(f"Polling returned status {r.status_code}. Details: {detail}")

        try:
            payload = r.json()
        except Exception as e:
            raise AzureDIError(f"Polling returned non-JSON: {e}") from e

        last = payload
        if not isinstance(payload, dict):
            raise AzureDIError(f"Unexpected polling payload type: {type(payload)}")

        status = payload.get("status")
        if status == "succeeded":
            return payload
        if status in ("failed", "canceled"):
            raise AzureDIError(f"Analyze did not succeed. Payload: {payload}")

        time.sleep(interval_s)


def _get_analyze_result(payload: Dict[str, Any]) -> Dict[str, Any]:
    ar = payload.get("analyzeResult")
    if not isinstance(ar, dict):
        raise AzureDIError("Missing analyzeResult in Azure response.")
    return ar


def _poly_to_bbox(poly: List[Any]) -> Optional[Tuple[float, float, float, float]]:
    if not isinstance(poly, list) or len(poly) < 8:
        return None
    xs: List[float] = []
    ys: List[float] = []
    i = 0
    while i + 1 < len(poly):
        try:
            xs.append(float(poly[i]))
            ys.append(float(poly[i + 1]))
        except Exception:
            return None
        i += 2
    if not xs or not ys:
        return None
    return min(xs), min(ys), max(xs), max(ys)


def _merge_bbox(a: Tuple[float, float, float, float], b: Tuple[float, float, float, float]) -> Tuple[float, float, float, float]:
    return min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])


def _build_span_ranges(spans: Any) -> List[Tuple[int, int]]:
    out: List[Tuple[int, int]] = []
    if not isinstance(spans, list):
        return out
    for sp in spans:
        if not isinstance(sp, dict):
            continue
        off = sp.get("offset")
        ln = sp.get("length")
        if isinstance(off, int) and isinstance(ln, int) and ln > 0 and off >= 0:
            out.append((off, off + ln))
    return out


def _ranges_overlap(a: Tuple[int, int], b: Tuple[int, int]) -> bool:
    return a[0] < b[1] and b[0] < a[1]


def _collect_page_geometry(ar: Dict[str, Any], pdf_page_count: int, pdf_sizes: List[Tuple[float, float]]) -> List[Dict[str, Any]]:
    pages = ar.get("pages")
    if not isinstance(pages, list) or not pages:
        raise AzureDIError("Missing pages[] in analyzeResult; cannot map to PDF for highlighting.")

    geom: List[Dict[str, Any]] = []
    for idx in range(pdf_page_count):
        pg = pages[idx] if idx < len(pages) and isinstance(pages[idx], dict) else None
        pdf_w, pdf_h = pdf_sizes[idx]
        if not isinstance(pg, dict):
            geom.append({"scale_x": 1.0, "scale_y": 1.0, "pdf_w": pdf_w, "pdf_h": pdf_h, "page_number": idx + 1})
            continue

        w = pg.get("width")
        h = pg.get("height")
        if not isinstance(w, (int, float)) or not isinstance(h, (int, float)) or w <= 0 or h <= 0:
            geom.append({"scale_x": 1.0, "scale_y": 1.0, "pdf_w": pdf_w, "pdf_h": pdf_h, "page_number": idx + 1})
            continue

        geom.append(
            {
                "scale_x": float(pdf_w) / float(w),
                "scale_y": float(pdf_h) / float(h),
                "pdf_w": pdf_w,
                "pdf_h": pdf_h,
                "page_number": idx + 1,
            }
        )
    return geom


def _extract_words_with_spans(ar: Dict[str, Any]) -> List[Dict[str, Any]]:
    pages = ar.get("pages")
    if not isinstance(pages, list):
        return []

    out: List[Dict[str, Any]] = []
    for pg in pages:
        if not isinstance(pg, dict):
            continue
        page_number = pg.get("pageNumber")
        if not isinstance(page_number, int):
            continue

        words = pg.get("words")
        if isinstance(words, list):
            for w in words:
                if not isinstance(w, dict):
                    continue
                poly = w.get("polygon")
                bbox = _poly_to_bbox(poly) if isinstance(poly, list) else None
                span = w.get("span")
                if bbox and isinstance(span, dict):
                    off = span.get("offset")
                    ln = span.get("length")
                    if isinstance(off, int) and isinstance(ln, int) and ln > 0 and off >= 0:
                        out.append({"page": page_number, "range": (off, off + ln), "bbox": bbox})
    return out


def _extract_lines_with_spans(ar: Dict[str, Any]) -> List[Dict[str, Any]]:
    pages = ar.get("pages")
    if not isinstance(pages, list):
        return []

    out: List[Dict[str, Any]] = []
    for pg in pages:
        if not isinstance(pg, dict):
            continue
        page_number = pg.get("pageNumber")
        if not isinstance(page_number, int):
            continue

        lines = pg.get("lines")
        if isinstance(lines, list):
            for ln in lines:
                if not isinstance(ln, dict):
                    continue
                poly = ln.get("polygon")
                bbox = _poly_to_bbox(poly) if isinstance(poly, list) else None
                spans = _build_span_ranges(ln.get("spans"))
                if bbox and spans:
                    for r in spans:
                        out.append({"page": page_number, "range": r, "bbox": bbox})
    return out


def _paragraph_bboxes_by_page(ar: Dict[str, Any]) -> Dict[int, List[Tuple[float, float, float, float]]]:
    paragraphs = ar.get("paragraphs")
    if not isinstance(paragraphs, list) or not paragraphs:
        raise AzureDIError("Missing paragraphs[] in analyzeResult; cannot highlight by sentence blocks from Azure JSON.")

    words = _extract_words_with_spans(ar)
    items = words
    if not items:
        items = _extract_lines_with_spans(ar)
    if not items:
        raise AzureDIError("Azure JSON does not contain word spans or line spans; cannot map paragraph spans to page geometry.")

    out: Dict[int, List[Tuple[float, float, float, float]]] = {}

    for p in paragraphs:
        if not isinstance(p, dict):
            continue
        pranges = _build_span_ranges(p.get("spans"))
        if not pranges:
            continue

        per_page_bbox: Dict[int, Tuple[float, float, float, float]] = {}
        for it in items:
            ir = it.get("range")
            ip = it.get("page")
            ib = it.get("bbox")
            if not isinstance(ip, int) or not isinstance(ir, tuple) or not isinstance(ib, tuple):
                continue
            hit = False
            for pr in pranges:
                if _ranges_overlap(pr, ir):
                    hit = True
                    break
            if not hit:
                continue

            if ip in per_page_bbox:
                per_page_bbox[ip] = _merge_bbox(per_page_bbox[ip], ib)
            else:
                per_page_bbox[ip] = ib

        for pg_num, bb in per_page_bbox.items():
            out.setdefault(pg_num, []).append(bb)

    if not out:
        raise AzureDIError("Could not derive any paragraph bounding boxes from Azure JSON.")
    return out


def _make_overlay_pdf_for_page(
    pdf_w: float,
    pdf_h: float,
    bboxes: List[Tuple[float, float, float, float]],
    scale_x: float,
    scale_y: float,
) -> bytes:
    try:
        from reportlab.pdfgen import canvas
    except Exception as e:
        raise AzureDIError("Missing dependency 'reportlab'. Install: pip install reportlab") from e

    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=(pdf_w, pdf_h))
    c.setStrokeColorRGB(1, 0, 0)
    c.setLineWidth(1)

    for (x0, y0, x1, y1) in bboxes:
        rx0 = x0 * scale_x
        rx1 = x1 * scale_x
        ry0 = y0 * scale_y
        ry1 = y1 * scale_y

        px = min(rx0, rx1)
        pw = abs(rx1 - rx0)

        py = pdf_h - max(ry0, ry1)
        ph = abs(ry1 - ry0)

        if pw > 0 and ph > 0:
            c.rect(px, py, pw, ph, fill=0, stroke=1)

    c.showPage()
    c.save()
    buf.seek(0)
    return buf.read()


def _highlight_pdf_sentences(input_pdf: str, payload: Dict[str, Any], output_pdf: str) -> None:
    try:
        from PyPDF2 import PdfReader, PdfWriter
    except Exception as e:
        raise AzureDIError("Missing dependency 'PyPDF2'. Install: pip install PyPDF2") from e

    ar = _get_analyze_result(payload)

    try:
        reader = PdfReader(input_pdf)
    except Exception as e:
        raise AzureDIError(f"Failed to read input PDF: {input_pdf}: {e}") from e

    pdf_sizes: List[Tuple[float, float]] = []
    for p in reader.pages:
        try:
            pdf_sizes.append((float(p.mediabox.width), float(p.mediabox.height)))
        except Exception:
            pdf_sizes.append((595.0, 842.0))

    geom = _collect_page_geometry(ar, len(reader.pages), pdf_sizes)
    page_to_bboxes = _paragraph_bboxes_by_page(ar)

    writer = PdfWriter()

    for idx, page in enumerate(reader.pages):
        g = geom[idx]
        page_num = g["page_number"]
        bboxes = page_to_bboxes.get(page_num, [])
        if bboxes:
            overlay_bytes = _make_overlay_pdf_for_page(
                g["pdf_w"],
                g["pdf_h"],
                bboxes,
                g["scale_x"],
                g["scale_y"],
            )
            overlay_reader = PdfReader(BytesIO(overlay_bytes))
            overlay_page = overlay_reader.pages[0]
            try:
                page.merge_page(overlay_page)
            except Exception as e:
                raise AzureDIError(f"Failed to merge overlay on page {page_num}: {e}") from e

        writer.add_page(page)

    _mkdir_parent(output_pdf)
    try:
        with open(output_pdf, "wb") as f:
            writer.write(f)
    except Exception as e:
        raise AzureDIError(f"Failed to write output PDF: {output_pdf}: {e}") from e


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--analyze-url", required=True)
    ap.add_argument("--api-key", required=True)
    ap.add_argument("--input-pdf", required=True)
    ap.add_argument("--raw-json-out", required=True)
    ap.add_argument("--red-pdf-out", required=True)
    ap.add_argument("--poll-interval", type=float, default=1.2)
    ap.add_argument("--poll-timeout", type=int, default=240)
    ap.add_argument("--http-timeout", type=int, default=60)
    args = ap.parse_args()

    analyze_url = (args.analyze_url or "").strip()
    api_key = (args.api_key or "").strip()
    if not analyze_url:
        raise AzureDIError("Empty --analyze-url")
    if not api_key:
        raise AzureDIError("Empty --api-key")

    data = _read_bytes(args.input_pdf)
    content_type = _guess_content_type(args.input_pdf)

    s = _session(args.http_timeout)
    op_url = _post_analyze(s, analyze_url, api_key, data, content_type)
    payload = _poll(s, op_url, api_key, args.poll_interval, args.poll_timeout)

    _write_json(args.raw_json_out, payload)
    _highlight_pdf_sentences(args.input_pdf, payload, args.red_pdf_out)

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AzureDIError as e:
        sys.stderr.write(str(e) + "\n")
        sys.exit(2)
    except KeyboardInterrupt:
        sys.stderr.write("Interrupted.\n")
        sys.exit(130)