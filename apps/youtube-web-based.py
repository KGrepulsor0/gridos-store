from pathlib import Path
from PyQt6.QtWidgets import QVBoxLayout, QWidget, QHBoxLayout, QPushButton
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage, QWebEngineSettings
from PyQt6.QtCore import QUrl, Qt

APP_META = {
    "id": "youtube",
    "name": "YouTube",
    "sub": "Mobile Web",
    "version": "1.0",
    "category": "Media",
    "author": "GridOS",
    "icon": "browser",
    "order": 16,
    "description": "Mobile-optimized YouTube player with persistent login and touch navigation.",
}

MOBILE_UA = (
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Mobile Safari/537.36"
)


def nav_btn(text):
    btn = QPushButton(text)
    btn.setFixedHeight(36)
    btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    btn.setStyleSheet(
        "QPushButton{background:#18181b; color:#f4f4f5; border:1px solid #27272a;"
        "border-radius:8px; font-size:14px; font-weight:bold; padding:0 14px;}"
        "QPushButton:pressed{background:#27272a;}"
    )
    return btn


def build(shell):
    root = QWidget()
    root.setStyleSheet("background:#0f0f0f;")
    lay = QVBoxLayout(root)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(0)

    # Dedicated profile so mobile UA & cookies stay isolated from other apps
    storage_dir = Path.home() / ".local" / "share" / "gridos_youtube"
    storage_dir.mkdir(parents=True, exist_ok=True)

    profile = QWebEngineProfile("gridos_youtube", root)
    profile.setHttpUserAgent(MOBILE_UA)
    profile.setPersistentStoragePath(str(storage_dir))
    profile.setCachePath(str(storage_dir / "cache"))
    profile.setPersistentCookiesPolicy(
        QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies
    )

    page = QWebEnginePage(profile, root)
    view = QWebEngineView(root)
    view.setPage(page)

    # Enable smooth playback & fullscreen API support
    settings = view.settings()
    settings.setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)
    settings.setAttribute(QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, False)
    settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)

    view.setUrl(QUrl("https://m.youtube.com"))

    # Compact top navigation bar
    bar = QHBoxLayout()
    bar.setContentsMargins(6, 4, 6, 4)
    bar.setSpacing(6)
    back_btn = nav_btn("←")
    home_btn = nav_btn("Home")
    reload_btn = nav_btn("↻")

    back_btn.clicked.connect(view.back)
    home_btn.clicked.connect(lambda: view.setUrl(QUrl("https://m.youtube.com")))
    reload_btn.clicked.connect(view.reload)

    bar.addWidget(back_btn)
    bar.addWidget(home_btn)
    bar.addStretch()
    bar.addWidget(reload_btn)

    lay.addLayout(bar)
    lay.addWidget(view, 1)

    return root
