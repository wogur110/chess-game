"""Step through an opening variation on a separate, read-only board."""

from __future__ import annotations

from collections.abc import Sequence
from functools import partial

import chess
from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (QDialog, QHBoxLayout, QLabel, QPushButton, QSizePolicy,
                               QToolButton, QVBoxLayout, QWidget)

from . import theme
from .board_widget import BoardWidget
from .i18n import tr


class _ReplayBoard(BoardWidget):
    def sizeHint(self) -> QSize:
        # Let two boards share a dialog without requesting two full-size study boards.
        return self.minimumSize()


class ReplayWidget(QWidget):
    cursorChanged = Signal(int)

    def __init__(self, orientation: chess.Color, parent: QWidget | None = None):
        super().__init__(parent)
        self._moves: tuple[chess.Move, ...] = ()
        self._positions: list[chess.Board] = []
        self._notation: list[str] = []
        self._targets: tuple[chess.Square, ...] = ()
        self.ply = 0
        self.setFocusPolicy(Qt.StrongFocus)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.board_widget = _ReplayBoard()
        self.board_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.board_widget.set_movable_colors([])
        self.board_widget.set_orientation(orientation)
        self.board_widget.setFocusPolicy(Qt.ClickFocus)
        layout.addWidget(self.board_widget, 1)

        self.line_label = QLabel()
        self.line_label.setTextFormat(Qt.RichText)
        self.line_label.setTextInteractionFlags(Qt.LinksAccessibleByMouse | Qt.LinksAccessibleByKeyboard)
        self.line_label.setToolTip(tr("Select a move to see its position"))
        self.line_label.setWordWrap(True)
        self.line_label.setAlignment(Qt.AlignCenter)
        self.line_label.linkActivated.connect(lambda index: self.set_ply(int(index)))
        layout.addWidget(self.line_label)

        nav = QHBoxLayout()
        layout.addLayout(nav)
        self.nav_buttons = {}
        self.progress_label = QLabel()
        self.progress_label.setAlignment(Qt.AlignCenter)
        for key, icon, text, shortcut_key in (
            ("start", "⏮", tr("Line start"), Qt.Key_Home),
            ("back", "◀", tr("Previous move"), Qt.Key_Left),
            ("fwd", "▶", tr("Next move"), Qt.Key_Right),
            ("end", "⏭", tr("Line end"), Qt.Key_End),
        ):
            if key == "fwd":
                nav.addWidget(self.progress_label, 1)
            button = QToolButton()
            button.setText(icon)
            button.setAccessibleName(text)
            button.setToolTip(text)
            button.clicked.connect(partial(self._navigate, key))
            self.nav_buttons[key] = button
            nav.addWidget(button)
            shortcut = QShortcut(QKeySequence(shortcut_key), self)
            shortcut.setContext(Qt.WidgetWithChildrenShortcut)
            shortcut.activated.connect(button.click)
        self.board_widget.backRequested.connect(self.nav_buttons["back"].click)
        self.set_line(chess.Board(), ())

    def set_line(self, base: chess.Board, moves: Sequence[chess.Move], *,
                 ply: int = 0, targets: Sequence[chess.Square] = ()):
        """Snapshot the base and legal continuation; ply zero is the shared root."""
        positions = [base.copy()]
        notation = []
        for i, move in enumerate(moves):
            board = positions[-1]
            if not board.is_legal(move):
                raise ValueError(f"Illegal replay move {move.uci()} in {board.fen()}")
            san = board.san(move)
            if board.turn == chess.WHITE:
                san = f"{board.fullmove_number}.&nbsp;{san}"
            elif i == 0:
                san = f"{board.fullmove_number}...{san}"
            notation.append(san)
            after = board.copy()
            after.push(move)
            positions.append(after)

        self._positions = positions
        self._moves = tuple(moves)
        self._notation = notation
        self._targets = ()
        if targets and moves:
            final = positions[-1]
            dest = moves[-1].to_square
            attacked = final.attacks(dest) & final.pin(not final.turn, dest) & final.occupied_co[final.turn]
            self._targets = tuple(square for square in targets if square in attacked)
        self.ply = -1
        self.set_ply(ply)

    def _navigate(self, key: str):
        target = {"start": 0, "back": self.ply - 1, "fwd": self.ply + 1, "end": len(self._moves)}
        self.set_ply(target[key])

    def set_ply(self, ply: int):
        total = len(self._moves)
        ply = max(0, min(ply, total))
        if ply == self.ply:
            return
        animate = self.ply >= 0 and ply == self.ply + 1
        self.ply = ply
        last = self._moves[ply - 1] if ply else None
        marks = self._targets if ply == total else ()
        self.board_widget.set_position(self._positions[ply], last, animate, marked_squares=marks)
        self.progress_label.setText(f"{ply} / {total}" if ply else tr("Starting position"))
        self.nav_buttons["start"].setEnabled(ply > 0)
        self.nav_buttons["back"].setEnabled(ply > 0)
        self.nav_buttons["fwd"].setEnabled(ply < total)
        self.nav_buttons["end"].setEnabled(ply < total)

        links = []
        for index, san in enumerate(self._notation, 1):
            if index == ply:
                links.append(f'<b style="color:{theme.ACCENT}">{san}</b>')
            else:
                links.append(f'<a href="{index}" style="color:{theme.TEXT}">{san}</a>')
        self.line_label.setText(" &nbsp; ".join(links))
        self.line_label.setVisible(bool(links))
        self.cursorChanged.emit(ply)

    def current_position(self) -> chess.Board:
        return self._positions[self.ply].copy()


class OpeningReplayDialog(QDialog):
    compareRequested = Signal(object)  # chess.Board at the current replay ply

    def __init__(self, base: chess.Board, moves: Sequence[chess.Move], orientation: chess.Color,
                 parent: QWidget | None = None, *, note: str = "", title: str = "",
                 targets: Sequence[chess.Square] = ()):
        super().__init__(parent)
        self.setWindowTitle(title or tr("Example replay"))
        layout = QVBoxLayout(self)
        if note:
            note_label = QLabel(note)
            note_label.setTextFormat(Qt.PlainText)
            note_label.setWordWrap(True)
            layout.addWidget(note_label)
        self.replay = ReplayWidget(orientation)
        layout.addWidget(self.replay, 1)
        actions = QHBoxLayout()
        self.compare_button = QPushButton(tr("Compare moves here"))
        self.compare_button.setAutoDefault(False)
        self.compare_button.clicked.connect(lambda: self.compareRequested.emit(self.replay.current_position()))
        actions.addWidget(self.compare_button)
        self.close_button = QPushButton(tr("Return to opening study"))
        self.close_button.setAutoDefault(False)
        self.close_button.clicked.connect(self.accept)
        actions.addWidget(self.close_button)
        layout.addLayout(actions)
        self.replay.cursorChanged.connect(self._update_compare_button)
        self.replay.set_line(base, moves, targets=targets)
        self.replay.setFocus()
        self.resize(540, 650)

    def _update_compare_button(self):
        board = self.replay.current_position()
        self.compare_button.setEnabled(not board.is_game_over() and board.legal_moves.count() >= 2)
