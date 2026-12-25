import csv
import os
import re
import sys

# Default CSV filename (or pass one as an argument: python3 add_nativity.py my_file.csv)
CSV_FILE = sys.argv[1] if len(sys.argv) > 1 else "data.csv"

FIELDS = [
    "Name",
    "Origin",
    "Year",
    "Purchaser (Who Bought it)",
    "Notes",
    "Materials",
]


def get_next_q_number(header_row):
    """Finds the highest Q# in Row 1 (e.g., Q55.2_1) and returns the next number (56)."""
    max_num = 0
    for col in header_row:
        match = re.match(r"^Q(\d+)\.2_\d+$", col.strip())
        if match:
            max_num = max(max_num, int(match.group(1)))
    return max_num + 1


def main():
    if not os.path.exists(CSV_FILE):
        print(f"Error: Could not find '{CSV_FILE}'.")
        print("Run with: python3 add_nativity.py path/to/your_file.csv")
        sys.exit(1)

    # Read existing CSV rows
    with open(CSV_FILE, mode="r", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))

    if len(rows) < 3:
        print(
            "Error: Expected at least 3 rows (Question IDs, Field Labels, and Data)."
        )
        sys.exit(1)

    next_q = get_next_q_number(rows[0])

    print(f"\n--- Adding Entry #{next_q} to {CSV_FILE} ---")
    print("(Press Enter to leave a field blank, or Ctrl+C to cancel)\n")

    new_answers = []
    for field in FIELDS:
        val = input(f"{field}: ").strip()
        new_answers.append(val)

    # Preview before saving
    print("\n--- Review New Entry ---")
    for field, val in zip(FIELDS, new_answers):
        print(f"  {field}: {val}")

    confirm = input("\nSave this entry to the CSV? (y/n): ").strip().lower()
    if confirm != "y":
        print("Cancelled. No changes made.")
        return

    # Build the 6 new columns for each of the 3 rows
    new_q_headers = [f"Q{next_q}.2_{i}" for i in range(1, 7)]
    rows[0].extend(new_q_headers)
    rows[1].extend(FIELDS)
    rows[2].extend(new_answers)

    # Write updated data back to the CSV
    with open(CSV_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(rows)

    print(
        f"\nSaved! Added Q{next_q}.2_1 through Q{next_q}.2_6 to '{CSV_FILE}'."
    )


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelled.")
