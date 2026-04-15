import re


ROW_Y_TOLERANCE = 0.12
SPLIT_LABEL_GAP = 0.35
LEFT_LABEL_MAX_X = 1.2
LEFT_VALUE_MIN_X = 1.2
LEFT_VALUE_MAX_X = 2.6
MID_LABEL_MIN_X = 2.6
MID_LABEL_MAX_X = 3.8
RIGHT_VALUE_MIN_X = 3.8


def get_line_y(line):
    bounding_box = line.get("boundingBox") or [0, 0, 0, 0]
    if len(bounding_box) >= 8:
        return min(bounding_box[1::2])
    return bounding_box[1]


def get_line_x(line):
    bounding_box = line.get("boundingBox") or [0, 0, 0, 0]
    if len(bounding_box) >= 8:
        return min(bounding_box[0::2])
    return bounding_box[0]


def group_lines_into_rows(lines):
    rows = []
    sorted_lines = sorted(
        lines,
        key=lambda line: (line.get("page", 0), get_line_y(line), get_line_x(line)),
    )

    for line in sorted_lines:
        page = line.get("page", 0)
        x = get_line_x(line)
        y = get_line_y(line)
        item = {
            "x": x,
            "y": y,
            "content": str(line.get("content", "")).strip(),
            "line": line,
        }

        for row in rows:
            if row["page"] == page and abs(y - row["y"]) <= ROW_Y_TOLERANCE:
                row["items"].append(item)
                row["y"] = (row["y"] + y) / 2
                break
        else:
            rows.append({"page": page, "y": y, "items": [item]})

    rows.sort(key=lambda row: (row["page"], row["y"]))
    for row in rows:
        row["items"].sort(key=lambda item: (item["x"], item["y"]))

    return rows


def get_row_text(row, min_x=None, max_x=None):
    texts = []
    for item in row["items"]:
        x = item["x"]
        if min_x is not None and x < min_x:
            continue
        if max_x is not None and x >= max_x:
            continue
        if item["content"]:
            texts.append(item["content"])
    return " ".join(texts).strip()


def row_has_label(rows, idx, label, min_x, max_x):
    label_normalized = label.lower()
    current_text = get_row_text(rows[idx], min_x, max_x).lower()
    if label_normalized in current_text:
        return True

    label_parts = label_normalized.split()
    if len(label_parts) < 2 or label_parts[0] not in current_text or idx + 1 >= len(rows):
        return False

    next_row = rows[idx + 1]
    if next_row["page"] != rows[idx]["page"]:
        return False
    if next_row["y"] - rows[idx]["y"] > SPLIT_LABEL_GAP:
        return False

    next_text = get_row_text(next_row, min_x, max_x).lower()
    return " ".join(label_parts[1:]) in next_text


def find_label_index(rows, label, min_x, max_x, start=0):
    for idx in range(start, len(rows)):
        if row_has_label(rows, idx, label, min_x, max_x):
            return idx
    return None


def extract_column_value(
    rows,
    field_name,
    label_min_x,
    label_max_x,
    value_min_x,
    value_max_x,
    next_labels,
):
    start_idx = find_label_index(rows, field_name, label_min_x, label_max_x)
    if start_idx is None:
        return None

    end_idx = len(rows)
    for idx in range(start_idx + 1, len(rows)):
        if any(row_has_label(rows, idx, label, label_min_x, label_max_x) for label in next_labels):
            end_idx = idx
            break

    value_items = []
    for row in rows[start_idx:end_idx]:
        for item in row["items"]:
            x = item["x"]
            if value_min_x is not None and x < value_min_x:
                continue
            if value_max_x is not None and x >= value_max_x:
                continue
            if item["content"]:
                value_items.append(item)

    value_items.sort(key=lambda item: (item["y"], item["x"]))
    value_text = " ".join(item["content"] for item in value_items)
    value_text = re.sub(r"\s+", " ", value_text).strip()
    return value_text or None


def find_company_type_anchors(rows):
    anchors = []
    for idx, row in enumerate(rows):
        if not row_has_label(rows, idx, "Company Type", 0, LEFT_LABEL_MAX_X):
            continue

        has_value_nearby = False
        for next_idx in range(idx, min(len(rows), idx + 3)):
            if rows[next_idx]["page"] != row["page"]:
                break
            if any(
                LEFT_VALUE_MIN_X <= item["x"] < LEFT_VALUE_MAX_X
                for item in rows[next_idx]["items"]
            ):
                has_value_nearby = True
                break

        if not has_value_nearby:
            continue

        if anchors:
            prev_idx = anchors[-1]
            prev_row = rows[prev_idx]
            if prev_row["page"] == row["page"] and row["y"] - prev_row["y"] <= SPLIT_LABEL_GAP:
                continue

        anchors.append(idx)

    return anchors


def extract_cais_blocks_structured(lines, clean_field_value):
    blocks = []
    rows = group_lines_into_rows(lines)
    anchor_indices = find_company_type_anchors(rows)
    valid_blocks = []

    print(f"[Structured CAIS] Company Type anchors found: {len(anchor_indices)}", flush=True)

    for idx, anchor_idx in enumerate(anchor_indices):
        next_anchor_idx = anchor_indices[idx + 1] if idx + 1 < len(anchor_indices) else len(rows)
        block_rows = rows[anchor_idx:next_anchor_idx]
        if find_label_index(block_rows, "Account Type", 0, LEFT_LABEL_MAX_X) is None:
            continue
        valid_blocks.append((anchor_idx, next_anchor_idx))

    print(f"[Structured CAIS] Valid blocks found: {len(valid_blocks)}", flush=True)

    for block_idx, (anchor_idx, next_anchor_idx) in enumerate(valid_blocks):
        block_rows = rows[anchor_idx:next_anchor_idx]
        block_lines = [item["line"] for row in block_rows for item in row["items"]]
        if not block_lines:
            continue

        candidate_pages = sorted({row["page"] for row in block_rows})
        print(f"[Structured CAIS] Candidate pages for block {block_idx}: {candidate_pages}", flush=True)

        company_type = extract_column_value(
            block_rows,
            field_name="Company Type",
            label_min_x=0,
            label_max_x=LEFT_LABEL_MAX_X,
            value_min_x=LEFT_VALUE_MIN_X,
            value_max_x=LEFT_VALUE_MAX_X,
            next_labels=["Account Type", "Total Status", "CAIS File", "Monthly", "Credit Limit", "State", "Company Name"],
        )

        account_type = extract_column_value(
            block_rows,
            field_name="Account Type",
            label_min_x=0,
            label_max_x=LEFT_LABEL_MAX_X,
            value_min_x=LEFT_VALUE_MIN_X,
            value_max_x=LEFT_VALUE_MAX_X,
            next_labels=["Total Status", "CAIS File", "Monthly", "Credit Limit", "State", "Company Name", "Company Type"],
        )

        credit_limit = extract_column_value(
            block_rows,
            field_name="Credit Limit",
            label_min_x=0,
            label_max_x=LEFT_LABEL_MAX_X,
            value_min_x=LEFT_VALUE_MIN_X,
            value_max_x=LEFT_VALUE_MAX_X,
            next_labels=["State", "Company Name", "Company Type", "Account Type", "Total Status"],
        )

        current_balance = extract_column_value(
            block_rows,
            field_name="Current Balance",
            label_min_x=MID_LABEL_MIN_X,
            label_max_x=MID_LABEL_MAX_X,
            value_min_x=RIGHT_VALUE_MIN_X,
            value_max_x=None,
            next_labels=["Total Status", "Start Date", "Payment", "Worst Status"],
        )

        blocks.append(
            {
                "company_type": clean_field_value(company_type, "Company Type") if company_type else None,
                "account_type": clean_field_value(account_type, "Account Type") if account_type else None,
                "credit_limit": clean_field_value(credit_limit, "Credit Limit") if credit_limit else None,
                "current_balance": clean_field_value(current_balance, "Current Balance") if current_balance else None,
            }
        )

    print(f"[Structured CAIS] Total blocks extracted: {len(blocks)}", flush=True)
    return blocks
