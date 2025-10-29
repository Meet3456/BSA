import re
import sys
import json
from datetime import datetime, date, time
from calendar import monthrange

class PeriodError(Exception):
    pass

class PeriodSplitError(PeriodError):
    pass

MONTHS = r'Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|January|February|March|April|May|June|July|August|September|October|November|December'
MONTHS_RE = r'(?:' + MONTHS + r')'

DATE_PATTERNS = [
    r'\b\d{1,4}[/-]\d{1,2}[/-]\d{2,4}(?:\s+\d{1,2}:\d{2})?\b',
    rf'\b\d{{1,2}}(?:\s|-){MONTHS_RE}(?:\s|-)\d{{2,4}}(?:\s+\d{{1,2}}:\d{{2}})?\b',
    rf'\b{MONTHS_RE}(?:\s|-)\d{{2,4}}\b',
    rf'\b\d{{1,2}}\s+{MONTHS_RE}\s+\d{{2,4}}(?:\s+\d{{1,2}}:\d{{2}})?\b',
    rf'\b\d{{1,2}}\s+{MONTHS_RE}\b',
    rf'\b{MONTHS_RE}\s+\d{{1,2}},?\s+\d{{2,4}}(?:\s+\d{{1,2}}:\d{{2}})?\b',
    r'\b\d{1,2}[/-]\d{4}\b',
]

DATE_RE = re.compile('|'.join(f'(?:{p})' for p in DATE_PATTERNS), re.IGNORECASE)

SEP_RE = re.compile(
    r'\s*(?:'
    r'\b(?:to|and|through|thru|until|till|up\s*to)\b'
    r'|[–—~]'
    r'|\s-\s'
    r'|\s+:\s+'
    r')\s*',
    re.IGNORECASE
)

PRESENT_WORDS = re.compile(r'^(present|ongoing|current|tbd|tba|na|n/?a|open|open\s*ended|until further notice|t\.?b\.?d\.?|t\.?b\.?a\.?)$', re.I)

LEADING_PREFIXES = [
    r'validity\s*period',
    r'valid\s*period',
    r'coverage\s*period',
    r'policy\s*period',
    r'validity',
    r'coverage',
    r'period',
    r'tenure',
    r'valid',
    r'from',
    r'between',
]

LEADING_CLEAN_RE = re.compile(r'^\s*(?:' + '|'.join(LEADING_PREFIXES) + r')\b\s*[:\-]?\s*', re.IGNORECASE)
BETWEEN_SHAPE_RE = re.compile(r'^\s*between\s+(.+?)\s+\band\b\s+(.+)$', re.IGNORECASE)

DMY_FORMATS = [
    "%d/%m/%Y","%d-%m-%Y","%d.%m.%Y",
    "%d/%m/%y","%d-%m-%y","%d.%m.%y",
    "%d %b %Y","%d-%b-%Y","%d %B %Y","%d-%B %Y",
    "%d %b %y","%d %B %y",
    "%b-%Y","%B-%Y","%b %Y","%B %Y",
    "%m/%Y","%m-%Y",
    "%d %b %Y %H:%M","%d %b %y %H:%M","%d-%m-%Y %H:%M","%d/%m/%Y %H:%M",
    "%d-%b-%Y %H:%M","%d %B %Y %H:%M",
]

MONTH_YEAR_FORMATS = {"%b-%Y","%B-%Y","%b %Y","%B %Y","%m/%Y","%m-%Y"}

MDY_FORMATS = [
    "%m/%d/%Y", "%m-%d-%Y", "%m.%d.%Y",
    "%m/%d/%y", "%m-%d-%y", "%m.%d.%y",
    "%b %d %Y", "%B %d %Y", "%b %d, %Y", "%B %d, %Y",
    "%b %d %Y %H:%M", "%B %d %Y %H:%M", "%m/%d/%Y %H:%M",
]

ISO_FORMATS = [
    "%Y/%m/%d", "%Y-%m-%d", "%Y.%m.%d",
    "%Y/%m/%d %H:%M", "%Y-%m-%d %H:%M",
]

#MONTH_YEAR_FORMATS = {"%b-%Y", "%B %Y"}

def _clean_prefixes(s: str) -> str:
    prev = None
    out = s
    while prev != out:
        prev = out
        out = LEADING_CLEAN_RE.sub('', out)
    return out

def split_period(text: str):
    if text is None:
        raise PeriodSplitError("Empty input")
    if not isinstance(text, str):
        raise PeriodSplitError("Input must be a string")
    s = text.strip()
    if not s:
        raise PeriodSplitError("Empty input")
    s = _clean_prefixes(s)
    s = re.sub(r'\s+', ' ', s)
    parts = SEP_RE.split(s, maxsplit=1)
    if len(parts) == 2:
        left, right = (p.strip(' ,-–—:') for p in parts)
        if left and right:
            return left, right
    m_between = BETWEEN_SHAPE_RE.match(s)
    if m_between:
        left, right = m_between.group(1).strip(), m_between.group(2).strip()
        if left and right:
            return left, right
    matches = list(DATE_RE.finditer(s))
    if len(matches) >= 2:
        m1, m2 = matches[0], matches[1]
        left = s[m1.start():m1.end()].strip()
        right = s[m2.start():m2.end()].strip()
        if left and right:
            return left, right
    m_tilde = re.search(r'\s*[~]\s*', s)
    if m_tilde:
        left = s[:m_tilde.start()].strip(' ,')
        right = s[m_tilde.end():].strip(' ,')
        if DATE_RE.search(left) and DATE_RE.search(right):
            return left, right
    m_single = DATE_RE.search(s)
    if m_single:
        return m_single.group(0), "present"
    raise PeriodSplitError(f"Could not split period: {text!r}")

def _parse_with_formats(s: str, fmts):
    for f in fmts:
        try:
            return datetime.strptime(s, f), f
        except ValueError:
            continue
    return None, None

def _month_end(d: date) -> date:
    return d.replace(day=monthrange(d.year, d.month)[1])

def _is_month_year_format(fmt: str) -> bool:
    return fmt in MONTH_YEAR_FORMATS

def parse_date_best_effort(s: str, prefer_dmy=True, two_digit_year_pivot=50, is_end=False):
    if s is None:
        return None, "unparsed"
    s_clean = re.sub(r'\s+', ' ', s.strip())
    if not s_clean:
        return None, "unparsed"
    if PRESENT_WORDS.match(s_clean):
        return None, "open_end"
    s_clean = s_clean.strip(",. ")
    formats = (DMY_FORMATS + MDY_FORMATS + ISO_FORMATS) if prefer_dmy else (MDY_FORMATS + DMY_FORMATS + ISO_FORMATS)
    dt, fmt = _parse_with_formats(s_clean, formats)
    if dt:
        if dt.year < 100:
            y = dt.year % 100
            dt = dt.replace(year=(2000 + y) if y <= two_digit_year_pivot else (1900 + y))
        if _is_month_year_format(fmt):
            d = date(dt.year, dt.month, 1) if not is_end else _month_end(date(dt.year, dt.month, 1))
            return d, None
        return dt.date(), None
    return None, "unparsed"

def _infer_missing_year(part_raw: str, other_date: date, prefer_dmy=True, is_end=False):
    if other_date is None:
        return None
    if re.search(r'\b\d{4}\b', part_raw):
        return None
    if re.search(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2}\b', part_raw):
        return None
    if re.search(r'\b\d{1,2}\s+' + MONTHS_RE + r'\b', part_raw, re.I) or re.search(MONTHS_RE + r'\s+\d{1,2}\b', part_raw, re.I) or re.search(MONTHS_RE + r'\b', part_raw, re.I):
        appended = (part_raw + f" {other_date.year}").strip()
        d, r = parse_date_best_effort(appended, prefer_dmy=prefer_dmy, is_end=is_end)
        if d:
            return d
    return None

def normalize_period(text: str, prefer_dmy=True, two_digit_year_pivot=50):
    start_raw, end_raw = split_period(text)
    sd, sreason = parse_date_best_effort(start_raw, prefer_dmy=prefer_dmy, two_digit_year_pivot=two_digit_year_pivot, is_end=False)
    ed, ereason = parse_date_best_effort(end_raw, prefer_dmy=prefer_dmy, two_digit_year_pivot=two_digit_year_pivot, is_end=True)
    if sd is None and sreason == "unparsed" and ed is not None:
        inferred = _infer_missing_year(start_raw, ed, prefer_dmy=prefer_dmy, is_end=False)
        if inferred:
            sd, sreason = inferred, None
    if ed is None and ereason == "unparsed" and sd is not None:
        inferred = _infer_missing_year(end_raw, sd, prefer_dmy=prefer_dmy, is_end=True)
        if inferred:
            ed, ereason = inferred, None
    return {
        "start_raw": start_raw,
        "end_raw": end_raw,
        "start_date": sd.isoformat() if sd else None,
        "end_date": ed.isoformat() if ed else None,
        "start_status": None if sd else ("open_end" if sreason == "open_end" else "unparsed"),
        "end_status": None if ed else ("open_end" if ereason == "open_end" else "unparsed"),
    }

def as_datetime_range(result, tz=None):
    sd = result.get("start_date")
    ed = result.get("end_date")
    if sd:
        sd_dt = datetime.combine(datetime.fromisoformat(sd).date(), time.min)
    else:
        sd_dt = None
    if ed:
        ed_dt = datetime.combine(datetime.fromisoformat(ed).date(), time.max)
    else:
        ed_dt = None
    return sd_dt.isoformat() if sd_dt else None, ed_dt.isoformat() if ed_dt else None

def _demo_cases():
    return [
        "7 October to 6 November 2024",
        "1-JAN-2025 to 31-JAN-2025",
        "'15/08/2024 - 15/08/2025'"
       
    ]

# def main():
#     try:
#         if len(sys.argv) > 1:
#             text = " ".join(sys.argv[1:])
#             try:
#                 out = normalize_period(text, prefer_dmy=True)
#                 sd_dt, ed_dt = as_datetime_range(out)
#                 print(json.dumps({"ok": True, "input": text, "result": out, "datetime_range": {"start": sd_dt, "end": ed_dt}}, ensure_ascii=False))
#             except PeriodError as e:
#                 print(json.dumps({"ok": False, "input": text, "error": str(e)}, ensure_ascii=False))
#         else:
#             results = []
#             for t in _demo_cases():
#                 try:
#                     txt = "" if t is None else t
#                     out = normalize_period(txt, prefer_dmy=True)
#                     sd_dt, ed_dt = as_datetime_range(out)
#                     print(sd_dt)
#                     print(ed_dt)
#                     results.append({"ok": True, "input": t, "result": out, "datetime_range": {"start": sd_dt, "end": ed_dt}})
#                 except PeriodError as e:
#                     results.append({"ok": False, "input": t, "error": str(e)})
#             print(json.dumps(results, ensure_ascii=False, indent=2))
#     except Exception as ex:
#         print(json.dumps({"ok": False, "fatal": str(ex)}, ensure_ascii=False))
#         sys.exit(1)

def main():
    texts = [
        "7 October to 6 November 2024",
        "6 September to 7 October 2024",
        "1-JAN-2025 to 31-JAN-2025",
        "15/08/2024 - 15/08/2025",
        "15/08/2024-15/08/2025"
    ]
    for text in texts:
        out = normalize_period(text, prefer_dmy=True)
        print(out["start_raw"])
        print(out["end_raw"])
    return

if __name__ == "__main__":
    main()
 