import argparse
import csv
import pandas as pd
import json
import logging
import os
import sys
from typing import Any, Dict, List, Optional, Tuple

logging.basicConfig(
    level=os.getenv("LOGLEVEL", "INFO"),
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("bsa")

CANON_ALLOWED = {"date", "particulars", "type", "debit", "credit", "balance", "amt", "indicator"}
from utils.config import headers_lookup

# headers_lookup = {
#     "tran date": "date",
#     "transaction date": "date",
#     "date": "date",
#     "txn date": "date",
#     "# transaction": "date",
#     "# transaction date": "date",
#     "date mode**": "date",
#     "particulars": "particulars",
#     "transaction particulars": "particulars",
#     "description": "particulars",
#     "narration": "particulars",
#     "transaction details": "particulars",
#     "remarks": "particulars",
#     "transaction remarks": "particulars",
#     "details": "particulars",
#     "transaction description": "particulars",
#     "transactions": "particulars",
#     "payment type and details": "particulars",
#     "transaction": "particulars",
#     "text": "particulars",
#     "type": "type",
#     "transaction type": "type",
#     "dr/cr": "indicator",
#     "cr/dr": "indicator",
#     "debit": "debit",
#     "debits": "debit",
#     "withdrawal amt.": "debit",
#     "withdrawal": "debit",
#     "withdrawals": "debit",
#     "withdrawal (dr)": "debit",
#     "withdrawal(dr)": "debit",
#     "debit amount": "debit",
#     "payments": "debit",
#     "money out £": "debit",
#     "amount (dr)": "debit",
#     "out": "debit",
#     "out (£)": "debit",
#     "withdrawn(€)": "debit",
#     "withdrawn(£)": "debit",
#     "paid out(€)": "debit",
#     "paid out(£)": "debit",
#     "paidout(€)": "debit",
#     "paidout(£)": "debit",
#     "credit": "credit",
#     "credits": "credit",
#     "deposit amt.": "credit",
#     "deposit": "credit",
#     "deposits": "credit",
#     "deposit (cr)": "credit",
#     "deposit(cr)": "credit",
#     "credit amount": "credit",
#     "money in £": "credit",
#     "amount (cr)": "credit",
#     "in": "credit",
#     "in (£)": "credit",
#     "paid in(€)": "credit",
#     "paid in(£)": "credit",
#     "paidin(€)": "credit",
#     "paidin(£)": "credit",
#     "balance £": "balance",
#     "balance": "balance",
#     "closing balance": "balance",
#     "balance(€)": "balance",
#     "balance(£)": "balance",
#     "withdrawal (dr)/ deposit (cr)": "amt",
#     "amount": "amt",
#     "end of day account balance": "balance",
#     "money out £": "debit",
#     "money in £": "credit",
#     "Date (UTC)": "date",

#     "description opening balance": "particulars",
#     "Created on" : "date",
#     "Value date" : "date"
# }

class TableExtractError(Exception):
    pass

def _read_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        obj = json.load(f)
    if not isinstance(obj, dict):
        raise TableExtractError("Azure JSON root is not an object.")
    return obj

def _mkdir_parent(path: str):
    d = os.path.dirname(os.path.abspath(path))
    if d:
        os.makedirs(d, exist_ok=True)

def _poly_to_bbox(poly: Any):
    if not isinstance(poly, list) or len(poly) < 8:
        return None
    xs = []
    ys = []
    for i in range(0, len(poly), 2):
        xs.append(float(poly[i]))
        ys.append(float(poly[i + 1]))
    return (min(xs), min(ys), max(xs), max(ys))

def _cell_page_bbox(cell: Dict[str, Any]):
    brs = cell.get("boundingRegions")
    if not isinstance(brs, list) or not brs:
        return None, None
    br = brs[0]
    p = br.get("pageNumber")
    poly = br.get("polygon")
    bbox = _poly_to_bbox(poly)
    return p if isinstance(p, int) else None, bbox

def _normalize_key(s: str) -> str:
    s = (s or "").strip().lower()
    if not s:
        return ""
    remove = " \t\r\n\u00a0()[]{}<>:;,.|/\\-_\"'`~!@#$%^&*+=?£€"
    tbl = str.maketrans("", "", remove)
    return s.translate(tbl)

_HEADERS_NORM = {_normalize_key(k): v for k, v in headers_lookup.items()}

def _canon(text: str) -> Optional[str]:
    nk = _normalize_key(text)
    if not nk:
        return None
    out = _HEADERS_NORM.get(nk)
    if out is None:
        return None
    if out not in CANON_ALLOWED:
        return None
    return out

def _group_rows(cells: List[Dict[str, Any]]):
    out: Dict[int, List[Dict[str, Any]]] = {}
    for c in cells:
        ri = c.get("rowIndex")
        if isinstance(ri, int):
            out.setdefault(ri, []).append(c)
    return out

def _x_center(bbox: Tuple[float, float, float, float]) -> float:
    return (bbox[0] + bbox[2]) / 2.0

def _table_pages(cells: List[Dict[str, Any]]):
    pages = set()
    for c in cells:
        p, _ = _cell_page_bbox(c)
        if isinstance(p, int):
            pages.add(p)
    return sorted(pages)

def _dedupe_left_to_right(pairs: List[Tuple[float, str]], mid_xs: List[float]) -> Tuple[List[str], List[float]]:
    seen = set()
    ordered = []
    for (x, ck), mx in sorted(zip(pairs, mid_xs), key=lambda t: t[0][0]):
        if ck in seen:
            continue
        seen.add(ck)
        ordered.append(((x, ck), mx))
    cols = [ck for (_, ck), _ in ordered]
    header_mid_xs = [mx for (_, _), mx in ordered]
    return cols, header_mid_xs

def _score_header(cols: List[str]) -> int:
    s = set(cols)
    score = 0
    if "date" in s: score += 2
    if "particulars" in s: score += 2
    if "credit" in s: score += 2
    if "debit" in s: score += 2
    if "balance" in s: score += 2
    if "type" in s: score += 1
    score += len(s)
    return score

def _header_row_bottom_y(row_cells: List[Dict[str, Any]]) -> Optional[float]:
    ys = [float(_cell_page_bbox(c)[1][3]) for c in row_cells if _cell_page_bbox(c)[1] is not None]
    return max(ys) if ys else None

def _row_top_y(row_cells: List[Dict[str, Any]]) -> Optional[float]:
    ys = [float(_cell_page_bbox(c)[1][1]) for c in row_cells if _cell_page_bbox(c)[1] is not None]
    return min(ys) if ys else None

def _row_page(row_cells: List[Dict[str, Any]]) -> Optional[int]:
    for c in row_cells:
        p, _ = _cell_page_bbox(c)
        if isinstance(p, int):
            return p
    return None

def _find_best_header(tables: List[Dict[str, Any]]) -> Tuple[int, int, int, float, List[str], List[float]]:
    best = None
    for t_idx, t in enumerate(tables):
        cells = t.get("cells", [])
        if not isinstance(cells, list) or not cells:
            continue
        pages = _table_pages(cells)
        if len(pages) != 1:
            continue
        rows = _group_rows(cells)
        for ri in sorted(rows.keys()):
            row_cells = rows[ri]
            pairs = []
            mid_xs_list = []
            header_page = None
            for c in row_cells:
                txt = c.get("content")
                p, bbox = _cell_page_bbox(c)
                if not isinstance(txt, str) or bbox is None or not isinstance(p, int):
                    continue
                ck = _canon(txt)
                if ck is None:
                    continue
                x0, _, x1, _ = bbox
                mid_x = (x0 + x1) / 2.0
                center_x = _x_center(bbox)
                pairs.append((center_x, ck))
                mid_xs_list.append(mid_x)
                header_page = p

            if not isinstance(header_page, int):
                continue

            # Skip anything detected on page 1
            if header_page == 1:
                logger.debug(f"Skipping potential header on page 1 (table={t_idx}, row={ri})")
                continue

            cols, header_mid_xs = _dedupe_left_to_right(pairs, mid_xs_list)
            if len(set(cols)) < 4:
                continue
            bottom_y = _header_row_bottom_y(row_cells)
            if bottom_y is None:
                continue
            sc = _score_header(cols)
            cand = (sc, header_page, t_idx, ri, bottom_y, cols, header_mid_xs)
            if best is None or cand[0] > best[0] or (cand[0] == best[0] and (cand[1], cand[2], cand[3]) < (best[1], best[2], best[3])):
                best = cand

    if best is None:
        raise TableExtractError("No valid header found on page 2 or later (>=4 unique canonical headers).")

    sc, page, t_idx, ri, bottom_y, cols, header_mid_xs = best
    logger.info(f"HEADER FOUND table={t_idx} row={ri} page={page} y={bottom_y} cols={cols}")
    return page, t_idx, ri, bottom_y, cols, header_mid_xs

def _is_repeat_header_row(row_cells: List[Dict[str, Any]]) -> bool:
    found = [_canon(c.get("content", "")) for c in row_cells if _canon(c.get("content", "")) is not None]
    return len(set(found)) >= 4

def _assign_cells_by_vertical_ray(
    row_cells: List[Dict[str, Any]],
    cols: List[str],
    header_mid_xs: List[float],
) -> Dict[str, str]:
    acc: Dict[str, List[Tuple[float, str]]] = {c: [] for c in cols}
    for cell in row_cells:
        content = cell.get("content")
        if not isinstance(content, str):
            continue
        value = content.strip()
        if not value:
            continue
        _, bbox = _cell_page_bbox(cell)
        if bbox is None:
            continue
        x0, _, x1, _ = bbox
        cell_center_x = (x0 + x1) / 2.0
        candidates = []
        for i, mid_x in enumerate(header_mid_xs):
            if x0 <= mid_x <= x1:
                distance = abs(mid_x - cell_center_x)
                candidates.append((distance, i))
        if not candidates:
            continue
        candidates.sort(key=lambda t: t[0])
        best_i = candidates[0][1]
        col = cols[best_i]
        acc[col].append((x0, value))
    out: Dict[str, str] = {}
    for col in cols:
        parts = [txt for _, txt in sorted(acc[col], key=lambda z: z[0])]
        out[col] = " ".join(parts).strip()
    return out

def _extract_rows_only_below_header(
    tables: List[Dict[str, Any]],
    header_page: int,
    header_table_idx: int,
    header_row_idx: int,
    header_bottom_y: float,
    cols: List[str],
    header_mid_xs: List[float],
) -> List[Dict[str, str]]:
    out_rows: List[Dict[str, str]] = []
    for t_idx, t in enumerate(tables):
        cells = t.get("cells", [])
        if not isinstance(cells, list) or not cells:
            continue
        rows = _group_rows(cells)
        for ri in sorted(rows.keys()):
            row_cells = rows[ri]
            p = _row_page(row_cells)
            if not isinstance(p, int):
                continue
            if p < header_page:
                continue
            if p == header_page:
                if t_idx == header_table_idx and ri == header_row_idx:
                    continue
                y_top = _row_top_y(row_cells)
                if y_top is None:
                    continue
                if y_top < header_bottom_y - 5.0:
                    continue
            if _is_repeat_header_row(row_cells):
                continue
            row_dict = _assign_cells_by_vertical_ray(row_cells, cols, header_mid_xs)
            has_content = any(v.strip() for v in row_dict.values())
            if has_content:
                out_rows.append(row_dict)
            elif any(c.get("content", "").strip() for c in row_cells):
                logger.debug(f"Skipped row {ri} page {p} - had content but no columns assigned")
    return out_rows

def _write_dataframe(rows: List[Dict[str, str]], cols: List[str]) -> pd.DataFrame:
    df = pd.DataFrame(rows, columns=cols)
    return df

def _write_csv(path: str, rows: List[Dict[str, str]], cols: List[str]):
    _mkdir_parent(path)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--azure-json", required=True)
    ap.add_argument("--out-csv", required=True)
    args = ap.parse_args()
    data = _read_json(args.azure_json)
    ar = data.get("analyzeResult")
    if not isinstance(ar, dict):
        raise TableExtractError("Missing analyzeResult in Azure JSON.")
    tables = ar.get("tables")
    if not isinstance(tables, list) or not tables:
        raise TableExtractError("No tables found in Azure JSON.")
    header_page, header_table_idx, header_row_idx, header_bottom_y, cols, header_mid_xs = _find_best_header(tables)
    rows = _extract_rows_only_below_header(tables, header_page, header_table_idx, header_row_idx, header_bottom_y, cols, header_mid_xs)
    _write_csv(args.out_csv, rows, cols)

if __name__ == "__main__":
    try:
        main()
    except TableExtractError as e:
        logger.error(str(e))
        sys.exit(2)
    except Exception as e:
        logger.exception(e)
        sys.exit(1)