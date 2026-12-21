import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
APPS_DIR = ROOT / "apps"
STORE_FILE = ROOT / "store.json"

WRAPPER_TEMPLATE = '''from PyQt6.QtWidgets import QVBoxLayout, QWidget
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl

APP_META = {meta}

HTML_CODE = {html!r}


def build(shell):
    root = QWidget()
    lay = QVBoxLayout(root)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(0)

    view = QWebEngineView(root)
    view.setHtml(HTML_CODE, QUrl("https://{app_id}.local/"))
    lay.addWidget(view)

    return root
'''

# 1. Auto-convert any raw apps/*.html into apps/*.py
for html_file in sorted(APPS_DIR.glob("*.html")):
    py_target = html_file.with_suffix(".py")
    html_text = html_file.read_text(encoding="utf-8")

    title_match = re.search(r"<title>(.*?)</title>", html_text, re.IGNORECASE | re.DOTALL)
    app_name = title_match.group(1).strip() if title_match else html_file.stem.replace("_", " ").title()
    app_id = re.sub(r"[^a-z0-9_]", "_", html_file.stem.lower())

    meta = {
        "id": app_id,
        "name": app_name,
        "sub": "Web App",
        "version": "1.0",
        "category": "Web",
        "author": "Community",
        "icon": "browser",
        "order": 30,
        "description": f"{app_name} web app for GridOS.",
    }
    py_target.write_text(
        WRAPPER_TEMPLATE.format(meta=repr(meta), html=html_text, app_id=app_id),
        encoding="utf-8",
    )
    print(f"Wrapped {html_file.name} -> {py_target.name}")

# 2. Keep existing store.json metadata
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

    entries.append({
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
    })

STORE_FILE.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
print(f"Updated store.json with {len(entries)} apps.")
