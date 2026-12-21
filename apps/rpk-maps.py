import json
import math
from pathlib import Path
from urllib.parse import urlencode

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QLabel, QPushButton, QStackedWidget)
from PyQt6.QtCore import Qt, QUrl, QRectF, QPointF
from PyQt6.QtGui import QPainter, QPixmap, QColor
from PyQt6.QtNetwork import (QNetworkAccessManager, QNetworkRequest,
                             QNetworkReply, QNetworkDiskCache)

APP_META = {
    "id": "my_maps",         # Matches filename my_maps.py
    "name": "Maps",
    "icon": "browser",       # There is no built-in map icon
    "order": 13
}

TILE = 256
# OpenStreetMap's servers require an app to identify itself
USER_AGENT = b"GridOSMaps/1.0 (github.com/repulsor0/gridos-store)"


def request_for(url):
    request = QNetworkRequest(QUrl(url))
    request.setRawHeader(b"User-Agent", USER_AGENT)
    request.setTransferTimeout(10000)
    return request


def to_world(lat, lon):
    """Latitude/longitude to a 0..1 position on the flat world map."""
    lat = max(-85.0, min(85.0, lat))
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2
    return (lon + 180) / 360, y


class MapView(QWidget):
    def __init__(self, net):
        super().__init__()
        self.net = net
        self.tiles = {}        # (zoom, x, y) -> picture, or None while loading
        self.failed = set()
        self.zoom = 3
        self.cx, self.cy = to_world(30, 0)
        self.marker = None
        self.last = None

    def size_of_world(self):
        return TILE * 2 ** self.zoom

    def change_zoom(self, step):
        self.zoom = max(2, min(18, self.zoom + step))
        self.failed.clear()
        self.update()

    def go_to(self, lat, lon):
        self.cx, self.cy = self.marker = to_world(lat, lon)
        self.zoom = 14
        self.failed.clear()
        self.update()

    def mousePressEvent(self, event):
        self.last = event.position()
        self.failed.clear()    # touching the map retries missing tiles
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

        if self.marker:
            x = self.marker[0] * world - left
            y = self.marker[1] * world - top
            paint.setRenderHint(QPainter.RenderHint.Antialiasing)
            paint.setPen(QColor("#ffffff"))
            paint.setBrush(QColor("#ef4444"))
            paint.drawEllipse(QPointF(x, y), 9, 9)

        credit = QRectF(self.width() - 220, self.height() - 20, 220, 20)
        paint.fillRect(credit, QColor("#141417"))
        paint.setPen(QColor("#f4f4f5"))
        paint.drawText(credit, Qt.AlignmentFlag.AlignCenter,
                       "© OpenStreetMap contributors")

        # Keep memory use small on the Pi
        while len(self.tiles) > 120:
            self.tiles.pop(next(iter(self.tiles)))


def button(text):
    btn = QPushButton(text)
    btn.setMinimumHeight(44)
    btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    btn.setStyleSheet(
        "QPushButton{background:#141417; color:#38bdf8; border:1px solid #27272a;"
        "border-radius:12px; font-size:16px; font-weight:bold; padding:0;}"
        "QPushButton:pressed{background:#27272a;}")
    return btn


def label(size):
    item = QLabel()
    item.setAlignment(Qt.AlignmentFlag.AlignCenter)
    item.setWordWrap(True)
    item.setStyleSheet(f"color:#f4f4f5; font-size:{size}px;")
    return item


def build(shell):
    root = QStackedWidget()
    root.setStyleSheet("background:#0d0d0f;")
    net = QNetworkAccessManager(root)
    cache = QNetworkDiskCache(root)
    cache.setCacheDirectory(str(Path.home() / ".cache" / "gridos_maps"))
    net.setCache(cache)
    state = {"typed": "", "busy": False}

    # ---------- Map page ----------
    home = QWidget()
    lay = QVBoxLayout(home)
    lay.setContentsMargins(8, 8, 8, 8)
    lay.setSpacing(8)
    view = MapView(net)
    lay.addWidget(view, 1)
    bar = QHBoxLayout()
    search_btn, out_btn, in_btn = button("Search"), button("−"), button("+")
    for btn in (search_btn, out_btn, in_btn):
        bar.addWidget(btn)
    lay.addLayout(bar)
    root.addWidget(home)

    # ---------- Search page ----------
    search = QWidget()
    s_lay = QVBoxLayout(search)
    s_lay.setContentsMargins(16, 16, 16, 16)
    s_lay.setSpacing(12)
    prompt, typed = label(16), label(24)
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
    erase_btn, go_btn = button("⌫"), button("Go")
    for btn in (back_btn, space_btn, erase_btn, go_btn):
        actions.addWidget(btn)
    s_lay.addLayout(actions)
    root.addWidget(search)

    # ---------- Actions ----------
    def type_key(key):
        if key == "⌫":
            state["typed"] = state["typed"][:-1]
        elif len(state["typed"]) < 60:
            state["typed"] += key
        typed.setText(state["typed"].title())

    def open_search():
        state["typed"] = ""
        typed.setText("")
        prompt.setText("Type a place or address")
        root.setCurrentWidget(search)

    def search_place():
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
            if root.currentWidget() == search:   # ignore if Back was tapped
                root.setCurrentWidget(home)
                view.go_to(lat, lon)

        reply.finished.connect(finished)

    search_btn.clicked.connect(open_search)
    in_btn.clicked.connect(lambda: view.change_zoom(1))
    out_btn.clicked.connect(lambda: view.change_zoom(-1))
    back_btn.clicked.connect(lambda: root.setCurrentWidget(home))
    space_btn.clicked.connect(lambda: type_key(" "))
    erase_btn.clicked.connect(lambda: type_key("⌫"))
    go_btn.clicked.connect(search_place)
    return root


if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    win = build(None)
    win.resize(480, 714)
    win.show()
    sys.exit(app.exec())
