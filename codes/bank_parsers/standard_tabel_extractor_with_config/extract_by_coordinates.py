import json
import sys
import argparse


CONFIG = {   
    "row_offset": 0.2,
    "headers": [
        "Date",
        "Type",
        "Description",
        "in",
        "out",
        "Balance"
    ],
    "description_column": "Description",
    "columns": {
        "Date": [
            0.5,
            1.2
        ],
        "Type": [
            0.2,
            0.1
        ],
        "Description": [
            0.2,
            2.5
        ],
        "in": [
            5,
            0.2
        ],
        "out": [
            2.5,
            0.2
        ],
        "Balance": [
            0.3,
            0.2
        ]

    }
}




def match_headers_in_line(line_content, header_names):
    """
    Match a line's content to header names.
    Returns a list of matching header names from header_names.
    """
    matches = []
    # Check if any header name is present in the line content
    for header in header_names:
        if header in line_content:
            matches.append(header)
    return matches


def find_header_positions(lines, header_names):
    """
    Find the x-coordinates of header words on a page by matching line content
    to header names (using prefix matching). Returns a dict of
    config_header_name -> {x_min, x_max, x_center, y_center, ...}
    or None if insufficient headers are found at the same y-level.
    """
    candidates = []
    for line in lines:
        words=line.get("words","")
        for word in words:
            content = word.get("content", "")
            matched_headers = match_headers_in_line(content, header_names)
            if matched_headers:
                polygon = word.get("polygon", [])
                if not polygon:
                    continue
                xs = polygon[0::2]
                ys = polygon[1::2]
                for matched_header in matched_headers:
                    candidates.append({
                        "name": matched_header,  # Use the config name, not the actual text
                        "x_min": min(xs),
                        "x_max": max(xs),
                        "x_center": (min(xs) + max(xs)) / 2,
                        "y_center": sum(ys) / len(ys),
                        "y_min": min(ys),
                        "y_max": max(ys),
                    })

    if not candidates:
        return None

    y_tolerance = 0.15
    candidates.sort(key=lambda c: c["y_center"])

    best_group = None
    best_count = 0

    for i, c in enumerate(candidates):
        group = [c]
        for j in range(i + 1, len(candidates)):
            if abs(candidates[j]["y_center"] - c["y_center"]) < y_tolerance:
                group.append(candidates[j])
        names_in_group = set(g["name"] for g in group)
        if len(names_in_group) > best_count:
            best_count = len(names_in_group)
            best_group = group

    if best_group is None:
        return None

    # Need at least a majority of headers to consider this a header row
    if best_count < max(2, len(header_names) - 1):
        return None

    # Deduplicate: keep only one entry per header name
    avg_y = sum(g["y_center"] for g in best_group) / len(best_group)
    seen = {}
    for g in best_group:
        name = g["name"]
        if name not in seen or abs(g["y_center"] - avg_y) < abs(seen[name]["y_center"] - avg_y):
            seen[name] = g

    return seen


def compute_column_boundaries(header_positions, header_names, column_percentages):
    """
    Given header positions, ordered header names, and user-specified percentages,
    compute absolute column boundaries.

    Each column's config is [left_pct, right_pct] - percentages of that header
    word's own width:
      - column_left  = header_x_min - left_pct * header_width
      - column_right = header_x_max + right_pct * header_width
    """
    if not header_positions:
        return None, None

    boundaries = {}
    for col_name in header_names:
        if col_name in column_percentages and col_name in header_positions:
            pos = header_positions[col_name]
            header_width = pos["x_max"] - pos["x_min"]
            left_pct, right_pct = column_percentages[col_name]
            abs_min = pos["x_min"] - left_pct * header_width
            abs_max = pos["x_max"] + right_pct * header_width
            boundaries[col_name] = (abs_min, abs_max)

    # Get header row y position
    header_y_max = max(pos["y_max"] for pos in header_positions.values())

    return boundaries, header_y_max


def get_table_regions_for_page(analyze_result, page_number):
    """
    Returns list of table bounding boxes (x_min, y_min, x_max, y_max)
    for the given page_number.
    """
    tables = analyze_result.get("tables", [])
    regions = []

    for table in tables:
        for br in table.get("boundingRegions", []):
            if br.get("pageNumber") == page_number:
                polygon = br.get("polygon", [])
                if polygon:
                    xs = polygon[0::2]
                    ys = polygon[1::2]
                    regions.append((
                        min(xs),  # x_min
                        min(ys),  # y_min
                        max(xs),  # x_max
                        max(ys)   # y_max
                    ))

    return regions

def extract_by_coordinates(CONFIG,data,table_filter=False):


    header_names = CONFIG.get("headers", [])
    description_column = CONFIG.get("description_column", None)
    column_percentages = CONFIG.get("columns", {})

    if not header_names:
        print("Error: No headers specified in config.")
        return

    if not column_percentages:
        print("Error: No column percentages specified in config.")
        return

    analyze_result = data.get("analyzeResult", {})
    pages = analyze_result.get("pages", [])

    extracted_rows = []

    # Track last known column boundaries for pages without headers
    last_column_boundaries = None
    last_header_y_max = None

    for page in pages[1:]:
        page_number = page.get("pageNumber", 0)
        page_width = page.get("width", 0)
        
        #table section to be commented
        ######################
        if table_filter:
            table_regions = get_table_regions_for_page(analyze_result, page_number)
            if not table_regions:
                continue
        ######################

        if page_width == 0:
            continue

        lines = page.get("single_line_words", [])

        # Try to detect headers on this page
        header_positions = find_header_positions(lines, header_names)

        if header_positions is not None:
            # This page has headers - compute boundaries using config percentages
            column_boundaries, header_y_max = compute_column_boundaries(
                header_positions, header_names, column_percentages
            )
            last_column_boundaries = column_boundaries
            last_header_y_max = header_y_max
        else:
            # No headers on this page - use last known boundaries
            column_boundaries = last_column_boundaries
            header_y_max = None  # No header to skip on this page

        if column_boundaries is None:
            continue

        # Build element list from words (more granular than lines)
        elements = []
        words = page.get("words", [])
        for word in words:
            content = word.get("content", "")
            polygon = word.get("polygon", [])
            if not polygon:
                continue

            ys = polygon[1::2]
            y_center = sum(ys) / len(ys)

            # Skip elements at or above the header row (only on pages that have headers)
            if header_y_max is not None and y_center <= header_y_max + 0.02:
                continue

            xs = polygon[0::2]
            x_min = min(xs)
            x_max = max(xs)
            x_center = (x_min + x_max) / 2
            # Check if word lies inside ANY table bounding region
            
             
            #table section to be commented
            #########################
            if table_filter:
                inside_table = False
                for (tx_min, ty_min, tx_max, ty_max) in table_regions:
                    if tx_min <= x_center <= tx_max and ty_min <= y_center <= ty_max:
                        inside_table = True
                        break

                if not inside_table:
                    continue
            ###########################
            elements.append({
                "content": content,
                "y": y_center,
                "x_min": x_min,
                "x_max": x_max,
                "x_center": x_center,
                "y_min": min(ys),
                "y_max": max(ys),
                "polygon": polygon,
            })

        elements.sort(key=lambda e: e["y"])

        # Group into rows by y proximity
        rows = []
        current_row = []
        if elements:
            current_row_y = elements[0]["y"]

            for elem in elements:
                if abs(elem["y"] - current_row_y) < 0.1:
                    current_row.append(elem)
                else:
                    rows.append(current_row)
                    current_row = [elem]
                    current_row_y = elem["y"]
            rows.append(current_row)

        for row_elems in rows:
            # Sort elements in the row by snapped y and then x_center to preserve reading order
            # Snapping to 0.05 units helps keep words on the same line together despite minor y jitter
            row_elems.sort(key=lambda e: (int(e["y"] / 0.05), e["x_center"]))
            row_data = {col: [] for col in header_names}
            description_elems = []

            for elem in row_elems:
                matched_col = None
                for col_name, (min_x, max_x) in column_boundaries.items():
                    if min_x <= elem["x_center"] <= max_x:
                        matched_col = col_name
                        break

                if matched_col:
                    row_data[matched_col].append(elem["content"])
                    if matched_col == description_column:
                        description_elems.append(elem)

            final_row = {}
            has_data = False
            for col, content_list in row_data.items():
                final_row[col] = " ".join(content_list).strip()
                if final_row[col]:
                    has_data = True

            # Add description coordinates if we have description elements
            if description_column and description_elems:
                all_x_min = min(e["x_min"] for e in description_elems)
                all_y_min = min(e["y_min"] for e in description_elems)
                all_x_max = max(e["x_max"] for e in description_elems)
                all_y_max = max(e["y_max"] for e in description_elems)
                final_row["description_coordinates"] = {
                    "x_min": round(all_x_min, 4),
                    "y_min": round(all_y_min, 4),
                    "x_max": round(all_x_max, 4),
                    "y_max": round(all_y_max, 4),
                    "page": page_number,
                }
            else:
                final_row["description_coordinates"] = {"page": page_number}

            if has_data:
                extracted_rows.append(final_row)

    return extracted_rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract table data using header-based coordinate detection")
    parser.add_argument("input_file", help="Path to input JSON from Azure Document Intelligence")
    parser.add_argument("output_file", help="Path to output JSON")
    parser.add_argument("config_file", help="Path to configuration JSON file")

    args = parser.parse_args()

    try:
        with open(args.config_file, 'r') as f:
            config = json.load(f)
    except Exception as e:
        print(f"Error loading config file: {e}")
        sys.exit(1)

    extract_by_coordinates(args.input_file, args.output_file, config)
