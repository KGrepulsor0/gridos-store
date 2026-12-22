
import os
import sys
import shutil
import subprocess
from pathlib import Path

from PyQt6.QtCore import Qt, QUrl, QSize
from PyQt6.QtGui import QDesktopServices, QAction
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QListWidget, QListWidgetItem,
    QFrame, QProgressBar, QMessageBox, QInputDialog,
    QMenu, QAbstractItemView, QScrollArea, QSizePolicy
)

APP_META = {
    "id": "files",
    "name": "File Manager",
    "sub": "Storage & Files",
    "icon": "files",
}


class FileManager(QWidget):

    PURPLE = "#8b5cf6"
    BG = "#09090f"
    CARD = "#171522"
    BORDER = "#302942"
    TEXT = "#f4f0ff"
    MUTED = "#a49ab8"

    def __init__(self, shell=None):
        super().__init__()

        self.shell = shell
        self.current_path = Path.home()
        self.clipboard_path = None
        self.clipboard_mode = None
        self.show_hidden = False

        self.setObjectName("FileManager")
        self.setStyleSheet(self.styles())

        self.build_ui()
        self.refresh()

    # -------------------------------------------------
    # UI
    # -------------------------------------------------

    def styles(self):
        return """
        QWidget#FileManager {
            background: #09090f;
            color: #f4f0ff;
            font-family: Sans Serif;
        }

        QLabel {
            color: #f4f0ff;
        }

        QFrame#Card {
            background: #171522;
            border: 1px solid #302942;
            border-radius: 16px;
        }

        QLineEdit {
            background: #171522;
            border: 1px solid #302942;
            border-radius: 12px;
            padding: 11px 13px;
            color: #ffffff;
            selection-background-color: #8b5cf6;
            font-size: 13px;
        }

        QLineEdit:focus {
            border: 1px solid #8b5cf6;
        }

        QPushButton {
            background: #211b30;
            color: #eee8ff;
            border: 1px solid #382d50;
            border-radius: 10px;
            padding: 8px 12px;
            min-height: 22px;
            font-size: 12px;
        }

        QPushButton:hover {
            background: #302342;
            border-color: #8b5cf6;
        }

        QPushButton:pressed {
            background: #49306d;
        }

        QPushButton#Primary {
            background: #7c3aed;
            color: white;
            border: none;
            font-weight: bold;
        }

        QPushButton#Primary:hover {
            background: #8b5cf6;
        }

        QPushButton#Nav {
            background: transparent;
            border: none;
            color: #c4b5fd;
            font-size: 16px;
            padding: 5px;
        }

        QPushButton#Quick {
            background: #211b30;
            border: 1px solid #382d50;
            border-radius: 12px;
            min-height: 54px;
            font-size: 12px;
        }

        QPushButton#Quick:hover {
            background: #302342;
            border-color: #8b5cf6;
        }

        QListWidget {
            background: transparent;
            border: none;
            outline: none;
            color: #f4f0ff;
            padding: 3px;
        }

        QListWidget::item {
            background: #171522;
            border: 1px solid #302942;
            border-radius: 12px;
            padding: 12px;
            margin: 3px 0px;
        }

        QListWidget::item:selected {
            background: #302342;
            border: 1px solid #8b5cf6;
            color: white;
        }

        QProgressBar {
            background: #302942;
            border: none;
            border-radius: 5px;
            height: 9px;
            text-align: center;
        }

        QProgressBar::chunk {
            background: #8b5cf6;
            border-radius: 5px;
        }

        QScrollBar:vertical {
            background: #09090f;
            width: 6px;
            margin: 0px;
        }

        QScrollBar::handle:vertical {
            background: #51416d;
            border-radius: 3px;
            min-height: 25px;
        }

        QMenu {
            background: #211b30;
            color: white;
            border: 1px solid #493866;
            padding: 5px;
        }

        QMenu::item {
            padding: 9px 22px;
            border-radius: 5px;
        }

        QMenu::item:selected {
            background: #49306d;
        }
        """

    def build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(13, 10, 13, 12)
        root.setSpacing(10)

        # GridOS header
        if self.shell and hasattr(self.shell, "_app_header"):
            root.addLayout(
                self.shell._app_header(APP_META["name"])
            )
        else:
            header = QHBoxLayout()

            title = QLabel("My Files")
            title.setStyleSheet(
                "font-size: 24px; font-weight: bold;"
            )

            subtitle = QLabel("YOUR PERSONAL STORAGE")
            subtitle.setStyleSheet(
                "color: #a49ab8; font-size: 9px;"
                "letter-spacing: 1px;"
            )

            title_col = QVBoxLayout()
            title_col.setSpacing(1)
            title_col.addWidget(title)
            title_col.addWidget(subtitle)

            header.addLayout(title_col)
            header.addStretch()

            self.refresh_button = QPushButton("↻")
            self.refresh_button.setObjectName("Nav")
            self.refresh_button.setFixedSize(40, 40)
            self.refresh_button.clicked.connect(self.refresh)
            header.addWidget(self.refresh_button)

            root.addLayout(header)

        # Storage card
        storage = QFrame()
        storage.setObjectName("Card")

        storage_layout = QVBoxLayout(storage)
        storage_layout.setContentsMargins(14, 12, 14, 12)
        storage_layout.setSpacing(8)

        storage_top = QHBoxLayout()

        storage_title = QLabel("💜  Internal Storage")
        storage_title.setStyleSheet(
            "font-size: 13px; font-weight: bold;"
        )

        self.storage_percent = QLabel("Calculating...")
        self.storage_percent.setStyleSheet(
            "color: #c4b5fd; font-size: 11px;"
        )

        storage_top.addWidget(storage_title)
        storage_top.addStretch()
        storage_top.addWidget(self.storage_percent)

        storage_layout.addLayout(storage_top)

        self.storage_bar = QProgressBar()
        self.storage_bar.setTextVisible(False)
        self.storage_bar.setFixedHeight(9)
        storage_layout.addWidget(self.storage_bar)

        self.storage_text = QLabel("Checking storage...")
        self.storage_text.setStyleSheet(
            "color: #a49ab8; font-size: 10px;"
        )
        storage_layout.addWidget(self.storage_text)

        root.addWidget(storage)

        # Quick access
        quick_title = QLabel("QUICK ACCESS")
        quick_title.setStyleSheet(
            "color: #a49ab8; font-size: 10px;"
            "font-weight: bold; letter-spacing: 1px;"
        )
        root.addWidget(quick_title)

        quick_grid = QHBoxLayout()
        quick_grid.setSpacing(7)

        shortcuts = [
            ("⬇\nDownloads", "Downloads"),
            ("📄\nDocuments", "Documents"),
            ("🖼\nPictures", "Pictures"),
            ("♫\nMusic", "Music"),
        ]

        for label, folder in shortcuts:
            button = QPushButton(label)
            button.setObjectName("Quick")
            button.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed
            )
            button.clicked.connect(
                lambda checked=False, f=folder:
                self.open_shortcut(f)
            )
            quick_grid.addWidget(button)

        root.addLayout(quick_grid)

        # Search
        self.search = QLineEdit()
        self.search.setPlaceholderText("⌕   Search this folder...")
        self.search.textChanged.connect(self.refresh_list)
        root.addWidget(self.search)

        # Navigation bar
        nav = QHBoxLayout()
        nav.setSpacing(5)

        self.back_btn = QPushButton("‹")
        self.back_btn.setObjectName("Nav")
        self.back_btn.setFixedSize(36, 36)
        self.back_btn.clicked.connect(self.go_back)

        self.up_btn = QPushButton("↑")
        self.up_btn.setObjectName("Nav")
        self.up_btn.setFixedSize(36, 36)
        self.up_btn.clicked.connect(self.go_up)

        self.home_btn = QPushButton("⌂")
        self.home_btn.setObjectName("Nav")
        self.home_btn.setFixedSize(36, 36)
        self.home_btn.clicked.connect(self.go_home)

        self.path_label = QLabel()
        self.path_label.setStyleSheet(
            "color: #c4b5fd; font-size: 11px;"
        )
        self.path_label.setWordWrap(False)
        self.path_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        nav.addWidget(self.back_btn)
        nav.addWidget(self.up_btn)
        nav.addWidget(self.home_btn)
        nav.addWidget(self.path_label, 1)

        root.addLayout(nav)

        # File list heading
        list_header = QHBoxLayout()

        self.list_title = QLabel("FILES")
        self.list_title.setStyleSheet(
            "font-size: 11px; font-weight: bold;"
            "color: #a49ab8; letter-spacing: 1px;"
        )

        self.file_count = QLabel("")
        self.file_count.setStyleSheet(
            "font-size: 10px; color: #a49ab8;"
        )

        list_header.addWidget(self.list_title)
        list_header.addStretch()
        list_header.addWidget(self.file_count)

        root.addLayout(list_header)

        # File list
        self.file_list = QListWidget()
        self.file_list.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.file_list.setSpacing(3)
        self.file_list.itemDoubleClicked.connect(
            self.open_selected
        )
        self.file_list.setContextMenuPolicy(
            Qt.ContextMenuPolicy.CustomContextMenu
        )
        self.file_list.customContextMenuRequested.connect(
            self.context_menu
        )

        root.addWidget(self.file_list, 1)

        # Action buttons
        action_row = QHBoxLayout()
        action_row.setSpacing(6)

        self.new_folder_btn = QPushButton("+ Folder")
        self.new_folder_btn.clicked.connect(self.create_folder)

        self.new_file_btn = QPushButton("+ File")
        self.new_file_btn.clicked.connect(self.create_file)

        self.paste_btn = QPushButton("Paste")
        self.paste_btn.clicked.connect(self.paste_item)

        self.more_btn = QPushButton("•••")
        self.more_btn.clicked.connect(self.more_menu)

        action_row.addWidget(self.new_folder_btn)
        action_row.addWidget(self.new_file_btn)
        action_row.addWidget(self.paste_btn)
        action_row.addWidget(self.more_btn)

        root.addLayout(action_row)

        self.status = QLabel("Ready")
        self.status.setStyleSheet(
            "color: #a49ab8; font-size: 10px;"
        )
        root.addWidget(self.status)

    # -------------------------------------------------
    # Storage information
    # -------------------------------------------------

    def update_storage(self):
        try:
            usage = shutil.disk_usage(self.current_path)
            used = usage.total - usage.free

            percent = int(
                (used / usage.total) * 100
            ) if usage.total else 0

            self.storage_bar.setValue(percent)
            self.storage_percent.setText(f"{percent}% used")

            self.storage_text.setText(
                f"{self.format_size(used)} used  •  "
                f"{self.format_size(usage.free)} free  •  "
                f"{self.format_size(usage.total)} total"
            )

        except (OSError, PermissionError):
            self.storage_percent.setText("--")
            self.storage_text.setText(
                "Storage information unavailable"
            )

    @staticmethod
    def format_size(size):
        value = float(size)

        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if value < 1024 or unit == "TB":
                return f"{value:.1f} {unit}"
            value /= 1024

        return f"{value:.1f} TB"

    # -------------------------------------------------
    # Navigation
    # -------------------------------------------------

    def set_path(self, path):
        path = Path(path).expanduser()

        try:
            path = path.resolve()
            if not path.is_dir():
                return

            self.current_path = path
            self.search.clear()
            self.refresh()

        except (OSError, PermissionError) as error:
            self.show_error("Cannot open folder", error)

    def go_home(self):
        self.set_path(Path.home())

    def go_back(self):
        self.go_up()

    def go_up(self):
        parent = self.current_path.parent

        if parent != self.current_path:
            self.set_path(parent)

    def open_shortcut(self, folder):
        path = Path.home() / folder

        if not path.is_dir():
            QMessageBox.information(
                self,
                "Folder unavailable",
                f"The {folder} folder does not exist."
            )
            return

        self.set_path(path)

    # -------------------------------------------------
    # File listing
    # -------------------------------------------------

    def refresh(self):
        self.path_label.setText(
            str(self.current_path)
        )

        self.update_storage()
        self.refresh_list()

        self.status.setText("Ready")

    def refresh_list(self):
        self.file_list.clear()

        query = self.search.text().strip().lower()

        try:
            entries = list(self.current_path.iterdir())

            if not self.show_hidden:
                entries = [
                    p for p in entries
                    if not p.name.startswith(".")
                ]

            entries.sort(
                key=lambda p: (
                    not self.safe_is_dir(p),
                    p.name.lower()
                )
            )

            if query:
                entries = [
                    p for p in entries
                    if query in p.name.lower()
                ]

            for path in entries:
                self.add_file_item(path)

            self.file_count.setText(
                f"{len(entries)} items"
            )

            if not entries:
                self.status.setText(
                    "No files found in this folder"
                )

        except (OSError, PermissionError) as error:
            self.show_error("Cannot read folder", error)

    @staticmethod
    def safe_is_dir(path):
        try:
            return path.is_dir()
        except OSError:
            return False

    def add_file_item(self, path):
        is_dir = self.safe_is_dir(path)

        try:
            if is_dir:
                detail = "Folder"
                icon = "📁"
            else:
                detail = self.format_size(
                    path.stat().st_size
                )
                icon = self.get_file_icon(path)

        except OSError:
            detail = "Unavailable"
            icon = "📄"

        item = QListWidgetItem(
            f"{icon}   {path.name}\n"
            f"       {detail}"
        )

        item.setData(
            Qt.ItemDataRole.UserRole,
            str(path)
        )

        item.setSizeHint(QSize(100, 57))
        self.file_list.addItem(item)

    @staticmethod
    def get_file_icon(path):
        ext = path.suffix.lower()

        icons = {
            ".png": "🖼",
            ".jpg": "🖼",
            ".jpeg": "🖼",
            ".gif": "🖼",
            ".webp": "🖼",
            ".mp3": "♫",
            ".wav": "♫",
            ".ogg": "♫",
            ".mp4": "🎬",
            ".mkv": "🎬",
            ".pdf": "📕",
            ".txt": "📝",
            ".md": "📝",
            ".py": "🐍",
            ".html": "🌐",
            ".css": "🎨",
            ".json": "📋",
            ".zip": "📦",
            ".tar": "📦",
            ".gz": "📦",
        }

        return icons.get(ext, "📄")

    # -------------------------------------------------
    # Selection helpers
    # -------------------------------------------------

    def selected_path(self):
        item = self.file_list.currentItem()

        if not item:
            return None

        return Path(
            item.data(Qt.ItemDataRole.UserRole)
        )

    def open_selected(self, item=None):
        path = self.selected_path()

        if path is None:
            return

        if self.safe_is_dir(path):
            self.set_path(path)
            return

        try:
            success = QDesktopServices.openUrl(
                QUrl.fromLocalFile(str(path))
            )

            if not success:
                self.status.setText(
                    "Could not open this file"
                )

        except Exception as error:
            self.show_error("Cannot open file", error)

    # -------------------------------------------------
    # Create
    # -------------------------------------------------

    def create_folder(self):
        name, ok = QInputDialog.getText(
            self,
            "New Folder",
            "Enter folder name:"
        )

        if not ok or not name.strip():
            return

        path = self.current_path / name.strip()

        try:
            path.mkdir()
            self.refresh()
            self.status.setText("Folder created")

        except (OSError, PermissionError) as error:
            self.show_error("Cannot create folder", error)

    def create_file(self):
        name, ok = QInputDialog.getText(
            self,
            "New File",
            "Enter file name:"
        )

        if not ok or not name.strip():
            return

        path = self.current_path / name.strip()

        try:
            if path.exists():
                QMessageBox.warning(
                    self,
                    "Already exists",
                    "A file or folder with that name already exists."
                )
                return

            path.touch()
            self.refresh()
            self.status.setText("File created")

        except (OSError, PermissionError) as error:
            self.show_error("Cannot create file", error)

    # -------------------------------------------------
    # Copy / Cut / Paste
    # -------------------------------------------------

    def copy_item(self):
        path = self.selected_path()

        if path is None:
            return

        self.clipboard_path = path
        self.clipboard_mode = "copy"
        self.status.setText("Copied: " + path.name)

    def cut_item(self):
        path = self.selected_path()

        if path is None:
            return

        self.clipboard_path = path
        self.clipboard_mode = "cut"
        self.status.setText("Ready to move: " + path.name)

    def paste_item(self):
        source = self.clipboard_path

        if source is None or not source.exists():
            self.status.setText("Nothing to paste")
            return

        destination = self.current_path / source.name

        if source == destination:
            self.status.setText("Already in this folder")
            return

        try:
            if destination.exists():
                QMessageBox.warning(
                    self,
                    "Already exists",
                    "An item with this name already exists here."
                )
                return

            if self.safe_is_dir(source):
                try:
                    destination_resolved = destination.resolve()
                    source_resolved = source.resolve()

                    if destination_resolved.is_relative_to(
                        source_resolved
                    ):
                        QMessageBox.warning(
                            self,
                            "Invalid operation",
                            "A folder cannot be copied into itself."
                        )
                        return
                except (OSError, ValueError):
                    pass

            if self.clipboard_mode == "cut":
                shutil.move(str(source), str(destination))
                self.status.setText("Item moved")
                self.clipboard_path = None
                self.clipboard_mode = None

            else:
                if self.safe_is_dir(source):
                    shutil.copytree(source, destination)
                else:
                    shutil.copy2(source, destination)

                self.status.setText("Item copied")

            self.refresh()

        except (OSError, PermissionError) as error:
            self.show_error("Paste failed", error)

    # -------------------------------------------------
    # Rename / Delete
    # -------------------------------------------------

    def rename_item(self):
        path = self.selected_path()

        if path is None:
            return

        name, ok = QInputDialog.getText(
            self,
            "Rename",
            "New name:",
            QLineEdit.EchoMode.Normal,
            path.name
        )

        if not ok or not name.strip():
            return

        destination = path.with_name(name.strip())

        try:
            if destination.exists():
                QMessageBox.warning(
                    self,
                    "Already exists",
                    "Another item has that name."
                )
                return

            path.rename(destination)
            self.refresh()
            self.status.setText("Renamed successfully")

        except (OSError, PermissionError) as error:
            self.show_error("Rename failed", error)

    def delete_item(self):
        path = self.selected_path()

        if path is None:
            return

        answer = QMessageBox.question(
            self,
            "Delete item",
            f"Delete '{path.name}' permanently?\n\n"
            "This action cannot be undone.",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            if self.safe_is_dir(path):
                shutil.rmtree(path)
            else:
                path.unlink()

            if self.clipboard_path == path:
                self.clipboard_path = None
                self.clipboard_mode = None

            self.refresh()
            self.status.setText("Item deleted")

        except (OSError, PermissionError) as error:
            self.show_error("Delete failed", error)

    # -------------------------------------------------
    # Context menu
    # -------------------------------------------------

    def context_menu(self, position):
        item = self.file_list.itemAt(position)

        if item is None:
            return

        self.file_list.setCurrentItem(item)

        menu = QMenu(self)

        open_action = menu.addAction("Open")
        copy_action = menu.addAction("Copy")
        cut_action = menu.addAction("Cut")
        rename_action = menu.addAction("Rename")
        delete_action = menu.addAction("Delete")

        chosen = menu.exec(
            self.file_list.mapToGlobal(position)
        )

        if chosen == open_action:
            self.open_selected()
        elif chosen == copy_action:
            self.copy_item()
        elif chosen == cut_action:
            self.cut_item()
        elif chosen == rename_action:
            self.rename_item()
        elif chosen == delete_action:
            self.delete_item()

    # -------------------------------------------------
    # More menu
    # -------------------------------------------------

    def more_menu(self):
        menu = QMenu(self)

        copy_action = menu.addAction("Copy selected")
        cut_action = menu.addAction("Cut selected")
        rename_action = menu.addAction("Rename selected")
        delete_action = menu.addAction("Delete selected")

        menu.addSeparator()

        hidden_action = menu.addAction(
            "Hide hidden files"
            if self.show_hidden
            else "Show hidden files"
        )

        refresh_action = menu.addAction("Refresh")

        chosen = menu.exec(
            self.more_btn.mapToGlobal(
                self.more_btn.rect().bottomLeft()
            )
        )

        if chosen == copy_action:
            self.copy_item()
        elif chosen == cut_action:
            self.cut_item()
        elif chosen == rename_action:
            self.rename_item()
        elif chosen == delete_action:
            self.delete_item()
        elif chosen == hidden_action:
            self.show_hidden = not self.show_hidden
            self.refresh()
        elif chosen == refresh_action:
            self.refresh()

    # -------------------------------------------------
    # Error handling
    # -------------------------------------------------

    def show_error(self, title, error):
        QMessageBox.warning(
            self,
            title,
            str(error)
        )
        self.status.setText(title)


# -----------------------------------------------------
# GridOS entry point
# -----------------------------------------------------

def build(shell):
    return FileManager(shell)


# -----------------------------------------------------
# Standalone testing
# -----------------------------------------------------

if __name__ == "__main__":
    app = QApplication(sys.argv)

    win = build(None)
    win.resize(480, 800)
    win.setWindowTitle("GridOS File Manager")
    win.show()

    sys.exit(app.exec())
