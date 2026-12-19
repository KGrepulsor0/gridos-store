from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QGridLayout, QLineEdit, QLabel,
    QPushButton, QGraphicsOpacityEffect
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QRect

APP_META = {"id": "calculator", "name": "Calculator", "icon": "calculator", "order": 6}

class AnimButton(QPushButton):
    def __init__(self, text, bg, fg, parent=None):
        super().__init__(text, parent)
        self.base_bg = bg
        self.base_fg = fg
        self._anim = None
        self.setFixedHeight(62)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(
            f"QPushButton{{background:{bg}; color:{fg}; border:1px solid #2e2e36;"
            f"border-radius:16px; font-size:20px; font-weight:bold;}}"
            f"QPushButton:hover{{border-color:#52525b;}}"
        )

    def mousePressEvent(self, e):
        self._pulse(inset=4, duration=70)
        super().mousePressEvent(e)

    def mouseReleaseEvent(self, e):
        self._pulse(inset=0, duration=140, curve=QEasingCurve.Type.OutBack)
        super().mouseReleaseEvent(e)

    def _pulse(self, inset, duration, curve=QEasingCurve.Type.OutCubic):
        g = self.geometry()
        if not hasattr(self, "_rest"):
            self._rest = g
        if inset == 4:
            self._rest = g
            target = QRect(g.x() + 4, g.y() + 4, g.width() - 8, g.height() - 8)
        else:
            target = self._rest
        self._anim = QPropertyAnimation(self, b"geometry")
        self._anim.setDuration(duration)
        self._anim.setStartValue(g)
        self._anim.setEndValue(target)
        self._anim.setEasingCurve(curve)
        self._anim.start()

def build(shell):
    root = QWidget()
    root.setStyleSheet("background:#0d0d0f;")
    lay = QVBoxLayout(root)
    lay.setContentsMargins(12, 12, 12, 12)
    lay.setSpacing(10)

    # Previous expression label
    expr_lbl = QLabel("")
    expr_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
    expr_lbl.setFixedHeight(22)
    expr_lbl.setStyleSheet("color:#71717a; font-size:13px; padding-right:8px;")
    lay.addWidget(expr_lbl)

    # Main readout with fade effect
    display = QLineEdit("0")
    display.setReadOnly(True)
    display.setAlignment(Qt.AlignmentFlag.AlignRight)
    display.setFixedHeight(78)
    display.setStyleSheet(
        "background:#141417; color:#f4f4f5; border:1px solid #27272a;"
        "border-radius:16px; padding:12px; font-size:30px; font-weight:bold;"
    )
    disp_fx = QGraphicsOpacityEffect(display)
    disp_fx.setOpacity(1.0)
    display.setGraphicsEffect(disp_fx)
    lay.addWidget(display)

    anim_holder = {"fx": None}

    def flash_display():
        a = QPropertyAnimation(disp_fx, b"opacity")
        a.setDuration(180)
        a.setStartValue(0.35)
        a.setEndValue(1.0)
        a.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim_holder["fx"] = a
        a.start()

    grid = QGridLayout()
    grid.setSpacing(8)
    buttons = [
        ("C", 0, 0), ("(", 0, 1), (")", 0, 2), ("/", 0, 3),
        ("7", 1, 0), ("8", 1, 1), ("9", 1, 2), ("*", 1, 3),
        ("4", 2, 0), ("5", 2, 1), ("6", 2, 2), ("-", 2, 3),
        ("1", 3, 0), ("2", 3, 1), ("3", 3, 2), ("+", 3, 3),
        ("0", 4, 0), (".", 4, 1), ("⌫", 4, 2), ("=", 4, 3),
    ]

    def on_press(label):
        cur = display.text()
        if label == "C":
            expr_lbl.setText("")
            display.setText("0")
            flash_display()
        elif label == "⌫":
            display.setText(cur[:-1] if len(cur) > 1 else "0")
        elif label == "=":
            try:
                res = eval(cur, {"__builtins__": {}}, {})
                expr_lbl.setText(f"{cur} =")
                display.setText(str(round(res, 8) if isinstance(res, float) else res))
                flash_display()
            except Exception:
                expr_lbl.setText(cur)
                display.setText("Error")
                flash_display()
        else:
            if cur in ("0", "Error") and label not in (".", "+", "-", "*", "/"):
                display.setText(label)
            else:
                display.setText(cur + label)

    for text, r, c in buttons:
        if text == "=":
            bg, fg = "#f4f4f5", "#09090b"
        elif text in ("C", "⌫"):
            bg, fg = "#27272a", "#f87171"
        elif text in ("/", "*", "-", "+", "(", ")"):
            bg, fg = "#27272a", "#38bdf8"
        else:
            bg, fg = "#18181b", "#f4f4f5"
        b = AnimButton(text, bg, fg)
        b.clicked.connect(lambda _=False, t=text: on_press(t))
        grid.addWidget(b, r, c)

    lay.addLayout(grid, 1)
    return root
