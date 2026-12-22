
import sys
import json
from pathlib import Path
from datetime import datetime

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QLineEdit,
    QTextEdit,
    QListWidget,
    QListWidgetItem,
    QVBoxLayout,
    QHBoxLayout,
    QMessageBox,
    QStackedWidget,
    QSizePolicy,
)


APP_META = {
    "id": "notes",
    "name": "Notes",
    "sub": "Personal Notes",
    "icon": "notes",
}


# Store notes in the user's home directory.
DATA_FILE = Path.home() / ".gridos_notes.json"


class NotesApp(QWidget):

    def __init__(self, shell=None):
        super().__init__()

        self.shell = shell
        self.notes = []
        self.current_id = None
        self.loading = False

        self.load_notes()

        self.setup_ui()

        # Automatic saving timer
        self.save_timer = QTimer(self)
        self.save_timer.setSingleShot(True)
        self.save_timer.timeout.connect(self.save_current_note)

        self.refresh_notes()

    # --------------------------------
    # DATA MANAGEMENT
    # --------------------------------

    def load_notes(self):

        try:
            if DATA_FILE.exists():
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)

                if isinstance(data, list):
                    self.notes = [
                        note for note in data
                        if isinstance(note, dict)
                        and isinstance(note.get("id"), int)
                    ]

        except (OSError, json.JSONDecodeError):
            self.notes = []

    def save_notes(self):

        try:
            DATA_FILE.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            temp_file = DATA_FILE.with_suffix(".tmp")

            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(
                    self.notes,
                    f,
                    indent=4,
                    ensure_ascii=False
                )

            temp_file.replace(DATA_FILE)

        except OSError:
            self.status_label.setText("Could not save notes!")

    def save_current_note(self):

        if self.current_id is None:
            return

        title = self.title_input.text().strip()
        content = self.editor.toPlainText()

        note = self.find_note(self.current_id)

        if note is None:
            return

        note["title"] = title or "Untitled Note"
        note["content"] = content
        note["updated"] = datetime.now().strftime(
            "%d %b %Y, %I:%M %p"
        )

        self.save_notes()
        self.refresh_notes(keep_selection=True)

        self.status_label.setText("All changes saved")

    def find_note(self, note_id):

        for note in self.notes:
            if note.get("id") == note_id:
                return note

        return None

    # --------------------------------
    # USER INTERFACE
    # --------------------------------

    def setup_ui(self):

        self.setObjectName("notesRoot")

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(16, 14, 16, 16)
        self.main_layout.setSpacing(12)

        # Header
        header = QHBoxLayout()

        app_title = QLabel("NOTES")
        app_title.setStyleSheet("""
            color: #f4f4f5;
            font-size: 23px;
            font-weight: bold;
            letter-spacing: 2px;
        """)

        header.addWidget(app_title)
        header.addStretch()

        self.count_label = QLabel("0 NOTES")
        self.count_label.setStyleSheet("""
            color: #a78bfa;
            font-size: 11px;
            font-weight: bold;
        """)

        header.addWidget(self.count_label)
        self.main_layout.addLayout(header)

        # Search box
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search your notes..."
        )
        self.search_input.setMinimumHeight(44)
        self.search_input.textChanged.connect(
            self.refresh_notes
        )

        self.main_layout.addWidget(self.search_input)

        # Screens
        self.screens = QStackedWidget()

        self.main_layout.addWidget(self.screens, 1)

        self.create_list_screen()
        self.create_editor_screen()

        self.screens.addWidget(self.list_screen)
        self.screens.addWidget(self.editor_screen)

        # Footer
        self.status_label = QLabel("Your notes are private")
        self.status_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.status_label.setStyleSheet("""
            color: #71717a;
            font-size: 11px;
            padding: 5px;
        """)

        self.main_layout.addWidget(self.status_label)

        self.apply_styles()

    def create_list_screen(self):

        self.list_screen = QWidget()

        layout = QVBoxLayout(self.list_screen)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        heading = QLabel("Your workspace")
        heading.setStyleSheet("""
            color: #f4f4f5;
            font-size: 19px;
            font-weight: bold;
        """)

        layout.addWidget(heading)

        subtitle = QLabel(
            "Capture your thoughts and ideas."
        )
        subtitle.setStyleSheet("""
            color: #a1a1aa;
            font-size: 12px;
        """)

        layout.addWidget(subtitle)

        self.notes_list = QListWidget()
        self.notes_list.setSpacing(7)
        self.notes_list.itemClicked.connect(
            self.open_selected_note
        )

        layout.addWidget(self.notes_list, 1)

        # New note button
        new_button = QPushButton("+   NEW NOTE")
        new_button.setMinimumHeight(50)
        new_button.clicked.connect(self.new_note)

        layout.addWidget(new_button)

    def create_editor_screen(self):

        self.editor_screen = QWidget()

        layout = QVBoxLayout(self.editor_screen)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # Navigation row
        nav = QHBoxLayout()

        back_button = QPushButton("<  BACK")
        back_button.setMinimumHeight(42)
        back_button.clicked.connect(self.go_back)

        self.delete_button = QPushButton("DELETE")
        self.delete_button.setMinimumHeight(42)
        self.delete_button.clicked.connect(self.delete_note)

        nav.addWidget(back_button)
        nav.addStretch()
        nav.addWidget(self.delete_button)

        layout.addLayout(nav)

        # Title
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText(
            "Give your note a title..."
        )
        self.title_input.setMinimumHeight(52)
        self.title_input.setStyleSheet("""
            font-size: 21px;
            font-weight: bold;
            padding: 8px;
        """)

        self.title_input.textChanged.connect(
            self.schedule_save
        )

        layout.addWidget(self.title_input)

        # Date
        self.date_label = QLabel("")
        self.date_label.setStyleSheet("""
            color: #71717a;
            font-size: 11px;
        """)

        layout.addWidget(self.date_label)

        # Editor
        self.editor = QTextEdit()
        self.editor.setPlaceholderText(
            "Start writing your thoughts here..."
        )

        self.editor.setAcceptRichText(False)

        self.editor.setStyleSheet("""
            font-size: 16px;
            line-height: 1.5;
            padding: 10px;
        """)

        self.editor.textChanged.connect(
            self.schedule_save
        )

        layout.addWidget(self.editor, 1)

        # Save button
        save_button = QPushButton("SAVE NOTE")
        save_button.setMinimumHeight(48)
        save_button.clicked.connect(
            self.save_and_go_back
        )

        layout.addWidget(save_button)

    # --------------------------------
    # NOTE OPERATIONS
    # --------------------------------

    def new_note(self):

        self.save_timer.stop()

        note_id = max(
            [n["id"] for n in self.notes],
            default=0
        ) + 1

        now = datetime.now().strftime(
            "%d %b %Y, %I:%M %p"
        )

        note = {
            "id": note_id,
            "title": "Untitled Note",
            "content": "",
            "created": now,
            "updated": now,
        }

        self.notes.insert(0, note)

        self.current_id = note_id

        self.save_notes()

        self.open_note(note_id)

    def open_selected_note(self, item):

        note_id = item.data(Qt.ItemDataRole.UserRole)

        self.open_note(note_id)

    def open_note(self, note_id):

        self.save_timer.stop()

        note = self.find_note(note_id)

        if note is None:
            return

        self.current_id = note_id

        self.loading = True

        self.title_input.setText(
            note.get("title", "")
        )

        self.editor.setPlainText(
            note.get("content", "")
        )

        self.date_label.setText(
            "LAST EDITED  •  "
            + note.get("updated", "")
        )

        self.loading = False

        self.status_label.setText("Editing note")

        self.screens.setCurrentWidget(
            self.editor_screen
        )

    def schedule_save(self):

        if self.loading:
            return

        self.status_label.setText("Unsaved changes...")

        self.save_timer.start(700)

    def save_and_go_back(self):

        self.save_timer.stop()
        self.save_current_note()
        self.go_back()

    def go_back(self):

        self.save_timer.stop()
        self.save_current_note()

        self.screens.setCurrentWidget(
            self.list_screen
        )

        self.refresh_notes()

    def delete_note(self):

        if self.current_id is None:
            return

        answer = QMessageBox.question(
            self,
            "Delete Note",
            "Are you sure you want to delete this note?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        self.save_timer.stop()

        self.notes = [
            note for note in self.notes
            if note["id"] != self.current_id
        ]

        self.current_id = None

        self.save_notes()
        self.refresh_notes()

        self.screens.setCurrentWidget(
            self.list_screen
        )

        self.status_label.setText("Note deleted")

    # --------------------------------
    # NOTES LIST
    # --------------------------------

    def refresh_notes(self, keep_selection=False):

        if not hasattr(self, "notes_list"):
            return

        search = self.search_input.text().lower().strip()

        self.notes_list.clear()

        filtered = [
            note for note in self.notes
            if search in note.get("title", "").lower()
            or search in note.get("content", "").lower()
        ]

        self.count_label.setText(
            f"{len(self.notes)} NOTES"
        )

        for note in filtered:

            title = note.get("title") or "Untitled Note"

            content = note.get("content", "")
            preview = content.replace("\n", " ").strip()

            if not preview:
                preview = "No additional text"

            if len(preview) > 65:
                preview = preview[:65] + "..."

            text = (
                f"{title}\n"
                f"{preview}\n"
                f"{note.get('updated', '')}"
            )

            item = QListWidgetItem(text)

            item.setData(
                Qt.ItemDataRole.UserRole,
                note["id"]
            )

            item.setSizeHint(
                item.sizeHint().__class__(
                    100,
                    88
                )
            )

            self.notes_list.addItem(item)

        if not filtered:

            item = QListWidgetItem(
                "No notes found.\nCreate a new note to get started."
            )

            item.setFlags(
                Qt.ItemFlag.NoItemFlags
            )

            self.notes_list.addItem(item)

        if keep_selection and self.current_id is not None:

            for index in range(self.notes_list.count()):

                item = self.notes_list.item(index)

                if item.data(Qt.ItemDataRole.UserRole) == self.current_id:
                    self.notes_list.setCurrentItem(item)
                    break

    # --------------------------------
    # STYLING
    # --------------------------------

    def apply_styles(self):

        self.setStyleSheet("""
            QWidget#notesRoot {
                background-color: #09090b;
                color: #f4f4f5;
                font-family: Sans Serif;
            }

            QLineEdit {
                background-color: #18181b;
                color: #ffffff;
                border: 1px solid #3f3f46;
                border-radius: 10px;
                padding: 10px;
                font-size: 14px;
            }

            QLineEdit:focus {
                border: 1px solid #8b5cf6;
            }

            QTextEdit {
                background-color: #18181b;
                color: #f4f4f5;
                border: 1px solid #3f3f46;
                border-radius: 12px;
                font-size: 15px;
                selection-background-color: #6d28d9;
            }

            QListWidget {
                background-color: transparent;
                border: none;
                outline: none;
            }

            QListWidget::item {
                background-color: #18181b;
                color: #f4f4f5;
                border: 1px solid #27272a;
                border-radius: 10px;
                padding: 10px;
                margin-bottom: 5px;
                font-size: 13px;
            }

            QListWidget::item:selected {
                background-color: #27203b;
                border: 1px solid #8b5cf6;
            }

            QPushButton {
                background-color: #27272a;
                color: #f4f4f5;
                border: 1px solid #3f3f46;
                border-radius: 10px;
                padding: 9px;
                font-size: 12px;
                font-weight: bold;
            }

            QPushButton:pressed {
                background-color: #3f3f46;
            }
        """)

        # Highlight primary buttons
        self.list_screen.layout().itemAt(3).widget().setStyleSheet("""
            QPushButton {
                background-color: #7c3aed;
                color: white;
                border: none;
                border-radius: 12px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:pressed {
                background-color: #6d28d9;
            }
        """)

    def closeEvent(self, event):

        self.save_timer.stop()
        self.save_current_note()
        self.save_notes()

        event.accept()


def build(shell):

    return NotesApp(shell)


# --------------------------------
# STANDALONE TESTING
# --------------------------------

if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = build(None)

    window.resize(480, 800)
    window.show()

    sys.exit(app.exec())
