
import sys
from datetime import datetime

from PyQt6.QtCore import Qt, QTimer, QPointF
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import (
    QApplication,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QSizePolicy,
)

APP_META = {
    "id": "clock",
    "name": "Clock",
    "sub": "Time & Date",
    "icon": "system",
}


class AnalogClock(QWidget):

    def __init__(self):
        super().__init__()
        self.setMinimumSize(220, 220)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )
        self.now = datetime.now()

    def set_time(self, now):
        self.now = now
        self.update()

    def paintEvent(self, event):
        side = min(self.width(), self.height())

        painter = QPainter(self)
        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        painter.translate(
            self.width() / 2,
            self.height() / 2
        )

        painter.scale(side / 240, side / 240)

        # Clock background
        painter.setPen(QPen(QColor("#3f3f46"), 2))
        painter.setBrush(QColor("#18181b"))
        painter.drawEllipse(QPointF(0, 0), 112, 112)

        # Hour markers
        for hour in range(12):
            painter.save()
            painter.rotate(hour * 30)

            if hour % 3 == 0:
                painter.setPen(QPen(QColor("#38bdf8"), 3))
                painter.drawLine(0, -96, 0, -82)
            else:
                painter.setPen(QPen(QColor("#71717a"), 2))
                painter.drawLine(0, -94, 0, -86)

            painter.restore()

        # Clock numbers
        painter.setPen(QColor("#f4f4f5"))
        painter.setFont(QFont("Sans Serif", 11, QFont.Weight.DemiBold))

        for hour in range(1, 13):
            painter.save()
            painter.rotate(hour * 30)
            painter.drawText(
                -12, -66, 24, 24,
                Qt.AlignmentFlag.AlignCenter,
                str(hour)
            )
            painter.restore()

        # Calculate hand angles
        hour_angle = (
            self.now.hour % 12 + self.now.minute / 60
        ) * 30

        minute_angle = (
            self.now.minute + self.now.second / 60
        ) * 6

        second_angle = self.now.second * 6

        # Hour hand
        painter.save()
        painter.rotate(hour_angle)
        painter.setPen(QPen(
            QColor("#f4f4f5"), 7,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap
        ))
        painter.drawLine(0, 8, 0, -48)
        painter.restore()

        # Minute hand
        painter.save()
        painter.rotate(minute_angle)
        painter.setPen(QPen(
            QColor("#38bdf8"), 5,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap
        ))
        painter.drawLine(0, 10, 0, -76)
        painter.restore()

        # Second hand
        painter.save()
        painter.rotate(second_angle)
        painter.setPen(QPen(
            QColor("#f97316"), 2,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap
        ))
        painter.drawLine(0, 16, 0, -84)
        painter.restore()

        # Center point
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#f97316"))
        painter.drawEllipse(QPointF(0, 0), 5, 5)

        painter.end()


def build(shell):

    window = QWidget()

    layout = QVBoxLayout(window)
    layout.setContentsMargins(18, 14, 18, 18)
    layout.setSpacing(12)

    # GridOS header
    if shell is not None and hasattr(shell, "_app_header"):
        layout.addLayout(
            shell._app_header(APP_META["name"])
        )

    # Heading
    heading = QLabel("YOUR LOCAL TIME")
    heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
    heading.setStyleSheet("""
        color: #a1a1aa;
        font-size: 12px;
        font-weight: bold;
    """)
    layout.addWidget(heading)

    # Digital clock
    digital_time = QLabel("--:--:--")
    digital_time.setAlignment(Qt.AlignmentFlag.AlignCenter)
    digital_time.setStyleSheet("""
        color: #f4f4f5;
        font-size: 48px;
        font-weight: bold;
    """)
    digital_time.setMinimumHeight(74)
    layout.addWidget(digital_time)

    # Date
    date_label = QLabel("")
    date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    date_label.setStyleSheet("""
        color: #a1a1aa;
        font-size: 16px;
    """)
    layout.addWidget(date_label)

    # Analog clock
    clock_face = AnalogClock()
    layout.addWidget(clock_face, 1)

    # Time format controls
    mode_row = QHBoxLayout()

    mode_label = QLabel("TIME FORMAT")
    mode_label.setStyleSheet("""
        color: #a1a1aa;
        font-size: 12px;
        font-weight: bold;
    """)

    mode_row.addWidget(mode_label)
    mode_row.addStretch()

    use_24_hour = {"enabled": True}

    format_button = QPushButton("24-HOUR")
    format_button.setCheckable(True)
    format_button.setChecked(True)
    format_button.setMinimumHeight(42)
    format_button.setMinimumWidth(112)

    format_button.setStyleSheet("""
        QPushButton {
            background: #27272a;
            color: #f4f4f5;
            border: 1px solid #3f3f46;
            border-radius: 9px;
            padding: 8px 14px;
            font-weight: bold;
        }

        QPushButton:checked {
            background: #075985;
            border-color: #38bdf8;
        }

        QPushButton:pressed {
            background: #0c4a6e;
        }
    """)

    mode_row.addWidget(format_button)
    layout.addLayout(mode_row)

    # Status
    status_label = QLabel("Live clock")
    status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    status_label.setStyleSheet("""
        color: #71717a;
        font-size: 12px;
    """)
    layout.addWidget(status_label)

    # Update clock every second
    def update_clock():

        now = datetime.now()

        if use_24_hour["enabled"]:
            digital_time.setText(
                now.strftime("%H:%M:%S")
            )
        else:
            digital_time.setText(
                now.strftime("%I:%M:%S %p")
            )

        date_label.setText(
            now.strftime("%A, %d %B %Y")
        )

        clock_face.set_time(now)

    # Switch between 12-hour and 24-hour formats
    def toggle_format(checked):

        use_24_hour["enabled"] = checked

        format_button.setText(
            "24-HOUR" if checked else "12-HOUR"
        )

        update_clock()

    format_button.toggled.connect(toggle_format)

    timer = QTimer(window)
    timer.timeout.connect(update_clock)
    timer.start(1000)

    update_clock()

    # GridOS dark theme
    window.setStyleSheet("""
        QWidget {
            background: #09090b;
            color: #f4f4f5;
        }
    """)

    window._clock_timer = timer

    return window


# Standalone testing outside GridOS
if __name__ == "__main__":

    app = QApplication(sys.argv)

    win = build(None)
    win.resize(480, 800)
    win.show()

    sys.exit(app.exec())
