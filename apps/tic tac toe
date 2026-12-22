
import sys
import random
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, QRectF, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen, QFont, QLinearGradient
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QGraphicsDropShadowEffect,
    QButtonGroup
)

APP_META = {
    "id": "tictactoe",
    "name": "Tic Tac Toe",
    "sub": "Arcade Games",
    "icon": "system"
}

BG = "#0b0913"
PANEL = "#151120"
PANEL2 = "#1d172c"
PURPLE = "#a78bfa"
PINK = "#f472b6"
TEXT = "#f5f3ff"
MUTED = "#9189a5"
GREEN = "#86efac"


class GameCell(QPushButton):
    def __init__(self, index, parent=None):
        super().__init__(parent)
        self.index = index
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setMinimumSize(75, 75)
        self.setText("")
        self.setStyleSheet("""
            QPushButton {
                background: #1a1527;
                border: 1px solid #302640;
                border-radius: 17px;
                color: #f5f3ff;
                font-size: 39px;
                font-weight: 800;
            }
            QPushButton:pressed {
                background: #29203b;
            }
            QPushButton:disabled {
                color: #f5f3ff;
            }
        """)


class TicTacToe(QWidget):
    def __init__(self, shell=None):
        super().__init__()
        self.shell = shell

        self.board = [""] * 9
        self.current = "X"
        self.game_over = False
        self.mode = "AI"
        self.difficulty = "Medium"

        self.scores = {"X": 0, "O": 0, "Draw": 0}
        self.cells = []

        self.build_ui()
        self.update_ui()

    def build_ui(self):
        self.setStyleSheet(f"""
            QWidget {{
                background: {BG};
                color: {TEXT};
                font-family: 'Segoe UI', sans-serif;
            }}
            QLabel {{
                background: transparent;
            }}
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 18)
        root.setSpacing(13)

        # Header
        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title = QLabel("TIC TAC TOE")
        title.setStyleSheet(
            "font-size: 23px; font-weight: 900; letter-spacing: 2px;"
        )
        subtitle = QLabel("THE CLASSIC • REIMAGINED")
        subtitle.setStyleSheet(
            f"font-size: 9px; color: {MUTED}; letter-spacing: 2px;"
        )
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addLayout(title_box)
        header.addStretch()

        badge = QLabel("✦  ARCADE")
        badge.setStyleSheet("""
            background: #271b3d;
            color: #c4b5fd;
            border: 1px solid #49336a;
            border-radius: 11px;
            padding: 8px 11px;
            font-size: 10px;
            font-weight: bold;
        """)
        header.addWidget(badge)
        root.addLayout(header)

        # Scoreboard
        score_row = QHBoxLayout()
        score_row.setSpacing(9)

        self.x_card = self.score_card("PLAYER X", "0", PURPLE)
        self.draw_card = self.score_card("DRAWS", "0", MUTED)
        self.o_card = self.score_card(
            "PLAYER O", "0", PINK
        )

        score_row.addWidget(self.x_card)
        score_row.addWidget(self.draw_card)
        score_row.addWidget(self.o_card)
        root.addLayout(score_row)

        # Mode selector
        mode_panel = QFrame()
        mode_panel.setStyleSheet("""
            QFrame {
                background: #151120;
                border: 1px solid #302640;
                border-radius: 14px;
            }
        """)
        mode_layout = QVBoxLayout(mode_panel)
        mode_layout.setContentsMargins(12, 10, 12, 10)
        mode_layout.setSpacing(8)

        mode_heading = QLabel("GAME MODE")
        mode_heading.setStyleSheet(
            f"font-size: 9px; color: {MUTED}; "
            "font-weight: bold; letter-spacing: 2px;"
        )
        mode_layout.addWidget(mode_heading)

        modes = QHBoxLayout()
        self.mode_buttons = QButtonGroup(self)
        self.mode_buttons.setExclusive(True)

        for name, value in [
            ("🤖  VS COMPUTER", "AI"),
            ("👥  TWO PLAYERS", "PVP")
        ]:
            btn = QPushButton(name)
            btn.setCheckable(True)
            btn.setChecked(value == self.mode)
            btn.clicked.connect(
                lambda checked, v=value: self.set_mode(v)
            )
            btn.setStyleSheet("""
                QPushButton {
                    background: #211a30;
                    color: #a69bb8;
                    border: 1px solid #382c4c;
                    border-radius: 9px;
                    padding: 10px 5px;
                    font-size: 10px;
                    font-weight: bold;
                }
                QPushButton:checked {
                    background: #382453;
                    color: #e9d5ff;
                    border: 1px solid #a78bfa;
                }
            """)
            self.mode_buttons.addButton(btn)
            modes.addWidget(btn)

        mode_layout.addLayout(modes)

        self.difficulty_row = QHBoxLayout()
        self.difficulty_label = QLabel("DIFFICULTY")
        self.difficulty_label.setStyleSheet(
            f"font-size: 9px; color: {MUTED};"
        )
        self.difficulty_row.addWidget(self.difficulty_label)

        self.diff_buttons = QButtonGroup(self)
        for name in ["Easy", "Medium", "Hard"]:
            btn = QPushButton(name)
            btn.setCheckable(True)
            btn.setChecked(name == self.difficulty)
            btn.clicked.connect(
                lambda checked, v=name: self.set_difficulty(v)
            )
            btn.setStyleSheet("""
                QPushButton {
                    background: #211a30;
                    color: #a69bb8;
                    border: 1px solid #382c4c;
                    border-radius: 8px;
                    padding: 6px 11px;
                    font-size: 10px;
                }
                QPushButton:checked {
                    background: #382453;
                    color: #e9d5ff;
                    border-color: #a78bfa;
                }
            """)
            self.diff_buttons.addButton(btn)
            self.difficulty_row.addWidget(btn)

        mode_layout.addLayout(self.difficulty_row)
        root.addWidget(mode_panel)

        # Turn status
        status_panel = QFrame()
        status_panel.setStyleSheet("""
            QFrame {
                background: #1b1429;
                border: 1px solid #3b2a55;
                border-radius: 13px;
            }
        """)
        status_layout = QHBoxLayout(status_panel)
        status_layout.setContentsMargins(14, 10, 14, 10)

        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet(
            f"color: {PURPLE}; font-size: 13px;"
        )
        self.status_text = QLabel("PLAYER X'S TURN")
        self.status_text.setStyleSheet(
            "font-size: 11px; font-weight: 800; letter-spacing: 1px;"
        )
        status_layout.addWidget(self.status_dot)
        status_layout.addWidget(self.status_text)
        status_layout.addStretch()

        self.turn_symbol = QLabel("X")
        self.turn_symbol.setStyleSheet(
            f"color: {PURPLE}; font-size: 21px; font-weight: 900;"
        )
        status_layout.addWidget(self.turn_symbol)
        root.addWidget(status_panel)

        # Board
        board_frame = QFrame()
        board_frame.setStyleSheet("""
            QFrame {
                background: #120e1d;
                border: 1px solid #302640;
                border-radius: 20px;
            }
        """)
        board_layout = QVBoxLayout(board_frame)
        board_layout.setContentsMargins(12, 12, 12, 12)
        board_layout.setSpacing(9)

        grid = QVBoxLayout()
        grid.setSpacing(9)

        for row in range(3):
            line = QHBoxLayout()
            line.setSpacing(9)
            for col in range(3):
                index = row * 3 + col
                cell = GameCell(index)
                cell.clicked.connect(
                    lambda checked=False, i=index: self.play(i)
                )
                self.cells.append(cell)
                line.addWidget(cell)
            grid.addLayout(line)

        board_layout.addLayout(grid)
        root.addWidget(board_frame, 1)

        # Game actions
        actions = QHBoxLayout()
        actions.setSpacing(9)

        self.new_button = QPushButton("↻   NEW GAME")
        self.new_button.clicked.connect(self.new_game)
        self.new_button.setMinimumHeight(47)
        self.new_button.setStyleSheet("""
            QPushButton {
                background: #8b5cf6;
                color: white;
                border: none;
                border-radius: 12px;
                font-size: 11px;
                font-weight: 900;
                letter-spacing: 1px;
            }
            QPushButton:pressed { background: #7045cf; }
        """)

        reset = QPushButton("RESET SCORES")
        reset.clicked.connect(self.reset_scores)
        reset.setMinimumHeight(47)
        reset.setStyleSheet("""
            QPushButton {
                background: #211a30;
                color: #c4b5fd;
                border: 1px solid #443356;
                border-radius: 12px;
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:pressed { background: #302344; }
        """)

        actions.addWidget(self.new_button, 3)
        actions.addWidget(reset, 2)
        root.addLayout(actions)

        footer = QLabel("MADE FOR GRIDOS  •  HAVE FUN ✦")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet(
            f"color: #655b77; font-size: 9px; letter-spacing: 2px;"
        )
        root.addWidget(footer)

    def score_card(self, name, value, color):
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: #151120;
                border: 1px solid #302640;
                border-radius: 13px;
            }
        """)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(8, 10, 8, 10)
        layout.setSpacing(3)

        label = QLabel(name)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet(
            f"color: {MUTED}; font-size: 8px; font-weight: bold;"
            "letter-spacing: 1px;"
        )

        number = QLabel(value)
        number.setAlignment(Qt.AlignmentFlag.AlignCenter)
        number.setStyleSheet(
            f"color: {color}; font-size: 25px; font-weight: 900;"
        )

        layout.addWidget(label)
        layout.addWidget(number)
        card.number = number
        return card

    def set_mode(self, mode):
        self.mode = mode
        self.new_game()
        self.difficulty_row.setEnabled(mode == "AI")

    def set_difficulty(self, difficulty):
        self.difficulty = difficulty
        self.new_game()

    def new_game(self):
        self.board = [""] * 9
        self.current = "X"
        self.game_over = False
        self.update_ui()

    def reset_scores(self):
        self.scores = {"X": 0, "O": 0, "Draw": 0}
        self.update_ui()
        self.new_game()

    def winner(self, board=None):
        board = board or self.board
        lines = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8),
            (0, 3, 6), (1, 4, 7), (2, 5, 8),
            (0, 4, 8), (2, 4, 6)
        ]

        for line in lines:
            a, b, c = line
            if board[a] and board[a] == board[b] == board[c]:
                return board[a], line

        return None, None

    def play(self, index):
        if self.game_over or self.board[index]:
            return

        self.board[index] = self.current
        self.update_ui()

        winner, line = self.winner()
        if winner:
            self.finish(winner, line)
            return

        if "" not in self.board:
            self.finish("Draw")
            return

        self.current = "O" if self.current == "X" else "X"
        self.update_ui()

        if self.mode == "AI" and self.current == "O":
            QTimer.singleShot(350, self.computer_move)

    def computer_move(self):
        if self.game_over or self.current != "O":
            return

        if self.difficulty == "Easy":
            move = random.choice([
                i for i, v in enumerate(self.board) if not v
            ])
        elif self.difficulty == "Medium":
            move = self.medium_move()
        else:
            move = self.best_move()

        if move is not None:
            self.play(move)

    def medium_move(self):
        # Win if possible, otherwise block, otherwise choose randomly.
        for symbol in ["O", "X"]:
            for i in range(9):
                if self.board[i] == "":
                    test = self.board.copy()
                    test[i] = symbol
                    if self.winner(test)[0] == symbol:
                        return i

        corners = [i for i in [0, 2, 6, 8] if not self.board[i]]
        if corners and random.random() < 0.65:
            return random.choice(corners)

        empty = [i for i, v in enumerate(self.board) if not v]
        return random.choice(empty) if empty else None

    def best_move(self):
        best_score = -1000
        best = None

        for i in range(9):
            if self.board[i] == "":
                self.board[i] = "O"
                score = self.minimax(False, 0)
                self.board[i] = ""

                if score > best_score:
                    best_score = score
                    best = i

        return best

    def minimax(self, is_max, depth):
        result, _ = self.winner()

        if result == "O":
            return 10 - depth
        if result == "X":
            return depth - 10
        if "" not in self.board:
            return 0

        if is_max:
            best = -1000
            for i in range(9):
                if self.board[i] == "":
                    self.board[i] = "O"
                    best = max(best, self.minimax(False, depth + 1))
                    self.board[i] = ""
            return best

        best = 1000
        for i in range(9):
            if self.board[i] == "":
                self.board[i] = "X"
                best = min(best, self.minimax(True, depth + 1))
                self.board[i] = ""
        return best

    def finish(self, result, line=None):
        self.game_over = True

        if result == "Draw":
            self.scores["Draw"] += 1
            self.status_text.setText("IT'S A DRAW!")
            self.status_dot.setStyleSheet(
                f"color: {MUTED}; font-size: 13px;"
            )
            self.turn_symbol.setText("＝")
            self.turn_symbol.setStyleSheet(
                f"color: {MUTED}; font-size: 20px;"
            )
        else:
            self.scores[result] += 1
            if self.mode == "AI":
                message = "YOU WIN!" if result == "X" else "COMPUTER WINS!"
            else:
                message = f"PLAYER {result} WINS!"

            self.status_text.setText(message)
            color = PURPLE if result == "X" else PINK
            self.status_dot.setStyleSheet(
                f"color: {color}; font-size: 13px;"
            )
            self.turn_symbol.setText("★")
            self.turn_symbol.setStyleSheet(
                f"color: {color}; font-size: 20px;"
            )

        if line:
            for i in line:
                self.cells[i].setStyleSheet("""
                    QPushButton {
                        background: #382653;
                        border: 2px solid #c4a4ff;
                        border-radius: 17px;
                        color: white;
                        font-size: 39px;
                        font-weight: 900;
                    }
                """)

        self.update_scores()

    def update_scores(self):
        self.x_card.number.setText(str(self.scores["X"]))
        self.o_card.number.setText(str(self.scores["O"]))
        self.draw_card.number.setText(str(self.scores["Draw"]))

    def update_ui(self):
        for i, cell in enumerate(self.cells):
            value = self.board[i]
            cell.setText(value)

            if value == "X":
                color = PURPLE
                bg = "#211a34"
            elif value == "O":
                color = PINK
                bg = "#301a31"
            else:
                color = TEXT
                bg = "#1a1527"

            cell.setStyleSheet(f"""
                QPushButton {{
                    background: {bg};
                    border: 1px solid #382c4c;
                    border-radius: 17px;
                    color: {color};
                    font-size: 39px;
                    font-weight: 900;
                }}
                QPushButton:pressed {{
                    background: #352546;
                }}
            """)

            cell.setEnabled(not self.game_over and not value)

        if not self.game_over:
            color = PURPLE if self.current == "X" else PINK
            self.status_text.setText(
                "PLAYER X'S TURN" if self.current == "X"
                else (
                    "COMPUTER'S TURN" if self.mode == "AI"
                    else "PLAYER O'S TURN"
                )
            )
            self.status_dot.setStyleSheet(
                f"color: {color}; font-size: 13px;"
            )
            self.turn_symbol.setText(self.current)
            self.turn_symbol.setStyleSheet(
                f"color: {color}; font-size: 21px; font-weight: 900;"
            )

        self.update_scores()


def build(shell):
    return TicTacToe(shell)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = build(None)
    window.resize(480, 800)
    window.setMinimumSize(360, 600)
    window.show()
    sys.exit(app.exec())
