import calendar
from datetime import date

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QLabel, QPushButton)
from PyQt6.QtCore import Qt

APP_META = {
    "id": "my_calendar",     # Matches filename my_calendar.py
    "name": "Calendar",
    "icon": "notes",         # There is no built-in calendar icon
    "order": 11
}


def button_style(bg, fg, border):
    return (f"QPushButton{{background:{bg}; color:{fg}; border:1px solid {border};"
            "border-radius:12px; font-size:16px; font-weight:bold;}"
            "QPushButton:pressed{background:#27272a;}")


def build(shell):
    root = QWidget()
    root.setStyleSheet("background:#0d0d0f;")
    lay = QVBoxLayout(root)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    state = {"picked": date.today()}

    def make_button(text, height=48):
        btn = QPushButton(text)
        btn.setMinimumHeight(height)
        btn.setStyleSheet(button_style("#141417", "#38bdf8", "#27272a"))
        return btn

    def make_label(style):
        label = QLabel()
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet(style)
        return label

    header = QHBoxLayout()
    prev_btn, next_btn = make_button("‹"), make_button("›")
    prev_btn.setFixedWidth(48)
    next_btn.setFixedWidth(48)
    title = make_label("color:#f4f4f5; font-size:22px; font-weight:bold;")
    header.addWidget(prev_btn)
    header.addWidget(title, 1)
    header.addWidget(next_btn)
    lay.addLayout(header)

    grid = QGridLayout()
    grid.setSpacing(4)
    for col, name in enumerate(["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]):
        head = make_label("color:#a1a1aa; font-size:14px;")
        head.setText(name)
        grid.addWidget(head, 0, col)

    cells = []   # 6 weeks x 7 days
    for i in range(42):
        btn = make_button("")
        btn.clicked.connect(lambda _, n=i: pick(n))
        grid.addWidget(btn, i // 7 + 1, i % 7)
        cells.append(btn)
    lay.addLayout(grid)

    info = make_label("color:#f4f4f5; font-size:16px;")
    info.setWordWrap(True)
    lay.addWidget(info)
    lay.addStretch()
    today_btn = make_button("Today")
    lay.addWidget(today_btn)

    def draw():
        picked, today = state["picked"], date.today()
        title.setText(f"{calendar.month_name[picked.month]} {picked.year}")
        first_col, length = calendar.monthrange(picked.year, picked.month)
        for i, btn in enumerate(cells):
            day = i - first_col + 1
            inside = 1 <= day <= length
            btn.setEnabled(inside)
            btn.setText(str(day) if inside else "")
            if not inside:
                btn.setStyleSheet("background:transparent; border:none;")
                continue
            this = date(picked.year, picked.month, day)
            if this == today:
                btn.setStyleSheet(button_style("#38bdf8", "#09090b", "#38bdf8"))
            elif this == picked:
                btn.setStyleSheet(button_style("#141417", "#38bdf8", "#38bdf8"))
            else:
                btn.setStyleSheet(button_style("#141417", "#f4f4f5", "#27272a"))

        gap = (picked - today).days
        if gap == 0:
            when = "Today"
        else:
            unit = "day" if abs(gap) == 1 else "days"
            when = f"In {gap} {unit}" if gap > 0 else f"{-gap} {unit} ago"
        info.setText(f"{calendar.day_name[picked.weekday()]}, "
                     f"{calendar.month_name[picked.month]} {picked.day}\n{when}")

    def pick(index):
        picked = state["picked"]
        first_col = calendar.monthrange(picked.year, picked.month)[0]
        state["picked"] = picked.replace(day=index - first_col + 1)
        draw()

    def move(step):
        picked = state["picked"]
        year, month = divmod(picked.year * 12 + picked.month - 1 + step, 12)
        if 1 <= year <= 9999:
            state["picked"] = date(year, month + 1, 1)
            draw()

    def go_today():
        state["picked"] = date.today()
        draw()

    prev_btn.clicked.connect(lambda: move(-1))
    next_btn.clicked.connect(lambda: move(1))
    today_btn.clicked.connect(go_today)
    draw()
    return root


if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    win = build(None)
    win.resize(480, 714)
    win.show()
    sys.exit(app.exec())
