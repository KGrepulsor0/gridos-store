from PyQt6.QtWidgets import QWidget, QVBoxLayout, QGridLayout, QLineEdit, QPushButton
from PyQt6.QtCore import Qt

APP_META = {"id": "calculator", "name": "Calculator", "icon": "settings", "order": 6}

def build(shell):
    root = QWidget()
    root.setStyleSheet("background:#0d0d0f;")
    lay = QVBoxLayout(root)
    lay.setContentsMargins(12, 12, 12, 12)
    lay.setSpacing(10)

    display = QLineEdit("0")
    display.setReadOnly(True)
    display.setAlignment(Qt.AlignmentFlag.AlignRight)
    display.setFixedHeight(76)
    display.setStyleSheet(
        "background:#141417; color:#f4f4f5; border:1px solid #27272a;"
        "border-radius:14px; padding:12px; font-size:28px; font-weight:bold;"
    )
    lay.addWidget(display)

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
            display.setText("0")
        elif label == "⌫":
            display.setText(cur[:-1] if len(cur) > 1 else "0")
        elif label == "=":
            try:
                res = eval(cur, {"__builtins__": {}}, {})
                display.setText(str(round(res, 8) if isinstance(res, float) else res))
            except Exception:
                display.setText("Error")
        else:
            if cur in ("0", "Error") and label not in (".", "+", "-", "*", "/"):
                display.setText(label)
            else:
                display.setText(cur + label)

    for text, r, c in buttons:
        b = QPushButton(text)
        b.setFixedHeight(64)
        if text == "=":
            bg, fg = "#f4f4f5", "#09090b"
        elif text in ("C", "⌫"):
            bg, fg = "#27272a", "#f87171"
        elif text in ("/", "*", "-", "+", "(", ")"):
            bg, fg = "#27272a", "#38bdf8"
        else:
            bg, fg = "#18181b", "#f4f4f5"
        b.setStyleSheet(
            f"QPushButton{{background:{bg}; color:{fg}; border:1px solid #2e2e36;"
            f"border-radius:14px; font-size:20px; font-weight:bold;}}"
            f"QPushButton:pressed{{opacity:0.8;}}"
        )
        b.clicked.connect(lambda _=False, t=text: on_press(t))
        grid.addWidget(b, r, c)

    lay.addLayout(grid, 1)
    return root
