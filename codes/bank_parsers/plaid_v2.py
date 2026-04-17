import pandas as pd
import numpy as np
import json
import ast
import re

from bank_parsers.standard_tabel_extractor_with_config.line_add_azure import add_single_line_words_to_json
from bank_parsers.standard_tabel_extractor_with_config.row_splitter_v1 import process_and_merge
from bank_parsers.standard_tabel_extractor_with_config.extract_by_coordinates import extract_by_coordinates

CONFIG_TYPE1 = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Description",
        "Inflow",
        "Outflow",
        "Ending"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0.1,
            3.1
        ],
        "Description": [
            0.2,
            3.8
        ],
        "Inflow": [
            0,
            2.0
        ],
        "Outflow": [
            0.5,
            2.0
        ],
        "Ending":[
            0.5,
            2.0
        ]
    }
}

def _is_empty_plaid(val) -> bool:
    """Check if a value is NaN, empty/whitespace-only, or '---'."""
    if pd.isna(val):
        return True
    s = str(val).strip()
    return s == "" or s == "---"


def _has_value_plaid(val) -> bool:
    return not _is_empty_plaid(val)


def _safe_plaid(val) -> str:
    """Return stripped string or '' for empty/NaN/'---'."""
    return "" if _is_empty_plaid(val) else str(val).strip()


def _extract_coord_info_plaid(coord):
    """Return (page_no, y_min) from the description_coordinates."""
    if not coord:
        return None, None
    if isinstance(coord, dict):
        return coord.get("page"), coord.get("y_min")
    if isinstance(coord, str):
        try:
            d = ast.literal_eval(coord)
            return d.get("page"), d.get("y_min")
        except Exception:
            return None, None
    return None, None


_MONTHS = (
    "January|February|March|April|May|June|July|"
    "August|September|October|November|December"
)
_PARTIAL_DATE_RE = re.compile(rf"^({_MONTHS})\s+\d{{1,2}},$")
_FULL_DATE_RE = re.compile(rf"^({_MONTHS})\s+\d{{1,2}},\s*\d{{4}}$")
_YEAR_RE = re.compile(r"^\d{4}$")


def _is_date_start_plaid(val) -> bool:
    """True if val is a partial date ('September 18,') or full date ('October 1, 2025')."""
    s = _safe_plaid(val)
    return bool(_PARTIAL_DATE_RE.match(s) or _FULL_DATE_RE.match(s))


def _is_year_only_plaid(val) -> bool:
    return bool(_YEAR_RE.match(_safe_plaid(val)))


def _merge_group_plaid(rows) -> dict:
    """Collapse a list of raw rows into one merged transaction dict."""
    date_parts, desc_parts = [], []
    inflow, outflow, ending = "", "", ""
    page_no = None

    for r in rows:
        d = _safe_plaid(r["Date"])
        if d:
            date_parts.append(d)
        desc = _safe_plaid(r["Description"])
        if desc:
            desc_parts.append(desc)
        if not inflow and _has_value_plaid(r.get("Inflow")):
            inflow = _safe_plaid(r["Inflow"])
        if not outflow and _has_value_plaid(r.get("Outflow")):
            outflow = _safe_plaid(r["Outflow"])
        if not ending and _has_value_plaid(r.get("Ending")):
            ending = _safe_plaid(r["Ending"])
        if page_no is None and r.get("page_no") is not None:
            page_no = r["page_no"]

    date_str = " ".join(date_parts)
    date_str = re.sub(r",\s*(\d{4})", r", \1", date_str)

    return {
        "Date": date_str,
        "Description": " ".join(desc_parts),
        "Inflow": inflow,
        "Outflow": outflow,
        "Ending": ending,
        "page_no": page_no,
    }


def clean_and_merge_plaid_rows(
    data,
    transaction_start_page: int = 12,
    y_gap_threshold: float = 0.30,
) -> pd.DataFrame:
    """
    Clean and merge rows extracted from a Plaid Financial Insights Report PDF.

    Parameters
    ----------
    data : list[dict]
        List of row dictionaries extracted from PDF tables.
    transaction_start_page : int
        First page containing actual transaction rows (default 12 for this document).
    y_gap_threshold : float
        Vertical gap (in page-coordinate units) above which a continuation row
        is likely a pre-continuation of the *next* transaction (default 0.30).

    Returns
    -------
    pd.DataFrame
        Cleaned transactions DataFrame.
    """
    df = pd.DataFrame(data)

    info = df["description_coordinates"].apply(_extract_coord_info_plaid)
    df["page_no"] = info.apply(lambda x: x[0])
    df["y_min"] = info.apply(lambda x: x[1])

    # 1. First remove the rows with Page no
    df = df[~df["Description"].str.match(r"^PAGE\s+\d+/\d+$", na=False)]
    df = df.reset_index(drop=True)

    # 2. Keep only transaction pages
    df = df[df["page_no"] >= transaction_start_page].reset_index(drop=True)

    # 3. Remove boilerplate rows
    drop = pd.Series(False, index=df.index)
    for idx, row in df.iterrows():
        desc = _safe_plaid(row["Description"])
        date = _safe_plaid(row["Date"])
        if desc in ("PLAID", "FINANCIAL INSIGHTS", "Pending"):
            drop.at[idx] = True
        elif desc == "" and date == "" and _safe_plaid(row["Ending"]) == "Balance":
            drop.at[idx] = True
        elif date in ("Date", "Pending"):
            drop.at[idx] = True
        elif "Description Inflow" in str(desc):
            drop.at[idx] = True
    df = df[~drop].reset_index(drop=True)

    # 3.5 Extract £ amounts embedded in Description into Inflow
    for idx in df.index:
        desc = _safe_plaid(df.at[idx, "Description"])
        if "£" in desc:
            parts = desc.split("£", 1)
            df.at[idx, "Description"] = parts[0].strip()
            df.at[idx, "Inflow"] = ("£" + parts[1]).strip()

    # 4. Group rows into transactions
    records = df.to_dict("records")
    n = len(records)
    groups: list[list[dict]] = []
    current: list[dict] = []

    i = 0
    while i < n:
        row = records[i]
        date_val = _safe_plaid(row["Date"])

        if _is_date_start_plaid(date_val):
            if current:
                groups.append(current)
            current = [row]
            i += 1

            if _PARTIAL_DATE_RE.match(date_val) and i < n:
                nxt = records[i]
                if _is_year_only_plaid(_safe_plaid(nxt["Date"])):
                    current.append(nxt)
                    i += 1

            while i < n:
                nxt = records[i]
                nxt_date = _safe_plaid(nxt["Date"])

                # Stop accumulating if we see a new transaction
                if _is_date_start_plaid(nxt_date):
                    break
                if _is_year_only_plaid(nxt_date):
                    break

                # Pre-continuation check: vertical distance
                if _has_value_plaid(nxt.get("y_min")) and _has_value_plaid(current[-1].get("y_min")):
                    gap = abs(nxt["y_min"] - current[-1]["y_min"])
                    if gap > y_gap_threshold and (i + 1) < n:
                        peek = records[i + 1]
                        if _is_date_start_plaid(_safe_plaid(peek["Date"])):
                            groups.append(current)
                            current = [nxt]
                            i += 1
                            break

                # Pre-continuation check: page jump
                if (nxt.get("page_no") is not None
                        and current[-1].get("page_no") is not None
                        and nxt["page_no"] > current[-1]["page_no"]
                        and not _has_value_plaid(nxt.get("Inflow"))
                        and not _has_value_plaid(nxt.get("Outflow"))
                        and not _has_value_plaid(nxt.get("Ending"))
                        and (i + 1) < n
                        and _is_date_start_plaid(_safe_plaid(records[i + 1]["Date"]))):
                    groups.append(current)
                    current = [nxt]
                    i += 1
                    break

                current.append(nxt)
                i += 1

        elif _is_year_only_plaid(date_val):
            if current:
                current.append(row)
            else:
                current = [row]
            i += 1
        else:
            if current:
                current.append(row)
            else:
                current = [row]
            i += 1

    if current:
        groups.append(current)

    # 5. Merge each group
    merged = [_merge_group_plaid(g) for g in groups]
    result = pd.DataFrame(merged)

    # 6. Final cleanup
    result = result[
        (result["Date"].str.strip() != "") | (result["Description"].str.strip() != "")
    ].reset_index(drop=True)

    # 7. Merge pre-continuation rows into the row just below them
    rows_to_drop = []
    for idx in range(len(result) - 1):
        desc_val = _safe_plaid(result.loc[idx, "Description"])
        page_val = result.loc[idx, "page_no"]
        date_val = _safe_plaid(result.loc[idx, "Date"])
        inflow_val = _safe_plaid(result.loc[idx, "Inflow"])
        outflow_val = _safe_plaid(result.loc[idx, "Outflow"])
        ending_val = _safe_plaid(result.loc[idx, "Ending"])
        
        page_exists = pd.notna(page_val) and str(page_val).strip() != ""

        if (desc_val != "" and page_exists and
            date_val == "" and inflow_val == "" and
            outflow_val == "" and ending_val == ""):
            
            next_idx = idx + 1
            next_desc = _safe_plaid(result.loc[next_idx, "Description"])
            if next_desc:
                result.loc[next_idx, "Description"] = desc_val + " " + next_desc
            else:
                result.loc[next_idx, "Description"] = desc_val
                
            rows_to_drop.append(idx)

    if rows_to_drop:
        result = result.drop(rows_to_drop).reset_index(drop=True)

    return result



def plaid_parser(payload):

    data = add_single_line_words_to_json(payload)
    extrated_rows_coordinates = extract_by_coordinates(CONFIG_TYPE1,data,table_filter=False,y_proximity=0.12)
    merge_df = clean_and_merge_plaid_rows(extrated_rows_coordinates)

    merge_df.rename(columns={
                            "Date": "date",
                            "Description": "particulars",
                            "Outflow": "debit",
                            "Inflow":"credit",
                            "Ending": "balance"
                            }, inplace=True)

    return merge_df


# if __name__ == "__main__":
#     merged_df = allica_parser("allica bank.json")
#     merged_df.to_csv("equifax_df.csv",index=False)
#     print("Succesfuly saved to CSV")