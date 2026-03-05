import json
import pandas as pd
import numpy as np


# X_THRESHOLD = 0.005
# Y_THRESHOLD = 0.2
pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)
pd.set_option('display.max_colwidth', None)
pd.set_option('display.width', 0)


def concat_field(a, b):
    """Concatenate two field values, skipping NaN/empty."""
    parts = []
    for v in [a, b]:
        if v is not None and not (isinstance(v, float) and np.isnan(v)) and str(v).strip() != "":
            parts.append(str(v).strip())
    return " ".join(parts) if parts else np.nan


def take_first_non_null(a, b):
    """Return the first non-null value between a and b."""
    if a is not None and not (isinstance(a, float) and np.isnan(a)):
        return a
    return b


def merge_rows(df, y_threshold):
    """
    Merge consecutive rows where both x_min and y_min differences
    are smaller than the given threshold.

    - Text fields (str columns) are concatenated with ' | '
    - Numeric fields take the first non-null value
    - x_min and y_min are averaged across merged rows

    Parameters:
        df          : pandas DataFrame with at least 'x_min' and 'y_min' columns
        x_threshold : max allowed difference in x_min to trigger a merge
        y_threshold : max allowed difference in y_min to trigger a merge

    Returns:
        Merged DataFrame
    """
    # Identify text vs numeric columns (excluding x_min, y_min)
    coord_cols = {"x_min", "y_min"}
    text_cols = [
        c for c in df.columns
        if c not in coord_cols and df[c].dtype == object
    ]
    num_cols = [
        c for c in df.columns
        if c not in coord_cols and df[c].dtype != object
    ]

    merged_rows = []
    i = 0

    while i < len(df):
        current = df.iloc[i].copy()

        while i + 1 < len(df):
            curr_x = current["x_min"]
            curr_y = current["y_min"]
            next_x = df.iloc[i + 1]["x_min"]
            next_y = df.iloc[i + 1]["y_min"]

            # Skip merge if either row is missing coordinates
            has_curr = not (isinstance(curr_x, float) and np.isnan(curr_x)) and \
                       not (isinstance(curr_y, float) and np.isnan(curr_y))
            has_next = not (isinstance(next_x, float) and np.isnan(next_x)) and \
                       not (isinstance(next_y, float) and np.isnan(next_y))

            if has_curr and has_next:
                x_diff = abs(curr_x - next_x)
                y_diff = abs(curr_y - next_y)
                # print("y_diff    ",y_diff, "     ",current['Description'])

                if y_diff < y_threshold:
                    next_row = df.iloc[i + 1]

                    # Concatenate text fields
                    for col in text_cols:
                        current[col] = concat_field(current[col], next_row[col])

                    # Take first non-null for numeric fields
                    for col in num_cols:
                        current[col] = take_first_non_null(current[col], next_row[col])

                    # Average the coordinates
                    current["x_min"] = (curr_x + next_x) / 2
                    current["y_min"] = (curr_y + next_y) / 2

                    i += 1  # consume the next row
                else:
                    break  # difference too large, stop merging
            else:
                break  # missing coordinates, stop merging

        merged_rows.append(current)
        i += 1

    result = pd.DataFrame(merged_rows).reset_index(drop=True)
    return result


def process_and_merge(data,Y_THRESHOLD=0,not_merge=False):
    # Convert to DataFrame
    df = pd.DataFrame(data)
    if not_merge:
        df = df.drop(columns=["description_coordinates"], errors="ignore")
        return df
    # Extract only x_min and y_min safely
    text_cols = df.columns.tolist()
    df["x_min"] = df["description_coordinates"].apply(
        lambda x: x.get("x_min") if isinstance(x, dict) else None
    )
    df["y_min"] = df["description_coordinates"].apply(
        lambda x: x.get("y_min") if isinstance(x, dict) else None
    )
    df["page_no"] = df["description_coordinates"].apply(
    lambda x: x.get("page") if isinstance(x, dict) else None
    )
    # Drop original nested column
    df = df.drop(columns=["description_coordinates"], errors="ignore")
    df.head(20)
    df['x_min'] = df['x_min'].fillna(method='ffill')
    df['y_min'] = df['y_min'].fillna(method='ffill')

    # If you want to merge/combine the rows (drop rows where x_min/y_min were NaN originally)
    # First, mark which rows had NaN
    mask = df['x_min'].isna() | df['y_min'].isna()

    # Fill NaN values in x_min and y_min from previous row
    df['x_min'] = df['x_min'].fillna(method='ffill')
    df['y_min'] = df['y_min'].fillna(method='ffill')



    for col in text_cols:
        # For rows that had NaN in x_min/y_min, append their values to the previous row
        for idx in df[mask].index:
            if idx > 0 and pd.notna(df.at[idx, col]) and df.at[idx, col] != '':
                prev_val = df.at[idx - 1, col]
                curr_val = df.at[idx, col]
                if pd.isna(prev_val) or prev_val == '':
                    df.at[idx - 1, col] = curr_val
                else:
                    df.at[idx - 1, col] = f"{prev_val} {curr_val}"

    # Drop the rows that originally had NaN in x_min or y_min
    df = df[~mask].reset_index(drop=True)
    result = merge_rows(df, y_threshold=Y_THRESHOLD)
    result = result.drop(columns=["x_min", "y_min"], errors="ignore")
    return result