from pathlib import Path
from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtGui import QPixmap, QIcon, QImage
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QGridLayout, QDialog
)

APP_META = {"id": "gallery", "name": "Gallery", "icon": "files", "order": 15}
PICTURES = Path.home() / "Pictures"


class GalleryView(QWidget):
    def __init__(self, shell=None):
        super().__init__()
        self.setStyleSheet("background:#100f17; color:white;")
        lay = QVBoxLayout(self)
        title = QLabel("RE:GALLERY")
        title.setStyleSheet("font-size:20px; font-weight:bold; color:#c18aff;")
        lay.addWidget(title)
        self.grid_w = QWidget()
        self.grid = QGridLayout(self.grid_w)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.grid_w)
        lay.addWidget(scroll, 1)

    def showEvent(self, event):
        super().showEvent(event)
        self.load_photos()

    def load_photos(self):
        while self.grid.count():
            w = self.grid.takeAt(0).widget()
            if w:
                w.deleteLater()
        PICTURES.mkdir(exist_ok=True)
        exts = {".jpg", ".jpeg", ".png", ".webp", ".mp4"}
        files = sorted(
            [p for p in PICTURES.iterdir() if p.suffix.lower() in exts],
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        for i, path in enumerate(files):
            btn = QPushButton()
            btn.setFixedSize(200, 160)
            if path.suffix.lower() == ".mp4":
                btn.setText("▶ " + path.stem[-6:])
                btn.setStyleSheet("background:#24202c; color:#d8b4ff; font-weight:bold; border-radius:10px;")
            else:
                pm = QPixmap(str(path)).scaled(
                    190, 150, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
                )
                btn.setIcon(QIcon(pm))
                btn.setIconSize(QSize(190, 150))
            btn.clicked.connect(lambda _=False, p=path: self.open_viewer(p))
            self.grid.addWidget(btn, i // 2, i % 2)

    def play_video(self, path):
        import cv2
        d = QDialog(self)
        d.setStyleSheet("background:#08070c; color:white;")
        d.setFixedSize(self.width() - 16, min(self.height() - 40, 560))
        d.move(self.mapToGlobal(self.rect().topLeft()))
        vl = QVBoxLayout(d)
        lbl = QLabel()
        vl.addWidget(lbl)
        cap = cv2.VideoCapture(str(path))
        t = QTimer(d)

        def step():
            ok, f = cap.read()
            if not ok:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                return
            f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
            h, w, _ = f.shape
            img = QImage(f.data, w, h, 3 * w, QImage.Format.Format_RGB888)
            lbl.setPixmap(QPixmap.fromImage(img).scaled(self.width() - 40, 440, Qt.AspectRatioMode.KeepAspectRatio))

        t.timeout.connect(step)
        t.start(66)
        row = QHBoxLayout()
        del_b = QPushButton("Delete")
        del_b.clicked.connect(lambda: (t.stop(), cap.release(), path.unlink(missing_ok=True), d.accept(), self.load_photos()))
        cls_b = QPushButton("Close")
        cls_b.clicked.connect(lambda: (t.stop(), cap.release(), d.accept()))
        row.addWidget(del_b)
        row.addWidget(cls_b)
        vl.addLayout(row)
        d.exec()
        t.stop()
        cap.release()

    def open_viewer(self, path):
        if path.suffix.lower() == ".mp4":
            return self.play_video(path)
        d = QDialog(self)
        d.setStyleSheet("background:#08070c; color:white;")
        d.setFixedSize(self.width() - 16, min(self.height() - 40, 560))
        d.move(self.mapToGlobal(self.rect().topLeft()))
        vl = QVBoxLayout(d)
        img = QLabel()
        img.setPixmap(QPixmap(str(path)).scaled(self.width() - 40, 440, Qt.AspectRatioMode.KeepAspectRatio))
        vl.addWidget(img)
        row = QHBoxLayout()
        rot_b = QPushButton("↻ Rotate")
        rot_b.clicked.connect(lambda: self.rotate_img(path, img))
        flip_b = QPushButton("⇆ Flip")
        flip_b.clicked.connect(lambda: self.edit_img(path, img, "flip"))
        bw_b = QPushButton("◐ B&W")
        bw_b.clicked.connect(lambda: self.edit_img(path, img, "bw"))
        del_b = QPushButton("Delete")
        del_b.clicked.connect(lambda: (path.unlink(missing_ok=True), d.accept(), self.load_photos()))
        cls_b = QPushButton("Close")
        cls_b.clicked.connect(d.accept)
        row.addWidget(rot_b)
        row.addWidget(flip_b)
        row.addWidget(bw_b)
        row.addWidget(del_b)
        row.addWidget(cls_b)
        vl.addLayout(row)
        d.exec()

    def edit_img(self, path, img_lbl, mode):
        import cv2
        im = cv2.imread(str(path))
        if im is None:
            return
        im = cv2.flip(im, 1) if mode == "flip" else cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        cv2.imwrite(str(path), im)
        img_lbl.setPixmap(QPixmap(str(path)).scaled(self.width() - 40, 440, Qt.AspectRatioMode.KeepAspectRatio))
        self.load_photos()

    def rotate_img(self, path, img_lbl):
        import cv2
        im = cv2.imread(str(path))
        if im is not None:
            cv2.imwrite(str(path), cv2.rotate(im, cv2.ROTATE_90_CLOCKWISE))
            img_lbl.setPixmap(QPixmap(str(path)).scaled(self.width() - 40, 440, Qt.AspectRatioMode.KeepAspectRatio))
            self.load_photos()


def build(shell):
    return GalleryView(shell)
