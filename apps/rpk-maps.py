import json
import math
from pathlib import Path
from urllib.parse import urlencode

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QStackedWidget, QListWidget
)
from PyQt6.QtCore import Qt, QUrl, QRectF, QPointF
from PyQt6.QtGui import QPainter, QPixmap, QColor, QPen, QPainterPath
from PyQt6.QtNetwork import (
    QNetworkAccessManager, QNetworkRequest,
    QNetworkReply, QNetworkDiskCache
)

APP_META = {
    "id": "my_maps",
    "name": "Maps",
    "icon": "browser",
    "order": 13,
}

TILE = 256
USER_AGENT = b"GridOSMaps/1.1 (github.com/repulsor0/gridos-store)"


def request_for(url):
    request = QNetworkRequest(QUrl(url))
    request.setRawHeader(b"User-Agent", USER_AGENT)
    request.setTransferTimeout(12000)
    return request


def to_world(lat, lon):
    lat = max(-85.0, min(85.0, lat))
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2
    return (lon + 180) / 360, y


def format_step(step):
    maneuver = step.get("maneuver", {})
    mtype = maneuver.get("type", "").replace("_", " ").title()
    mod = maneuver.get("modifier", "").replace("_", " ").title()
    name = step.get("name") or "road"
    dist = step.get("distance", 0)
    dist_str = f"{dist/1000:.1f} km" if dist >= 1000 else f"{int(dist)} m"
    action = f"{mtype} {mod}".strip()
    if mtype == "Arrive":
        return f"Arrive at destination ({dist_str})"
    if mtype == "Depart":
        return f"Head {mod} on {name} ({dist_str})".replace("  ", " ")
    return f"{action} onto {name} ({dist_str})"


class MapView(QWidget):
    def __init__(self, net):
        super().__init__()
        self.net = net
        self.tiles = {}
        self.failed = set()
        self.zoom = 11
        self.cx, self.cy = to_world(12.9716, 77.5946)  # Default: Bengaluru
        self.marker = None
        self.start_pt = None
        self.end_pt = None
        self.route_pts = []    # list of (world_x, world_y)
        self.last = None

    def size_of_world(self):
        return TILE * 2 ** self.zoom

    def change_zoom(self, step):
        self.zoom = max(2, min(18, self.zoom + step))
        self.failed.clear()
        self.update()

    def go_to(self, lat, lon, zoom=14):
        self.cx, self.cy = self.marker = to_world(lat, lon)
        self.zoom = zoom
        self.failed.clear()
        self.update()

    def set_route(self, start_ll, end_ll, coords_lonlat):
        self.start_pt = to_world(start_ll[0], start_ll[1])
        self.end_pt = to_world(end_ll[0], end_ll[1])
        self.marker = None
        self.route_pts = [to_world(lat, lon) for lon, lat in coords_lonlat]

        # Auto-fit zoom & center to route bounds
        xs = [p[0] for p in self.route_pts]
        ys = [p[1] for p in self.route_pts]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        self.cx = (min_x + max_x) / 2
        self.cy = (min_y + max_y) / 2

        span = max(max_x - min_x, max_y - min_y, 1e-5)
        target_px = min(max(self.width(), 300), max(self.height(), 300)) * 0.72
        z = math.floor(math.log2(target_px / (TILE * span)))
        self.zoom = max(2, min(16, z))
        self.failed.clear()
        self.update()

    def clear_route(self):
        self.start_pt = None
        self.end_pt = None
        self.route_pts = []
        self.update()

    def focus_start(self):
        if self.start_pt:
            self.cx, self.cy = self.start_pt
            self.zoom = 16
            self.failed.clear()
            self.update()

    def mousePressEvent(self, event):
        self.last = event.position()
        self.failed.clear()
        self.update()

    def mouseMoveEvent(self, event):
        if self.last is None:
            return
        move = event.position() - self.last
        self.last = event.position()
        world = self.size_of_world()
        self.cx = (self.cx - move.x() / world) % 1
        self.cy = max(0.0, min(1.0, self.cy - move.y() / world))
        self.update()

    def mouseReleaseEvent(self, event):
        self.last = None

    def load_tile(self, key):
        self.tiles[key] = None
        z, x, y = key
        reply = self.net.get(request_for(
            f"https://tile.openstreetmap.org/{z}/{x}/{y}.png"))

        def finished():
            reply.deleteLater()
            picture = QPixmap()
            if (reply.error() == QNetworkReply.NetworkError.NoError
                    and picture.loadFromData(reply.readAll())):
                self.tiles[key] = picture
                self.update()
            else:
                self.tiles.pop(key, None)
                self.failed.add(key)

        reply.finished.connect(finished)

    def paintEvent(self, event):
        paint = QPainter(self)
        paint.fillRect(self.rect(), QColor("#141417"))
        world = self.size_of_world()
        left = self.cx * world - self.width() / 2
        top = self.cy * world - self.height() / 2
        count = 2 ** self.zoom

        for tx in range(int(left // TILE), int((left + self.width()) // TILE) + 1):
            for ty in range(int(top // TILE), int((top + self.height()) // TILE) + 1):
                if not 0 <= ty < count:
                    continue
                key = (self.zoom, tx % count, ty)
                if key not in self.tiles and key not in self.failed:
                    self.load_tile(key)
                picture = self.tiles.get(key)
                if picture:
                    paint.drawPixmap(QPointF(tx * TILE - left, ty * TILE - top), picture)

        paint.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw route polyline
        if len(self.route_pts) >= 2:
            path = QPainterPath()
            fx = self.route_pts[0][0] * world - left
            fy = self.route_pts[0][1] * world - top
            path.moveTo(fx, fy)
            for wx, wy in self.route_pts[1:]:
                path.lineTo(wx * world - left, wy * world - top)
            pen = QPen(QColor("#38bdf8"), 5, Qt.PenStyle.SolidLine,
                       Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            paint.setPen(pen)
            paint.setBrush(Qt.BrushStyle.NoBrush)
            paint.drawPath(path)

        # Draw markers
        def draw_dot(pt, color):
            x = pt[0] * world - left
            y = pt[1] * world - top
            paint.setPen(QPen(QColor("#ffffff"), 2))
            paint.setBrush(QColor(color))
            paint.drawEllipse(QPointF(x, y), 9, 9)

        if self.marker:
            draw_dot(self.marker, "#ef4444")
        if self.start_pt:
            draw_dot(self.start_pt, "#22c55e")
        if self.end_pt:
            draw_dot(self.end_pt, "#ef4444")

        credit = QRectF(self.width() - 220, self.height() - 20, 220, 20)
        paint.fillRect(credit, QColor("#141417"))
        paint.setPen(QColor("#f4f4f5"))
        paint.drawText(credit, Qt.AlignmentFlag.AlignCenter,
                       "© OpenStreetMap contributors")

        while len(self.tiles) > 120:
            self.tiles.pop(next(iter(self.tiles)))


def button(text, accent=False):
    btn = QPushButton(text)
    btn.setMinimumHeight(44)
    btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    if accent:
        btn.setStyleSheet(
            "QPushButton{background:#38bdf8; color:#09090b; border:none;"
            "border-radius:12px; font-size:15px; font-weight:bold; padding:0 10px;}"
            "QPushButton:pressed{background:#0ea5e9;}")
    else:
        btn.setStyleSheet(
            "QPushButton{background:#141417; color:#38bdf8; border:1px solid #27272a;"
            "border-radius:12px; font-size:15px; font-weight:bold; padding:0 10px;}"
            "QPushButton:pressed{background:#27272a;}")
    return btn


def label(size, color="#f4f4f5"):
    item = QLabel()
    item.setAlignment(Qt.AlignmentFlag.AlignCenter)
    item.setWordWrap(True)
    item.setStyleSheet(f"color:{color}; font-size:{size}px;")
    return item


def build(shell):
    root = QStackedWidget()
    root.setStyleSheet("background:#0d0d0f;")
    net = QNetworkAccessManager(root)
    cache = QNetworkDiskCache(root)
    cache.setCacheDirectory(str(Path.home() / ".cache" / "gridos_maps"))
    net.setCache(cache)

    state = {
        "typed": "",
        "busy": False,
        "mode": "search",   # "search" | "from" | "to"
        "from_ll": None,
        "from_name": "",
        "to_ll": None,
        "to_name": "",
        "nav_active": False,
    }

    # ---------- Map page ----------
    home = QWidget()
    lay = QVBoxLayout(home)
    lay.setContentsMargins(8, 8, 8, 8)
    lay.setSpacing(6)

    view = MapView(net)
    lay.addWidget(view, 1)

    # Route summary & turn-by-turn banner (hidden until a route is loaded)
    nav_box = QWidget()
    nav_box.setStyleSheet("background:#141417; border:1px solid #27272a; border-radius:12px;")
    nav_lay = QVBoxLayout(nav_box)
    nav_lay.setContentsMargins(10, 8, 10, 8)
    nav_lay.setSpacing(6)

    summary_lbl = label(14, "#38bdf8")
    nav_lay.addWidget(summary_lbl)

    steps_list = QListWidget()
    steps_list.setMaximumHeight(110)
    steps_list.setStyleSheet(
        "QListWidget{background:#0d0d0f; color:#e4e4e7; border:none; border-radius:8px; font-size:13px;}"
        "QListWidget::item{padding:6px; border-bottom:1px solid #27272a;}"
        "QListWidget::item:selected{background:#27272a; color:#38bdf8;}"
    )
    nav_lay.addWidget(steps_list)

    nav_btns = QHBoxLayout()
    start_btn = button("Start", accent=True)
    clear_btn = button("Clear")
    nav_btns.addWidget(start_btn)
    nav_btns.addWidget(clear_btn)
    nav_lay.addLayout(nav_btns)
    nav_box.setVisible(False)
    lay.addWidget(nav_box)

    bar = QHBoxLayout()
    search_btn = button("Search")
    route_btn = button("Route")
    out_btn = button("−")
    in_btn = button("+")
    for btn in (search_btn, route_btn, out_btn, in_btn):
        bar.addWidget(btn)
    lay.addLayout(bar)
    root.addWidget(home)

    # ---------- Search / Route keyboard page ----------
    search = QWidget()
    s_lay = QVBoxLayout(search)
    s_lay.setContentsMargins(16, 16, 16, 16)
    s_lay.setSpacing(12)
    prompt, typed = label(16), label(24, "#38bdf8")
    s_lay.addWidget(prompt)
    s_lay.addWidget(typed)
    s_lay.addStretch()

    keys = QGridLayout()
    keys.setSpacing(4)
    for r, letters in enumerate(["1234567890", "QWERTYUIOP",
                                 "ASDFGHJKL'", "ZXCVBNM,.-"]):
        for c, letter in enumerate(letters):
            btn = button(letter)
            btn.clicked.connect(lambda _, k=letter: type_key(k))
            keys.addWidget(btn, r, c)
    s_lay.addLayout(keys)

    actions = QHBoxLayout()
    back_btn, space_btn = button("Back"), button("Space")
    erase_btn, go_btn = button("⌫"), button("Go", accent=True)
    for btn in (back_btn, space_btn, erase_btn, go_btn):
        actions.addWidget(btn)
    s_lay.addLayout(actions)
    root.addWidget(search)

    # ---------- Helpers ----------
    def type_key(key):
        if key == "⌫":
            state["typed"] = state["typed"][:-1]
        elif len(state["typed"]) < 60:
            state["typed"] += key
        typed.setText(state["typed"].title())

    def open_keyboard(mode, text):
        state["mode"] = mode
        state["typed"] = ""
        typed.setText("")
        prompt.setText(text)
        root.setCurrentWidget(search)

    def fetch_route(from_ll, to_ll):
        summary_lbl.setText("Calculating route…")
        nav_box.setVisible(True)
        steps_list.clear()
        url = (
            f"https://router.project-osrm.org/route/v1/driving/"
            f"{from_ll[1]},{from_ll[0]};{to_ll[1]},{to_ll[0]}"
            f"?overview=full&geometries=geojson&steps=true"
        )
        reply = net.get(request_for(url))

        def finished():
            reply.deleteLater()
            if reply.error() != QNetworkReply.NetworkError.NoError:
                summary_lbl.setText("Couldn't fetch route. Check Wi-Fi.")
                return
            try:
                data = json.loads(bytes(reply.readAll()))
                route = data["routes"][0]
                coords = route["geometry"]["coordinates"]
                dist_km = route["distance"] / 1000.0
                dur_min = max(1, round(route["duration"] / 60.0))
                legs = route.get("legs", [])
                steps = legs[0].get("steps", []) if legs else []
            except (ValueError, KeyError, IndexError, TypeError):
                summary_lbl.setText("No driving route found.")
                return

            view.set_route(from_ll, to_ll, coords)
            summary_lbl.setText(f"{dist_km:.1f} km  •  ~{dur_min} min")
            steps_list.clear()
            for st in steps:
                steps_list.addItem(format_step(st))
            if steps_list.count() > 0:
                steps_list.setCurrentRow(0)
            state["nav_active"] = False
            start_btn.setText("Start")

        reply.finished.connect(finished)

    def handle_go():
        words = state["typed"].strip()
        if not words or state["busy"]:
            return
        state["busy"] = True
        prompt.setText("Searching…")
        query = urlencode({"q": words, "format": "json", "limit": 1})
        reply = net.get(request_for(
            "https://nominatim.openstreetmap.org/search?" + query))

        def finished():
            reply.deleteLater()
            state["busy"] = False
            if reply.error() != QNetworkReply.NetworkError.NoError:
                prompt.setText("Can’t connect. Check Wi-Fi and try again.")
                return
            try:
                match = json.loads(bytes(reply.readAll()))[0]
                lat, lon = float(match["lat"]), float(match["lon"])
            except (ValueError, KeyError, TypeError, IndexError):
                prompt.setText("Place not found. Try a different name.")
                return

            if root.currentWidget() != search:
                return

            if state["mode"] == "search":
                root.setCurrentWidget(home)
                view.clear_route()
                nav_box.setVisible(False)
                view.go_to(lat, lon)
            elif state["mode"] == "from":
                state["from_ll"] = (lat, lon)
                state["from_name"] = words.title()
                open_keyboard("to", f"From: {state['from_name']}\nNow enter destination:")
            elif state["mode"] == "to":
                state["to_ll"] = (lat, lon)
                state["to_name"] = words.title()
                root.setCurrentWidget(home)
                fetch_route(state["from_ll"], state["to_ll"])

        reply.finished.connect(finished)

    def toggle_start():
        if not state["nav_active"]:
            state["nav_active"] = True
            start_btn.setText("Overview")
            view.focus_start()
            if steps_list.count() > 0:
                steps_list.setCurrentRow(0)
        else:
            state["nav_active"] = False
            start_btn.setText("Start")
            if state["from_ll"] and state["to_ll"]:
                fetch_route(state["from_ll"], state["to_ll"])

    def clear_nav():
        state["nav_active"] = False
        start_btn.setText("Start")
        nav_box.setVisible(False)
        steps_list.clear()
        view.clear_route()

    # ---------- Wire buttons ----------
    search_btn.clicked.connect(lambda: open_keyboard("search", "Type a place or address"))
    route_btn.clicked.connect(lambda: open_keyboard("from", "Enter starting point:"))
    in_btn.clicked.connect(lambda: view.change_zoom(1))
    out_btn.clicked.connect(lambda: view.change_zoom(-1))
    back_btn.clicked.connect(lambda: root.setCurrentWidget(home))
    space_btn.clicked.connect(lambda: type_key(" "))
    erase_btn.clicked.connect(lambda: type_key("⌫"))
    go_btn.clicked.connect(handle_go)
    start_btn.clicked.connect(toggle_start)
    clear_btn.clicked.connect(clear_nav)
    return root


if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    win = build(None)
    win.resize(480, 714)
    win.show()
    sys.exit(app.exec())
