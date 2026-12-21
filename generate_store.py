import ast
import json
from pathlib import Path

ROOT = Path(__file__).parent
APPS_DIR = ROOT / "apps"
STORE_FILE = ROOT / "store.json"

# Keep existing store.json metadata (descriptions, versions, authors, etc.)
existing = {}
if STORE_FILE.exists():
    try:
        for item in json.loads(STORE_FILE.read_text(encoding="utf-8")):
            if "id" in item:
                existing[item["id"]] = item
    except Exception:
        pass


def extract_meta(py_path: Path):
    tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "APP_META":
                    return ast.literal_eval(node.value)
    return None


entries = []
for py_file in sorted(APPS_DIR.glob("*.py")):
    try:
        meta = extract_meta(py_file)
    except Exception as e:
        print(f"Skipping {py_file.name}: {e}")
        continue
    if not isinstance(meta, dict):
        print(f"Skipping {py_file.name}: no APP_META dict")
        continue

    app_id = meta.get("id", py_file.stem)
    size_kb = max(1, round(py_file.stat().st_size / 1024))
    prev = existing.get(app_id, {})

    entry = {
        "id": app_id,
        "name": meta.get("name", prev.get("name", app_id.title())),
        "version": str(meta.get("version", prev.get("version", "1.0"))),
        "category": meta.get("category", prev.get("category", "Utilities")),
        "size": f"{size_kb} KB",
        "author": meta.get("author", prev.get("author", "Community")),
        "icon": meta.get("icon", prev.get("icon", "notes")),
        "description": meta.get("description", prev.get("description", meta.get("sub", f"{meta.get('name', app_id)} app for GridOS."))),
        "whats_new": meta.get("whats_new", prev.get("whats_new", "Latest release.")),
        "file": f"apps/{py_file.name}",
    }
    entries.append(entry)

STORE_FILE.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
print(f"Updated store.json with {len(entries)} apps.")
