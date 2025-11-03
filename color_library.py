import os, json, re
from datetime import datetime

def extract_rgb_from_line(line: str):
    """Returnerar [R,G,B] om raden innehåller RGB-data."""
    match = re.search(r"RGB\s*[:=]\s*(\d+)[, ]+(\d+)[, ]+(\d+)", line, re.IGNORECASE)
    if match:
        return [int(match.group(1)), int(match.group(2)), int(match.group(3))]
    return None


def process_color_collections(source_dir="ColorCollections", output_dir="Processed"):
    """
    Läser alla .txt-filer i ColorCollections/, letar efter RGB-värden
    och exporterar ett sammanställt JSON-bibliotek med 'LatestColors' för Unreal.
    """
    collections = {}
    os.makedirs(output_dir, exist_ok=True)

    # Hitta senaste modifierade filen (senast placerad i mappen)
    latest_file = None
    latest_time = None

    for filename in os.listdir(source_dir):
        if filename.lower().endswith(".txt"):
            path = os.path.join(source_dir, filename)
            mtime = os.path.getmtime(path)
            if latest_time is None or mtime > latest_time:
                latest_time = mtime
                latest_file = path

    if not latest_file:
        print("[ColorLibrary] Inga .txt-filer hittades.")
        return None

    # Läs in alla filer som vanligt (för biblioteket)
    for filename in os.listdir(source_dir):
        if filename.lower().endswith(".txt"):
            path = os.path.join(source_dir, filename)
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()

            rgb_values = []
            for line in lines:
                color = extract_rgb_from_line(line)
                if color:
                    rgb_values.append(color)

            if rgb_values:
                name = os.path.splitext(filename)[0]
                collections[name] = rgb_values
                print(f"[ColorLibrary] {filename}: {len(rgb_values)} färger funna")

    # === Ny del: skapa "LatestColors" för Unreal ===
    latest_colors = []
    if latest_file:
        with open(latest_file, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                color = extract_rgb_from_line(line)
                if color:
                    latest_colors.append(color)
        print(f"[ColorLibrary] Senaste filen: {os.path.basename(latest_file)} ({len(latest_colors)} färger)")

    # Lägg till i JSON
    output_data = {
        "LatestColors": latest_colors,
        "Collections": collections,
        "Metadata": {
            "LatestFile": os.path.basename(latest_file),
            "ExportTime": datetime.now().isoformat()
        }
    }

    # Exportera
    output_path = os.path.join(output_dir, "color_collections.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)

    print(f"[ColorLibrary] Exporterade {len(collections)} samlingar till {output_path}")
    return output_path
