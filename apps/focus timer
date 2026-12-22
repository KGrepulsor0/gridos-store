
import sys
import math
from datetime import date

from PyQt6.QtCore import Qt, QTimer, QRectF, pyqtProperty, QPropertyAnimation
from PyQt6.QtGui import QPainter, QPen, QColor, QFont
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QLineEdit, QProgressBar,
    QInputDialog, QSizePolicy
)


APP_META = {
    "id": "focus",
    "name": "Focus Timer",
    "sub": "Productivity",
    "icon": "system",
}


# ---------------------------------------------------------
# Circular timer
# ---------------------------------------------------------

class TimerRing(QWidget):
    def __init__(self):
        super().__init__()
        self.progress = 0.0
        self.setMinimumSize(210, 210)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

    def set_progress(self, value):
        self.progress = max(0.0, min(1.0, value))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        side = min(self.width(), self.height()) - 20
        rect = QRectF(
            (self.width() - side) / 2,
            (self.height() - side) / 2,
            side,
            side
        )

        # Background ring
        pen = QPen(QColor("#30263f"), 9)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawArc(rect, 90 * 16, -360 * 16)

        # Progress ring
        pen = QPen(QColor("#a78bfa"), 9)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)

        painter.drawArc(
            rect,
            90 * 16,
            int(-360 * self.progress * 16)
        )

        # Inner decorative ring
        inner = rect.adjusted(15, 15, -15, -15)
        pen = QPen(QColor("#292137"), 1)
        painter.setPen(pen)
        painter.drawEllipse(inner)

        painter.end()


# ---------------------------------------------------------
# Focus Timer
# ---------------------------------------------------------

class FocusTimer(QWidget):

    def __init__(self, shell=None):
        super().__init__()

        self.shell = shell

        self.focus_minutes = 25
        self.short_minutes = 5
        self.long_minutes = 15

        self.mode = "focus"
        self.remaining = 25 * 60
        self.total_seconds = self.remaining

        self.running = False
        self.completed_sessions = 0
        self.focus_seconds_today = 0
        self.today = date.today()

        self.task = ""

        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.tick)

        self.setStyleSheet(self.styles())
        self.build_ui()
        self.update_ui()

    # -----------------------------------------------------
    # Theme
    # -----------------------------------------------------

    def styles(self):
        return """
        QWidget {
            background: #090811;
            color: #f5f0ff;
            font-family: Sans Serif;
        }

        QFrame#Panel {
            background: #171323;
            border: 1px solid #30263f;
            border-radius: 18px;
        }

        QFrame#MiniCard {
            background: #1c1729;
            border: 1px solid #30263f;
            border-radius: 14px;
        }

        QLabel#Title {
            font-size: 25px;
            font-weight: bold;
            color: #ffffff;
        }

        QLabel#Subtitle {
            font-size: 10px;
            color: #9b91ae;
            letter-spacing: 2px;
        }

        QLabel#Muted {
            color: #a49ab8;
            font-size: 11px;
        }

        QLabel#BigStat {
            font-size: 23px;
            font-weight: bold;
            color: #c4b5fd;
        }

        QLabel#TimerText {
            color: #ffffff;
            font-size: 42px;
            font-weight: bold;
        }

        QLineEdit {
            background: #171323;
            border: 1px solid #382d4b;
            border-radius: 12px;
            padding: 12px;
            color: white;
            font-size: 13px;
            selection-background-color: #8b5cf6;
        }

        QLineEdit:focus {
            border: 1px solid #a78bfa;
        }

        QPushButton {
            background: #211a30;
            color: #eee8ff;
            border: 1px solid #3b3050;
            border-radius: 11px;
            padding: 8px;
            min-height: 34px;
            font-size: 12px;
        }

        QPushButton:hover {
            background: #332544;
            border-color: #a78bfa;
        }

        QPushButton#Primary {
            background: #8248e8;
            border: none;
            color: white;
            font-size: 15px;
            font-weight: bold;
            min-height: 44px;
        }

        QPushButton#Primary:hover {
            background: #9865f4;
        }

        QPushButton#Mode {
            background: #171323;
            border: 1px solid #30263f;
            min-height: 38px;
        }

        QPushButton#ModeActive {
            background: #392653;
            border: 1px solid #a78bfa;
            color: white;
            font-weight: bold;
            min-height: 38px;
        }

        QPushButton#Small {
            min-height: 30px;
            padding: 5px 10px;
        }

        QProgressBar {
            background: #30263f;
            border: none;
            border-radius: 4px;
            height: 7px;
        }

        QProgressBar::chunk {
            background: #a78bfa;
            border-radius: 4px;
        }
        """

    # -----------------------------------------------------
    # Layout
    # -----------------------------------------------------

    def build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(15, 12, 15, 13)
        root.setSpacing(11)

        # Header
        if self.shell and hasattr(self.shell, "_app_header"):
            root.addLayout(self.shell._app_header("Focus Timer"))
        else:
            header = QHBoxLayout()

            title_col = QVBoxLayout()
            title_col.setSpacing(1)

            title = QLabel("Focus Timer")
            title.setObjectName("Title")

            subtitle = QLabel("MAKE TIME FOR WHAT MATTERS")
            subtitle.setObjectName("Subtitle")

            title_col.addWidget(title)
            title_col.addWidget(subtitle)

            header.addLayout(title_col)
            header.addStretch()

            settings = QPushButton("⚙")
            settings.setObjectName("Small")
            settings.setFixedSize(42, 42)
            settings.clicked.connect(self.settings)
            header.addWidget(settings)

            root.addLayout(header)

        # Task
        task_label = QLabel("WHAT ARE YOU WORKING ON?")
        task_label.setObjectName("Subtitle")
        root.addWidget(task_label)

        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText(
            "✦   Enter your focus goal..."
        )
        self.task_input.textChanged.connect(self.set_task)
        root.addWidget(self.task_input)

        # Mode selection
        modes = QHBoxLayout()
        modes.setSpacing(7)

        self.mode_buttons = {}

        for key, label in [
            ("focus", "🎯 Focus"),
            ("short", "☕ Short"),
            ("long", "🌙 Long"),
        ]:
            button = QPushButton(label)
            button.setObjectName("Mode")
            button.clicked.connect(
                lambda checked=False, m=key: self.change_mode(m)
            )
            modes.addWidget(button)
            self.mode_buttons[key] = button

        root.addLayout(modes)

        # Main timer panel
        panel = QFrame()
        panel.setObjectName("Panel")

        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(14, 15, 14, 15)
        panel_layout.setSpacing(5)

        self.mode_title = QLabel("DEEP FOCUS")
        self.mode_title.setObjectName("Subtitle")
        self.mode_title.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.ring = TimerRing()

        # Overlay countdown on the ring
        ring_container = QWidget()
        ring_container.setMinimumHeight(225)
        ring_container.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        ring_layout = QVBoxLayout(ring_container)
        ring_layout.setContentsMargins(0, 0, 0, 0)

        ring_layout.addWidget(self.ring)

        self.clock = QLabel("25:00")
        self.clock.setObjectName("TimerText")
        self.clock.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.clock.setParent(ring_container)
        self.clock.raise_()

        self.ring.resizeEvent = self.ring_resized

        self.timer_caption = QLabel("READY TO FOCUS?")
        self.timer_caption.setObjectName("Muted")
        self.timer_caption.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        panel_layout.addWidget(self.mode_title)
        panel_layout.addWidget(ring_container)
        panel_layout.addWidget(self.timer_caption)

        root.addWidget(panel)

        # Controls
        controls = QHBoxLayout()
        controls.setSpacing(8)

        self.reset_btn = QPushButton("↺ Reset")
        self.reset_btn.clicked.connect(self.reset)

        self.start_btn = QPushButton("▶  Start Focus")
        self.start_btn.setObjectName("Primary")
        self.start_btn.clicked.connect(self.toggle)

        self.skip_btn = QPushButton("Skip →")
        self.skip_btn.clicked.connect(self.skip)

        controls.addWidget(self.reset_btn)
        controls.addWidget(self.start_btn, 2)
        controls.addWidget(self.skip_btn)

        root.addLayout(controls)

        # Statistics
        stats = QHBoxLayout()
        stats.setSpacing(8)

        self.sessions_card, self.sessions_value = self.stat_card(
            "0", "SESSIONS", "✓"
        )
        self.minutes_card, self.minutes_value = self.stat_card(
            "0m", "FOCUS TIME", "◷"
        )
        self.streak_card, self.streak_value = self.stat_card(
            "0", "TODAY'S GOAL", "✦"
        )

        stats.addWidget(self.sessions_card)
        stats.addWidget(self.minutes_card)
        stats.addWidget(self.streak_card)

        root.addLayout(stats)

        # Daily goal
        goal_header = QHBoxLayout()

        goal_title = QLabel("DAILY FOCUS GOAL")
        goal_title.setObjectName("Subtitle")

        self.goal_label = QLabel("0 / 120 min")
        self.goal_label.setObjectName("Muted")

        goal_header.addWidget(goal_title)
        goal_header.addStretch()
        goal_header.addWidget(self.goal_label)

        root.addLayout(goal_header)

        self.goal_bar = QProgressBar()
        self.goal_bar.setRange(0, 120)
        self.goal_bar.setValue(0)
        self.goal_bar.setTextVisible(False)

        root.addWidget(self.goal_bar)

        # Footer
        self.footer = QLabel(
            "💜  Small steps. Strong focus. Great progress."
        )
        self.footer.setObjectName("Muted")
        self.footer.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        root.addWidget(self.footer)

        root.addStretch()

    def ring_resized(self, event):
        self.ring.update()
        if hasattr(self, "clock"):
            width = self.clock.sizeHint().width()
            height = self.clock.sizeHint().height()
            self.clock.setGeometry(
                (self.ring.width() - width) // 2,
                (self.ring.height() - height) // 2,
                width,
                height
            )

    def stat_card(self, value, caption, icon):
        card = QFrame()
        card.setObjectName("MiniCard")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(8, 11, 8, 11)
        layout.setSpacing(4)

        icon_label = QLabel(icon)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet(
            "color: #a78bfa; font-size: 16px;"
        )

        value_label = QLabel(value)
        value_label.setObjectName("BigStat")
        value_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        caption_label = QLabel(caption)
        caption_label.setObjectName("Muted")
        caption_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        caption_label.setStyleSheet("font-size: 8px;")

        layout.addWidget(icon_label)
        layout.addWidget(value_label)
        layout.addWidget(caption_label)

        return card, value_label

    # -----------------------------------------------------
    # Timer logic
    # -----------------------------------------------------

    def duration_for_mode(self):
        return {
            "focus": self.focus_minutes,
            "short": self.short_minutes,
            "long": self.long_minutes,
        }[self.mode]

    def change_mode(self, mode):
        if mode not in ("focus", "short", "long"):
            return

        self.timer.stop()
        self.running = False
        self.mode = mode

        self.total_seconds = self.duration_for_mode() * 60
        self.remaining = self.total_seconds

        self.start_btn.setText(
            "▶  Start Focus" if mode == "focus"
            else "▶  Start Break"
        )

        self.timer_caption.setText("READY WHEN YOU ARE")
        self.update_ui()

    def toggle(self):
        if self.running:
            self.timer.stop()
            self.running = False
            self.start_btn.setText("▶  Resume")
            self.timer_caption.setText("PAUSED · TAKE YOUR TIME")
        else:
            if self.remaining <= 0:
                self.remaining = self.total_seconds

            self.timer.start()
            self.running = True
            self.start_btn.setText("Ⅱ  Pause")
            self.timer_caption.setText("YOU'RE IN THE ZONE ✦")

    def tick(self):
        if self.remaining > 0:
            self.remaining -= 1

            if self.mode == "focus":
                self.focus_seconds_today += 1

            self.update_ui()

        if self.remaining <= 0:
            self.complete_session()

    def complete_session(self):
        self.timer.stop()
        self.running = False

        QApplication.beep()

        if self.mode == "focus":
            self.completed_sessions += 1
            self.session_value.setText(
                str(self.completed_sessions)
            )

            if self.completed_sessions % 4 == 0:
                next_mode = "long"
                message = (
                    "Amazing work! Four focus sessions complete. "
                    "A longer break is ready."
                )
            else:
                next_mode = "short"
                message = (
                    "Focus session complete! "
                    "Take a short break."
                )

        else:
            next_mode = "focus"
            message = (
                "Break complete! "
                "You're ready for another focus session."
            )

        self.timer_caption.setText("✦ SESSION COMPLETE")
        self.footer.setText(message)

        self.start_btn.setText("▶  Next Session")
        self.update_ui()

        self.pending_mode = next_mode

    def skip(self):
        self.timer.stop()
        self.running = False

        if self.mode == "focus":
            next_mode = "short"
        else:
            next_mode = "focus"

        self.change_mode(next_mode)
        self.footer.setText("Session skipped. Fresh start!")

    def reset(self):
        self.timer.stop()
        self.running = False

        self.total_seconds = self.duration_for_mode() * 60
        self.remaining = self.total_seconds

        self.start_btn.setText(
            "▶  Start Focus" if self.mode == "focus"
            else "▶  Start Break"
        )

        self.timer_caption.setText("READY WHEN YOU ARE")
        self.update_ui()

    # -----------------------------------------------------
    # Task and settings
    # -----------------------------------------------------

    def set_task(self, text):
        self.task = text.strip()

    def settings(self):
        focus, ok = QInputDialog.getInt(
            self, "Focus settings",
            "Focus duration (minutes):",
            self.focus_minutes, 1, 180
        )
        if not ok:
            return

        short, ok = QInputDialog.getInt(
            self, "Break settings",
            "Short break (minutes):",
            self.short_minutes, 1, 60
        )
        if not ok:
            return

        long, ok = QInputDialog.getInt(
            self, "Break settings",
            "Long break (minutes):",
            self.long_minutes, 1, 90
        )
        if not ok:
            return

        self.focus_minutes = focus
        self.short_minutes = short
        self.long_minutes = long

        self.reset()
        self.footer.setText("Your timer settings were updated.")

    # -----------------------------------------------------
    # Display
    # -----------------------------------------------------

    def update_ui(self):
        minutes = self.remaining // 60
        seconds = self.remaining % 60

        self.clock.setText(f"{minutes:02d}:{seconds:02d}")

        progress = (
            (self.total_seconds - self.remaining)
            / self.total_seconds
            if self.total_seconds else 0
        )

        self.ring.set_progress(progress)

        titles = {
            "focus": "DEEP FOCUS",
            "short": "SHORT BREAK",
            "long": "LONG BREAK",
        }

        self.mode_title.setText(titles[self.mode])

        for key, button in self.mode_buttons.items():
            button.setObjectName(
                "ModeActive" if key == self.mode else "Mode"
            )
            button.style().unpolish(button)
            button.style().polish(button)

        minutes_today = self.focus_seconds_today // 60

        self.sessions_value.setText(
            str(self.completed_sessions)
        )
        self.minutes_value.setText(
            f"{minutes_today}m"
        )
        self.streak_value.setText(
            f"{min(120, minutes_today)}"
        )

        self.goal_bar.setValue(
            min(120, minutes_today)
        )

        self.goal_label.setText(
            f"{min(120, minutes_today)} / 120 min"
        )

        self.ring.update()

    # -----------------------------------------------------
    # Keyboard shortcuts
    # -----------------------------------------------------

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Space:
            self.toggle()
        elif event.key() == Qt.Key.Key_R:
            self.reset()
        else:
            super().keyPressEvent(event)


def build(shell):
    return FocusTimer(shell)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = build(None)
    window.resize(480, 800)
    window.setWindowTitle("GridOS Focus Timer")
    window.show()

    sys.exit(app.exec())
