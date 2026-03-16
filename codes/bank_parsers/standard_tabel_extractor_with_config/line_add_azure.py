import json, os
from copy import deepcopy


def polygon_y_center(polygon):
    ys = polygon[1::2]
    return sum(ys) / len(ys)


def polygon_x_min(polygon):
    return min(polygon[0::2])


def merge_polygons(polygons):
    """
    Merge multiple word polygons into a single bounding polygon.
    Returns a rectangle polygon (clockwise).
    """
    xs = []
    ys = []
    for p in polygons:
        xs.extend(p[0::2])
        ys.extend(p[1::2])

    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    return [
        min_x, min_y,
        max_x, min_y,
        max_x, max_y,
        min_x, max_y
    ]


def build_single_line_words(page, y_threshold=0.03):
    """
    Groups words into single lines based on Y-axis proximity.
    """
    words = page.get("words", [])
    if not words:
        return []

    # Attach y_center to each word
    enriched_words = []
    for w in words:
        enriched_words.append({
            "content": w["content"],
            "polygon": w["polygon"],
            "confidence": w.get("confidence", None),
            "y_center": polygon_y_center(w["polygon"]),
            "x_min": polygon_x_min(w["polygon"])
        })

    # Sort by y_center (top → bottom)
    enriched_words.sort(key=lambda x: x["y_center"])

    lines = []
    current_line = []

    for w in enriched_words:
        if not current_line:
            current_line.append(w)
            continue

        # Compare with last word in the current line
        if abs(w["y_center"] - current_line[-1]["y_center"]) <= y_threshold:
            current_line.append(w)
        else:
            lines.append(current_line)
            current_line = [w]

    if current_line:
        lines.append(current_line)

    # Build final line objects
    single_line_words = []

    for idx, line_words in enumerate(lines, start=1):
        # Sort left → right
        line_words.sort(key=lambda x: x["x_min"])

        line_text = " ".join(w["content"] for w in line_words)
        merged_polygon = merge_polygons([w["polygon"] for w in line_words])

        single_line_words.append({
            "line_id": idx,
            "line_text": line_text,
            "words": [
                {
                    "content": w["content"],
                    "polygon": w["polygon"],
                    "confidence": w["confidence"]
                } for w in line_words
            ],
            "polygon": merged_polygon
        })

    return single_line_words


def add_single_line_words_to_json(input_json,y_threshold=0.03):
    output = deepcopy(input_json)

    pages = output.get("analyzeResult", {}).get("pages", [])
    for page in pages:
        page["single_line_words"] = build_single_line_words(page,y_threshold)

    return output


if __name__ == "__main__":
    input_path = "/home/ritik/arya_projects/BSA/unique_samples/royal_bank_of_scotland/069Pu00000KQNOwIAP_0.json"

    base, ext = os.path.splitext(input_path)
    output_path = f"{base}_check{ext}"

    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    updated_json = add_single_line_words_to_json(data)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(updated_json, f, indent=2)

    print("✅ single_line_words added successfully")
