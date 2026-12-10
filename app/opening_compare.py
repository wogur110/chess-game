"""Compare two legal opening moves and replay their continuations side by side."""

from __future__ import annotations

import chess
from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtWidgets import (
    QComboBox, QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QSizePolicy, QVBoxLayout, QWidget,
)

from .i18n import tr
from .opening_book import OpeningBook
from .opening_candidates import CandidateAnalysis, CandidateReport
from .opening_replay import ReplayWidget


class CandidateComparisonDialog(QDialog):
    def __init__(self, board: chess.Board, *, book: OpeningBook | None = None,
                 orientation: chess.Color = chess.WHITE,
                 preferred_move: chess.Move | None = None, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(tr("Compare candidate moves"))
        self.base = board.copy()
        legal = sorted(self.base.legal_moves, key=self.base.san)
        if self.base.is_game_over() or len(legal) < 2:
            raise ValueError("Comparing candidates requires two legal moves in a playable position")
        popular = book.book_replies(self.base) if book else []
        ranked = [chess.Move.from_uci(entry.uci) for entry in popular]
        if preferred_move in legal:
            ranked.insert(0, preferred_move)
        moves = list(dict.fromkeys(ranked + legal))

        self.move_selectors: list[QComboBox] = []
        self.note_labels: list[QLabel] = []
        self.score_labels: list[QLabel] = []
        self.line_labels: list[QLabel] = []
        self.replays: list[ReplayWidget] = []
        self._reports: tuple[CandidateReport, ...] = ()

        layout = QVBoxLayout(self)
        side = tr("White") if self.base.turn else tr("Black")
        heading = QLabel(tr("{side} to move · move {number}", side=side,
                            number=self.base.fullmove_number))
        heading.setObjectName("StatusLabel")
        layout.addWidget(heading)

        scroll = QScrollArea()
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidgetResizable(True)
        content = QWidget()
        grid = QGridLayout(content)
        grid.setContentsMargins(0, 4, 0, 4)
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(6)
        scroll.setWidget(content)
        layout.addWidget(scroll, 1)
        for col, title in enumerate((tr("Candidate A"), tr("Candidate B"))):
            selector_row = QHBoxLayout()
            label = QLabel(title)
            selector_row.addWidget(label)
            selector = QComboBox()
            selector.setAccessibleName(title)
            label.setBuddy(selector)
            for move in moves:
                selector.addItem(self.base.san(move), move.uci())
            selector.setCurrentIndex(col)
            selector_row.addWidget(selector, 1)
            self.move_selectors.append(selector)
            grid.addLayout(selector_row, 0, col)

            for row, labels in enumerate((self.score_labels, self.note_labels), 1):
                text = QLabel()
                text.setWordWrap(True)
                text.setTextFormat(Qt.TextFormat.PlainText)
                text.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
                text.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
                labels.append(text)
                grid.addWidget(text, row, col)
            self.score_labels[col].setObjectName("StatusLabel")
            replay = ReplayWidget(orientation)
            self.replays.append(replay)
            self.line_labels.append(replay.line_label)
            grid.addWidget(replay, 3, col)
            grid.setColumnStretch(col, 1)
        grid.setRowStretch(3, 1)

        close_button = QPushButton(tr("Close comparison"))
        close_button.setAutoDefault(False)
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button, 0, Qt.AlignmentFlag.AlignRight)
        available = self.screen().availableGeometry()
        self.resize(min(920, available.width() - 30), min(720, available.height() - 60))

        self.analysis = CandidateAnalysis(parent=self)
        self.analysis.updated.connect(self._render)
        self.finished.connect(self.analysis.shutdown)
        for col, selector in enumerate(self.move_selectors):
            selector.currentIndexChanged.connect(lambda _, col=col: self._choose(col))
        self._choose(0)

    def _choose(self, col: int):
        selector = self.move_selectors[col]
        other = self.move_selectors[1 - col]
        if selector.currentData() == other.currentData():
            # Selecting the other column's move exchanges the two candidates.
            with QSignalBlocker(other):
                other.setCurrentIndex(other.findData(self._reports[col].move.uci()))
        a, b = (chess.Move.from_uci(box.currentData()) for box in self.move_selectors)
        self._render(self.analysis.request(self.base, (a, b)))

    def _render(self, reports: tuple[CandidateReport, CandidateReport]):
        for col, report in enumerate(reports):
            old = self._reports[col] if self._reports else None
            self.note_labels[col].setText(report.note)
            if report.status == "ready":
                value = report.white_evaluation
                score = tr("Stockfish · evaluation for White {score}",
                           score="0.0" if value in ("-0.0", "+0.0") else value)
            elif report.status == "terminal":
                score = tr("Game result · {result}", result=report.white_evaluation)
            elif report.status == "loading":
                score = tr("Analyzing with Stockfish…")
            else:
                score = tr("Stockfish analysis unavailable")
            self.score_labels[col].setText(score)
            replay = self.replays[col]
            if old is None or (old.move, old.pv) != (report.move, report.pv):
                # A newly calculated continuation can arrive while the learner
                # is looking at the shared starting position.
                ply = replay.ply if old and old.move == report.move else 1
                line = (report.move, *report.pv)
                replay.set_line(self.base, line, ply=min(ply, len(line)))
        self._reports = reports
