import json
from datetime import date
from pathlib import Path
from urllib.parse import urlencode

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QLabel, QPushButton, QStackedWidget)
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply

APP_META = {
    "id": "my_weather",      # Matches filename my_weather.py
    "name": "Weather",
    "icon": "browser",       # There is no built-in weather icon
    "order": 12
}

SAVE_FILE = Path.home() / ".my_weather.json"
DEFAULT = {"name": "New York", "lat": 40.71, "lon": -74.01, "unit": "fahrenheit"}

# Open-Meteo weather codes
CODES = {0: "Clear", 1: "Mostly clear", 2: "Partly cloudy", 3: "Cloudy",
         45: "Fog", 48: "Freezing fog", 51: "Light drizzle", 53: "Drizzle",
         55: "Heavy drizzle", 56: "Freezing drizzle", 57: "Freezing drizzle",
         61: "Light rain", 63: "Rain", 65: "Heavy rain", 66: "Freezing rain",
         67: "Freezing rain", 71: "Light snow", 73: "Snow", 75: "Heavy snow",
         77: "Snow grains", 80: "Light showers", 81: "Showers",
         82: "Heavy showers", 85: "Snow showers", 86: "Heavy snow showers",
         95: "Thunderstorm", 96: "Storm with hail", 99: "Storm with hail"}


def load_settings():
    try:
        saved = json.loads(SAVE_FILE.read_text())
        return {key: saved.get(key, value) for key, value in DEFAULT.items()}
    except (OSError, ValueError, AttributeError):
        return dict(DEFAULT)


def save_settings(settings):
    try:
        SAVE_FILE.write_text(json.dumps(settings))
    except OSError:
        pass   # the app still works without saving


def button(text, height=44):
    btn = QPushButton(text)
    btn.setMinimumHeight(height)
    btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    btn.setStyleSheet(
        "QPushButton{background:#141417; color:#38bdf8; border:1px solid #27272a;"
        "border-radius:12px; font-size:16px; font-weight:bold; padding:0;}"
        "QPushButton:pressed{background:#27272a;}")
    return btn


def label(size=16, color="#f4f4f5"):
    item = QLabel()
    item.setAlignment(Qt.AlignmentFlag.AlignCenter)
    item.setWordWrap(True)
    item.setStyleSheet(f"color:{color}; font-size:{size}px;")
    return item


def build(shell):
    root = QStackedWidget()
    root.setStyleSheet("background:#0d0d0f;")
    net = QNetworkAccessManager(root)
    settings = load_settings()
    state = {"request": 0, "typed": ""}

    # ---------- Forecast page ----------
    home = QWidget()
    lay = QVBoxLayout(home)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(8)

    city = label(22)
    temp = label(64, "#38bdf8")
    details = label(16)
    status = label(14, "#a1a1aa")
    for item in (city, temp, details):
        lay.addWidget(item)

    days = []
    for _ in range(5):
        row = label(16)
        row.setStyleSheet("background:#141417; color:#f4f4f5; border:1px solid #27272a;"
                          "border-radius:12px; font-size:16px; padding:8px;")
        lay.addWidget(row)
        days.append(row)

    lay.addStretch()
    lay.addWidget(status)
    bar = QHBoxLayout()
    city_btn, unit_btn, refresh_btn = button("City"), button("°F / °C"), button("Refresh")
    for btn in (city_btn, unit_btn, refresh_btn):
        bar.addWidget(btn)
    lay.addLayout(bar)
    root.addWidget(home)

    # ---------- City search page ----------
    search = QWidget()
    s_lay = QVBoxLayout(search)
    s_lay.setContentsMargins(16, 16, 16, 16)
    s_lay.setSpacing(12)
    prompt = label(16, "#a1a1aa")
    typed = label(28)
    s_lay.addWidget(prompt)
    s_lay.addWidget(typed)
    s_lay.addStretch()

    keys = QGridLayout()
    keys.setSpacing(4)
    for r, letters in enumerate(["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM-'"]):
        for c, letter in enumerate(letters):
            btn = button(letter)
            btn.clicked.connect(lambda _, k=letter: type_key(k))
            keys.addWidget(btn, r, c)
    s_lay.addLayout(keys)

    actions = QHBoxLayout()
    back_btn, space_btn = button("Back"), button("Space")
    erase_btn, go_btn = button("⌫"), button("Search")
    for btn in (back_btn, space_btn, erase_btn, go_btn):
        actions.addWidget(btn)
    s_lay.addLayout(actions)
    root.addWidget(search)

    # ---------- Network ----------
    def fetch(url, params, on_data, on_fail):
        state["request"] += 1
        number = state["request"]
        request = QNetworkRequest(QUrl(url + "?" + urlencode(params)))
        request.setTransferTimeout(10000)
        reply = net.get(request)

        def finished():
            reply.deleteLater()
            if number != state["request"]:
                return   # a newer request replaced this one
            if reply.error() != QNetworkReply.NetworkError.NoError:
                return on_fail("Can’t connect. Check Wi-Fi and try again.")
            try:
                on_data(json.loads(bytes(reply.readAll())))
            except (ValueError, KeyError, TypeError, IndexError):
                on_fail("The weather service sent an unexpected reply. Try again.")

        reply.finished.connect(finished)

    def show_forecast(data):
        now, daily = data["current"], data["daily"]
        unit = "°F" if settings["unit"] == "fahrenheit" else "°C"
        temp.setText(f"{round(now['temperature_2m'])}{unit}")
        details.setText(
            f"{CODES.get(now['weather_code'], 'Unknown')}\n"
            f"Feels like {round(now['apparent_temperature'])}{unit}, "
            f"humidity {now['relative_humidity_2m']}%")
        for i, row in enumerate(days):
            day = date.fromisoformat(daily["time"][i])
            rain = daily["precipitation_probability_max"][i]
            chance = f", {rain}% rain/snow" if rain is not None else ""
            row.setText(
                f"{'Today' if i == 0 else day.strftime('%a')}: "
                f"{CODES.get(daily['weather_code'][i], 'Unknown')}\n"
                f"High {round(daily['temperature_2m_max'][i])}°, "
                f"low {round(daily['temperature_2m_min'][i])}°{chance}")
        status.setText(f"Updated {now['time'][-5:]} local time. Data: Open-Meteo.com")

    def refresh():
        city.setText(settings["name"])
        status.setText("Loading…")
        fetch("https://api.open-meteo.com/v1/forecast", {
            "latitude": settings["lat"],
            "longitude": settings["lon"],
            "current": "temperature_2m,apparent_temperature,"
                       "relative_humidity_2m,weather_code",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
                     "precipitation_probability_max",
            "temperature_unit": settings["unit"],
            "timezone": "auto",
            "forecast_days": 5
        }, show_forecast, status.setText)

    def clear_forecast():
        temp.setText("--")
        details.setText("")
        for row in days:
            row.setText("")

    # ---------- Actions ----------
    def type_key(key):
        if key == "⌫":
            state["typed"] = state["typed"][:-1]
        elif len(state["typed"]) < 30:
            state["typed"] += key
        typed.setText(state["typed"].title())

    def open_search():
        state["typed"] = ""
        typed.setText("")
        prompt.setText("Type a city name")
        root.setCurrentWidget(search)

    def found_city(data):
        if not data.get("results"):
            prompt.setText("City not found. Check the spelling.")
            return
        match = data["results"][0]
        place = [match["name"], match.get("admin1"), match.get("country")]
        settings.update(name=", ".join(p for p in place if p),
                        lat=match["latitude"], lon=match["longitude"])
        save_settings(settings)
        root.setCurrentWidget(home)
        clear_forecast()
        refresh()

    def search_city():
        name = state["typed"].strip()
        if not name:
            return
        prompt.setText("Searching…")
        fetch("https://geocoding-api.open-meteo.com/v1/search",
              {"name": name, "count": 1}, found_city, prompt.setText)

    def close_search():
        root.setCurrentWidget(home)
        refresh()

    def switch_unit():
        settings["unit"] = "celsius" if settings["unit"] == "fahrenheit" else "fahrenheit"
        save_settings(settings)
        clear_forecast()
        refresh()

    city_btn.clicked.connect(open_search)
    unit_btn.clicked.connect(switch_unit)
    refresh_btn.clicked.connect(refresh)
    back_btn.clicked.connect(close_search)
    space_btn.clicked.connect(lambda: type_key(" "))
    erase_btn.clicked.connect(lambda: type_key("⌫"))
    go_btn.clicked.connect(search_city)

    clear_forecast()
    refresh()
    return root


if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    win = build(None)
    win.resize(480, 714)
    win.show()
    sys.exit(app.exec())
