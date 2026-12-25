import csv
import os
import re
import shutil
import sys

# Default CSV filename and photo folder (pass CSV path as first argument if different)
CSV_FILE = sys.argv[1] if len(sys.argv) > 1 else "data.csv"
PHOTO_DIR = "photos"  # Folder where renamed photos will be saved (use "." for current folder)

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


def clean_path(raw_path):
    """Cleans up paths pasted or dragged into a Zsh terminal (removes quotes and backslash escapes)."""
    path = raw_path.strip()
    if (path.startswith("'") and path.endswith("'")) or (
        path.startswith('"') and path.endswith('"')
    ):
        path = path[1:-1]
    # Unescape spaces/characters added when dragging files into Zsh
    path = re.sub(r"\\(.)", r"\1", path)
    return os.path.expanduser(path)


def prompt_for_photo(entry_num):
    """Prompts for a photo path, validates it, and returns (source_path, destination_path)."""
    while True:
        raw_input = input(
            "Photo path (drag & drop image here, or press Enter to skip): "
        ).strip()
        if not raw_input:
            return None, None

        src_path = clean_path(raw_input)
        if not os.path.isfile(src_path):
            print(f"  File not found: '{src_path}'. Please try again.")
            continue

        ext = os.path.splitext(src_path)[1].lower() or ".jpg"
        dest_filename = f"Nativity_- {entry_num}{ext}"
        dest_path = os.path.join(PHOTO_DIR, dest_filename)
        return src_path, dest_path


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

    # Ask for photo
    src_photo, dest_photo = prompt_for_photo(next_q)

    # Preview before saving
    print("\n--- Review New Entry ---")
    for field, val in zip(FIELDS, new_answers):
        print(f"  {field}: {val}")
    if dest_photo:
        print(f"  Photo: {src_photo} -> {dest_photo}")
    else:
        print("  Photo: (None)")

    confirm = input("\nSave this entry? (y/n): ").strip().lower()
    if confirm != "y":
        print("Cancelled. No changes made.")
        return

    # Copy and rename photo if provided
    if src_photo and dest_photo:
        os.makedirs(PHOTO_DIR, exist_ok=True)
        shutil.copy2(src_photo, dest_photo)
        print(f"Photo saved to '{dest_photo}'")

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
        f"Saved! Added Q{next_q}.2_1 through Q{next_q}.2_6 to '{CSV_FILE}'."
    )


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelled.")
