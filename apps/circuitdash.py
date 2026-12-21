import random
from pathlib import Path

from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QTimer, QElapsedTimer, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QFont

APP_META = {
    "id": "circuit_dash",    # Matches filename circuit_dash.py
    "name": "Circuit Dash",
    "icon": "system",        # There is no built-in game icon
    "order": 15
}

W, H = 480, 650              # game size, scaled to fit the screen
LANES = (80, 240, 400)
PLAYER_Y = 540
JUMP_TIME = 0.55
SAVE_FILE = Path.home() / ".circuit_dash_best"


class Game(QWidget):
    def __init__(self):
        super().__init__()
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        try:
            self.best = int(SAVE_FILE.read_text())
        except (OSError, ValueError):
            self.best = 0
        self.clock = QElapsedTimer()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.press_at = None
        self.reset()

    def reset(self):
        self.state = "ready"     # ready, playing, paused, over
        self.lane = 1
        self.jump = 0.0          # seconds left in the current jump
        self.items = []          # [lane, y, kind]
        self.distance = 0.0
        self.bits = 0
        self.gap = 0.0
        self.update()

    def score(self):
        return int(self.distance / 20) + self.bits * 10

    def play(self):
        self.state = "playing"
        self.clock.start()
        self.timer.start(33)     # about 30 frames per second

    def tick(self):
        dt = min(self.clock.restart() / 1000, 0.05)
        speed = min(280 + self.distance / 50, 600)
        move = speed * dt
        self.distance += move
        self.jump = max(0.0, self.jump - dt)

        self.gap -= move
        if self.gap <= 0:
            self.spawn()
            self.gap = 260

        for item in self.items[:]:
            item[1] += move
            lane, y, kind = item
            if lane == self.lane and abs(y - PLAYER_Y) < 34:
                if kind == "bit":
                    self.bits += 1
                    self.items.remove(item)
                elif not (kind == "wire" and self.jump > 0):
                    self.crash()
                    break
            if y > H + 40 and item in self.items:
                self.items.remove(item)
        self.update()

    def spawn(self):
        lanes = random.sample(range(3), 3)
        # At most two lanes are blocked, so there is always a way through
        for lane in lanes[:random.choice((1, 2))]:
            self.items.append([lane, -40, random.choice(("chip", "wire"))])
        self.items.append([lanes[2], -40, "bit"])

    def crash(self):
        self.timer.stop()
        self.state = "over"
        if self.score() > self.best:
            self.best = self.score()
            try:
                SAVE_FILE.write_text(str(self.best))
            except OSError:
                pass

    def action(self, move):
        if self.state == "over":
            self.reset()
        elif self.state in ("ready", "paused"):
            self.play()
        elif move == "jump":
            if self.jump == 0:
                self.jump = JUMP_TIME
        else:
            self.lane = max(0, min(2, self.lane + (-1 if move == "left" else 1)))

    # ---------- Input ----------
    def mousePressEvent(self, event):
        self.press_at = event.position()
        self.setFocus()

    def mouseReleaseEvent(self, event):
        if self.press_at is None:
            return
        move = event.position() - self.press_at
        self.press_at = None
        if abs(move.x()) > 30 and abs(move.x()) > abs(move.y()):   # swipe sideways
            self.action("left" if move.x() < 0 else "right")
        elif move.y() < -30:                                       # swipe up
            self.action("jump")
        else:                                                      # tap a third
            third = int(event.position().x() * 3 / max(1, self.width()))
            self.action(("left", "jump", "right")[max(0, min(2, third))])

    def keyPressEvent(self, event):
        keys = {Qt.Key.Key_Left: "left", Qt.Key.Key_Right: "right",
                Qt.Key.Key_Up: "jump", Qt.Key.Key_Space: "jump"}
        if event.key() in keys and not event.isAutoRepeat():
            self.action(keys[event.key()])

    def hideEvent(self, event):      # pause when leaving the app
        if self.state == "playing":
            self.timer.stop()
            self.state = "paused"

    # ---------- Drawing ----------
    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#0d0d0f"))
        scale = min(self.width() / W, self.height() / H)
        p.translate((self.width() - W * scale) / 2, (self.height() - H * scale) / 2)
        p.scale(scale, scale)
        p.setClipRect(0, 0, W, H)

        for x in LANES:                  # copper traces with moving solder dots
            p.fillRect(QRectF(x - 3, 0, 6, H), QColor("#27272a"))
            for y in range(int(self.distance % 80) - 80, H, 80):
                p.fillRect(QRectF(x - 8, y, 16, 4), QColor("#27272a"))

        p.setPen(Qt.PenStyle.NoPen)
        for lane, y, kind in self.items:
            x = LANES[lane]
            if kind == "chip":           # tall part: switch lanes
                p.setBrush(QColor("#f87171"))
                p.drawRoundedRect(QRectF(x - 42, y - 26, 84, 52), 6, 6)
                for pin in range(-30, 31, 20):
                    p.fillRect(QRectF(x + pin - 3, y - 34, 6, 68), QColor("#f87171"))
            elif kind == "wire":         # low bar: jump over it
                p.fillRect(QRectF(x - 52, y - 6, 104, 12), QColor("#fbbf24"))
            else:
                p.setBrush(QColor("#4ade80"))
                p.drawEllipse(QPointF(x, y), 11, 11)

        x = LANES[self.lane]
        lift = self.jump > 0
        radius = 30 if lift else 20
        p.setBrush(QColor("#38bdf8"))
        p.setPen(QPen(QColor("#f4f4f5"), 6 if lift else 3))
        p.drawEllipse(QPointF(x, PLAYER_Y), radius, radius)

        self.text(p, 8, 18, f"Score {self.score()}    Best {self.best}")
        if self.state == "ready":
            self.text(p, 230, 22, "Circuit Dash\n\nTap left or right to move\n"
                                  "Tap the middle to jump yellow bars\n\nTap to start")
        elif self.state == "paused":
            self.text(p, 230, 24, "Paused\nTap to continue")
        elif self.state == "over":
            self.text(p, 230, 24, f"Short circuit!\nScore {self.score()}\nTap to retry")

    def text(self, p, top, size, words):
        font = QFont()
        font.setPixelSize(size)
        font.setBold(True)
        p.setFont(font)
        p.setPen(QColor("#f4f4f5"))
        p.drawText(QRectF(0, top, W, 240),
                   Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, words)


def build(shell):
    return Game()


if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    win = build(None)
    win.resize(480, 714)
    win.show()
    sys.exit(app.exec())
