from pathlib import Path
from PyQt6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtMultimedia import QAudioOutput, QMediaPlayer

APP_META = {
    "id": "muse",
    "name": "MUSE",
    "sub": "Music Player",
    "icon": "notes",
    "order": 12,
}

MUSIC_EXTS = ("*.mp3", "*.wav", "*.flac", "*.ogg", "*.m4a")


def _fmt(ms: int) -> str:
    s = max(0, ms // 1000)
    return f"{s // 60}:{s % 60:02d}"


def build(shell):
    root = QWidget()
    root.setStyleSheet("""
        QWidget { background: #090909; color: #f4f4f5; font-family: Arial, sans-serif; }
        QLabel#logo { color: #1ed760; font-size: 24px; font-weight: bold; }
        QPushButton {
            background: #18181b; color: #f4f4f5; border: 1px solid #27272a;
            border-radius: 10px; padding: 10px 14px; font-size: 13px; font-weight: bold;
        }
        QPushButton:hover { background: #27272a; }
        QPushButton#green {
            background: #1ed760; color: #052e16; border: none; border-radius: 18px;
        }
        QPushButton#green:hover { background: #42ed7c; }
        QPushButton#playBtn {
            background: #f4f4f5; color: #09090b; border: none;
            border-radius: 22px; min-width: 44px; min-height: 44px; font-size: 16px;
        }
        QPushButton#playBtn:hover { background: #1ed760; }
        QListWidget {
            background: #121215; border: 1px solid #27272a; border-radius: 12px;
            padding: 6px; font-size: 14px; outline: none;
        }
        QListWidget::item {
            padding: 12px 10px; border-radius: 8px; margin-bottom: 4px;
            color: #f4f4f5; background: #18181b;
        }
        QListWidget::item:selected { background: #1ed760; color: #052e16; font-weight: bold; }
        QSlider::groove:horizontal { height: 5px; background: #27272a; border-radius: 3px; }
        QSlider::sub-page:horizontal { background: #1ed760; border-radius: 3px; }
        QSlider::handle:horizontal {
            background: #f4f4f5; width: 14px; height: 14px; margin: -5px 0; border-radius: 7px;
        }
    """)

    player = QMediaPlayer(root)
    audio = QAudioOutput(root)
    audio.setVolume(0.7)
    player.setAudioOutput(audio)

    songs = []  # list of Path
    current_idx = [-1]

    lay = QVBoxLayout(root)
    lay.setContentsMargins(14, 14, 14, 12)
    lay.setSpacing(12)

    # Header
    hdr = QHBoxLayout()
    logo = QLabel("♫ MUSE")
    logo.setObjectName("logo")
    hdr.addWidget(logo)
    hdr.addStretch()

    add_btn = QPushButton("+ Add Music")
    add_btn.setObjectName("green")
    hdr.addWidget(add_btn)
    lay.addLayout(hdr)

    # Song list
    list_widget = QListWidget()
    lay.addWidget(list_widget, 1)

    # Now playing bar
    now_title = QLabel("Nothing playing")
    now_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #f4f4f5;")
    now_sub = QLabel("Tap + Add Music to load local tracks")
    now_sub.setStyleSheet("font-size: 12px; color: #a1a1aa;")
    lay.addWidget(now_title)
    lay.addWidget(now_sub)

    # Seek bar
    seek_row = QHBoxLayout()
    cur_lbl = QLabel("0:00")
    cur_lbl.setStyleSheet("font-size: 11px; color: #a1a1aa;")
    dur_lbl = QLabel("0:00")
    dur_lbl.setStyleSheet("font-size: 11px; color: #a1a1aa;")
    seek = QSlider(Qt.Orientation.Horizontal)
    seek.setRange(0, 0)
    seek_row.addWidget(cur_lbl)
    seek_row.addWidget(seek, 1)
    seek_row.addWidget(dur_lbl)
    lay.addLayout(seek_row)

    # Playback controls
    ctrl = QHBoxLayout()
    ctrl.addStretch()
    prev_btn = QPushButton("|◀")
    play_btn = QPushButton("▶")
    play_btn.setObjectName("playBtn")
    next_btn = QPushButton("▶|")
    for b in (prev_btn, play_btn, next_btn):
        ctrl.addWidget(b)
    ctrl.addStretch()
    lay.addLayout(ctrl)

    def play_index(idx: int):
        if not songs or idx < 0 or idx >= len(songs):
            return
        current_idx[0] = idx
        p = songs[idx]
        list_widget.setCurrentRow(idx)
        player.setSource(QUrl.fromLocalFile(str(p)))
        player.play()
        now_title.setText(p.stem)
        now_sub.setText(str(p.parent.name))
        play_btn.setText("Ⅱ")

    def toggle_play():
        if current_idx[0] == -1 and songs:
            play_index(0)
            return
        if player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            player.pause()
            play_btn.setText("▶")
        else:
            player.play()
            play_btn.setText("Ⅱ")

    def add_music():
        dlg = QFileDialog(root, "Select Music Files", str(Path.home()))
        dlg.setFileMode(QFileDialog.FileMode.ExistingFiles)
        dlg.setNameFilter("Audio Files (" + " ".join(MUSIC_EXTS) + ");;All Files (*)")
        dlg.setOption(QFileDialog.Option.DontUseNativeDialog, True)
        dlg.setStyleSheet("""
            QFileDialog, QDialog, QWidget { background: #141417; color: #f4f4f5; }
            QLineEdit, QComboBox, QListView, QTreeView {
                background: #1c1c21; color: #f4f4f5; border: 1px solid #3f3f46;
            }
            QPushButton {
                background: #27272a; color: #f4f4f5; border: 1px solid #3f3f46;
                border-radius: 6px; padding: 6px 12px;
            }
            QHeaderView::section { background: #1c1c21; color: #f4f4f5; padding: 4px; }
        """)
        dlg.resize(450, 520)
        if dlg.exec():
            for f in dlg.selectedFiles():
                p = Path(f)
                if p not in songs:
                    songs.append(p)
                    item = QListWidgetItem(f"♫  {p.stem}")
                    list_widget.addItem(item)
            if current_idx[0] == -1 and songs:
                now_sub.setText(f"{len(songs)} track(s) loaded — tap a song to play")

    add_btn.clicked.connect(add_music)
    list_widget.itemClicked.connect(lambda item: play_index(list_widget.row(item)))
    play_btn.clicked.connect(toggle_play)
    prev_btn.clicked.connect(lambda: play_index((current_idx[0] - 1) % len(songs)) if songs else None)
    next_btn.clicked.connect(lambda: play_index((current_idx[0] + 1) % len(songs)) if songs else None)

    player.positionChanged.connect(lambda pos: (
        seek.blockSignals(True),
        seek.setValue(pos),
        seek.blockSignals(False),
        cur_lbl.setText(_fmt(pos)),
    ))
    player.durationChanged.connect(lambda dur: (
        seek.setRange(0, dur),
        dur_lbl.setText(_fmt(dur)),
    ))
    seek.sliderMoved.connect(player.setPosition)

    return root
