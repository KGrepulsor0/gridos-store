import shutil
from datetime import datetime
from pathlib import Path

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSizePolicy
from PyQt6.QtCore import Qt, QProcess
from PyQt6.QtGui import QImage, QPixmap

try:
    from PyQt6.QtMultimedia import (QCamera, QMediaCaptureSession,
                                    QMediaDevices, QVideoSink)
except ImportError:
    QCamera = None     # webcam support is missing; the Pi camera can still work

APP_META = {
    "id": "my_camera",       # Matches filename my_camera.py
    "name": "Camera",
    "icon": "system",        # There is no built-in camera icon
    "order": 14
}

PHOTOS = Path.home() / "Pictures"
# Raspberry Pi camera tools (newer name first, then the older one)
PI_VIDEO = shutil.which("rpicam-vid") or shutil.which("libcamera-vid")
PI_STILL = shutil.which("rpicam-still") or shutil.which("libcamera-still")


class CameraView(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet("background:#0d0d0f;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(12)

        self.screen = QLabel()
        self.screen.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.screen.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        lay.addWidget(self.screen, 1)

        self.status = QLabel()
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status.setWordWrap(True)
        self.status.setStyleSheet("color:#f4f4f5; font-size:14px;")
        lay.addWidget(self.status)

        self.shutter = QPushButton("Take photo")
        self.shutter.setFixedHeight(56)
        self.shutter.setStyleSheet(
            "QPushButton{background:#38bdf8; color:#09090b; border:none;"
            "border-radius:12px; font-size:18px; font-weight:bold;}"
            "QPushButton:disabled{background:#27272a; color:#a1a1aa;}")
        self.shutter.clicked.connect(self.take_photo)
        mode_row = QHBoxLayout()
        self.btn_photo = QPushButton("Photo")
        self.btn_video = QPushButton("Video")
        for b in (self.btn_photo, self.btn_video):
            b.setFixedHeight(36)
            b.setStyleSheet("background:#27272a; color:#f4f4f5; border-radius:8px; font-weight:bold;")
            mode_row.addWidget(b)
        self.btn_photo.clicked.connect(lambda: self.set_mode("photo"))
        self.btn_video.clicked.connect(lambda: self.set_mode("video"))
        lay.addLayout(mode_row)
        lay.addWidget(self.shutter)

        self.preview = None    # Pi camera process
        self.still = None      # Pi photo process
        self.webcam = None
        self.frame = None      # newest picture from the camera
        self.buffer = b""
        self.mode = "photo"
        self.recording = False
        self.writer = None

    def set_mode(self, mode):
        self.mode = mode
        self.btn_photo.setStyleSheet("background:#38bdf8; color:#09090b; border-radius:8px; font-weight:bold;" if mode=="photo" else "background:#27272a; color:#f4f4f5; border-radius:8px; font-weight:bold;")
        self.btn_video.setStyleSheet("background:#ef4444; color:white; border-radius:8px; font-weight:bold;" if mode=="video" else "background:#27272a; color:#f4f4f5; border-radius:8px; font-weight:bold;")
        self.shutter.setText("Take photo" if mode=="photo" else ("Stop recording" if self.recording else "Record video"))

    # ---------- Start and stop ----------
    def start(self):
        self.frame = None
        self.shutter.setEnabled(False)
        self.status.setText("Starting camera…")
        if PI_VIDEO:
            self.start_pi()
        else:
            self.start_webcam()

    def stop(self):
        if self.preview:
            process, self.preview = self.preview, None
            process.kill()
            process.waitForFinished(2000)
        if self.webcam:
            self.webcam.stop()
            self.webcam = None
        self.buffer = b""

    def start_pi(self):
        process = self.preview = QProcess(self)
        process.readyReadStandardOutput.connect(self.read_pi)
        # Keep draining log messages so they don't pile up in memory
        process.readyReadStandardError.connect(process.readAllStandardError)

        def ended(*_):
            if self.preview is process:    # it stopped by itself
                self.preview = None
                self.start_webcam()        # maybe it's a USB webcam

        process.finished.connect(ended)
        process.errorOccurred.connect(
            lambda error: ended() if error == QProcess.ProcessError.FailedToStart else None)
        process.start(PI_VIDEO, ["-t", "0", "--codec", "mjpeg", "--width", "640",
                                 "--height", "480", "--framerate", "15",
                                 "--nopreview", "-o", "-"])

    def read_pi(self):
        if not self.preview:
            return
        self.buffer += bytes(self.preview.readAllStandardOutput())
        end = self.buffer.rfind(b"\xff\xd9")             # end of a JPEG
        if end < 0:
            return
        start = self.buffer.rfind(b"\xff\xd8", 0, end)   # its beginning
        if start >= 0:
            self.show_frame(QImage.fromData(self.buffer[start:end + 2]))
        self.buffer = self.buffer[end + 2:]

    def start_webcam(self):
        if QCamera is None or not QMediaDevices.videoInputs():
            self.status.setText("No camera found. Check that it’s plugged in.")
            return
        self.webcam = QCamera(QMediaDevices.defaultVideoInput(), self)
        self.session = QMediaCaptureSession(self)
        self.sink = QVideoSink(self)
        self.session.setCamera(self.webcam)
        self.session.setVideoSink(self.sink)
        self.sink.videoFrameChanged.connect(
            lambda video: self.show_frame(video.toImage()))
        self.webcam.errorOccurred.connect(
            lambda error, text: self.status.setText(f"Camera problem: {text}"))
        self.webcam.start()

    def show_frame(self, image):
        if image.isNull():
            return
        if self.frame is None:
            self.status.setText("")
            self.shutter.setEnabled(True)
        self.frame = image
        self.write_frame(image)
        self.screen.setPixmap(QPixmap.fromImage(image).scaled(
            self.screen.size(), Qt.AspectRatioMode.KeepAspectRatio))

    def write_frame(self, image):
        if not (self.recording and self.writer): return
        import numpy as np, cv2
        im = image.convertToFormat(QImage.Format.Format_RGB888)
        ptr = im.bits(); ptr.setsize(im.height() * im.bytesPerLine())
        arr = np.frombuffer(ptr, np.uint8).reshape((im.height(), im.bytesPerLine() // 3, 3))[:, :im.width(), :]
        self.writer.write(cv2.cvtColor(arr, cv2.COLOR_RGB2BGR))

    def toggle_record(self):
        import cv2
        if self.recording:
            self.recording = False
            if self.writer: self.writer.release(); self.writer = None
            self.shutter.setText("Record video")
            self.status.setText("Saved video to Pictures")
            return
        if self.frame is None: return
        PHOTOS.mkdir(exist_ok=True)
        path = PHOTOS / f"video_{datetime.now():%Y%m%d_%H%M%S}.mp4"
        self.writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 15.0, (self.frame.width(), self.frame.height()))
        self.recording = True
        self.shutter.setText("Stop recording")
        self.status.setText("● Recording…")

    # ---------- Photos ----------
    def take_photo(self):
        if self.mode == "video":
            self.toggle_record()
            return
        try:
            PHOTOS.mkdir(exist_ok=True)
        except OSError:
            self.status.setText("Can’t create the Pictures folder.")
            return
        path = PHOTOS / f"photo_{datetime.now():%Y%m%d_%H%M%S_%f}.jpg"

        if not (self.preview and PI_STILL):   # webcam: save the current frame
            saved = self.frame is not None and self.frame.save(str(path), "JPG", 92)
            self.status.setText(f"Saved {path.name} to Pictures" if saved
                                else "Couldn’t save the photo. Try again.")
            return

        # Pi camera: pause the preview and take a full-size photo
        self.stop()
        self.shutter.setEnabled(False)
        self.status.setText("Hold still…")
        process = self.still = QProcess(self)

        def done(*_):
            if self.still is not process:
                return
            self.still = None
            ok = (process.exitStatus() == QProcess.ExitStatus.NormalExit
                  and process.exitCode() == 0 and path.exists())
            if self.isVisible():
                self.start()
            self.status.setText(f"Saved {path.name} to Pictures" if ok
                                else "Couldn’t take the photo. Try again.")
            # Leave the message up when the preview comes back
            if self.preview:
                self.frame = QImage()
                self.shutter.setEnabled(True)

        process.finished.connect(done)
        process.errorOccurred.connect(
            lambda error: done() if error == QProcess.ProcessError.FailedToStart else None)
        process.start(PI_STILL, ["--nopreview", "-t", "1000", "-o", str(path)])

    # Only use the camera while the app is on screen
    def showEvent(self, event):
        if not (self.preview or self.webcam or self.still):
            self.start()

    def hideEvent(self, event):
        self.stop()


def build(shell):
    return CameraView()


if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    win = build(None)
    win.resize(480, 714)
    win.show()
    code = app.exec()
    win.stop()
    sys.exit(code)
