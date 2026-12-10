"""Compare two played alternatives using bundled lessons and local Stockfish."""

from __future__ import annotations

from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass, replace
from threading import Event

import chess
import chess.engine
from PySide6.QtCore import QObject, QTimer, Signal

from .engine_lessons import engine_lesson
from .engine_manager import _popen_kwargs, find_stockfish
from .eval_utils import format_score_white
from .i18n import current_language
from .opening_commentary import describe_move
from .opening_notes import opening_note


@dataclass(frozen=True)
class CandidateReport:
    move: chess.Move
    note: str
    status: str
    pv: tuple[chess.Move, ...] = ()
    white_evaluation: str = ""


def _reply_line(after: chess.Board, moves: tuple[chess.Move, ...]) -> tuple[chess.Move, ...]:
    """Replay against the actual history, stopping at automatic game endings."""
    for index, reply in enumerate(moves):
        if after.is_game_over():
            return moves[:index]
        if not after.is_legal(reply):
            return ()
        after.push(reply)
    return moves


def _initial_report(before: chess.Board, move: chess.Move, available: bool) -> CandidateReport:
    after = before.copy()
    after.push(move)
    outcome = after.outcome()
    if outcome is not None:
        result = "½–½" if outcome.winner is None else outcome.result()
        return CandidateReport(move, describe_move(before, move), "terminal", white_evaluation=result)

    lesson = engine_lesson(before, move)
    if lesson is not None:
        return CandidateReport(move, lesson.note, "ready", _reply_line(after, lesson.pv),
                               lesson.white_evaluation)
    note = opening_note(before, move) or describe_move(before, move)
    return CandidateReport(move, note, "loading" if available else "unavailable")


def _analyse(path: str, before: chess.Board, reports: tuple[CandidateReport, ...],
             cancelled: Event) -> tuple[CandidateReport, ...]:
    results = list(reports)
    try:
        with chess.engine.SimpleEngine.popen_uci(path, timeout=4, **_popen_kwargs()) as engine:
            engine.configure({"Threads": 1, "Hash": 16})
            for i, report in enumerate(reports):
                if cancelled.is_set():
                    break
                if report.status != "loading":
                    continue
                position = before.copy()
                position.push(report.move)
                info = engine.analyse(position, chess.engine.Limit(depth=16, time=1.5), game=object())
                pv = _reply_line(position, tuple(info.get("pv", ())[:3]))
                if not pv or info.get("score") is None:
                    continue
                results[i] = replace(report, status="ready", pv=pv,
                                     white_evaluation=format_score_white(info["score"]))
    except (OSError, chess.engine.EngineError, TimeoutError):
        pass  # Keep any completed results and all locally generated notes.
    return tuple(replace(r, status="unavailable") if r.status == "loading" else r for r in results)


class CandidateAnalysis(QObject):
    """GUI-thread service. Only the latest requested pair can deliver an update."""

    updated = Signal(object)  # tuple[CandidateReport, CandidateReport]

    def __init__(self, parent: QObject | None = None):
        super().__init__(parent)
        self._path = find_stockfish()
        # The executor starts a thread only when an uncached move needs analysis.
        self._pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="opening-candidates")
        self._future: Future | None = None
        self._cancelled = Event()
        self._position_key = None
        self._ready: dict[chess.Move, CandidateReport] = {}
        self._timer = QTimer(self)
        self._timer.setInterval(50)
        self._timer.timeout.connect(self._collect)
        self._closed = False

    def request(self, before: chess.Board,
                moves: tuple[chess.Move, chess.Move]) -> tuple[CandidateReport, CandidateReport]:
        if self._closed:
            raise RuntimeError("Candidate analysis is closed")
        if (len(moves) != 2 or moves[0] == moves[1] or before.is_game_over()
                or any(not before.is_legal(move) for move in moves)):
            raise ValueError("Choose two different legal moves from a playable position")

        self.cancel()
        # Include history for repetition and result claims. Cache only the open
        # position so replacing one candidate preserves the other's analysis.
        key = (before.root().fen(), tuple(before.move_stack), before.fen(), current_language())
        if key != self._position_key:
            self._ready.clear()
            self._position_key = key
        first, second = moves
        reports = (self._ready.get(first) or _initial_report(before, first, bool(self._path)),
                   self._ready.get(second) or _initial_report(before, second, bool(self._path)))
        if self._path and any(r.status == "loading" for r in reports):
            self._cancelled = Event()
            self._future = self._pool.submit(_analyse, self._path, before.copy(), reports, self._cancelled)
            self._timer.start()
        return reports

    def _collect(self):
        future = self._future
        if future is not None and future.done():
            self._timer.stop()
            self._future = None
            reports = future.result()
            self._ready.update((r.move, r) for r in reports if r.status == "ready")
            self.updated.emit(reports)

    def cancel(self):
        self._cancelled.set()
        self._timer.stop()
        if self._future is not None:
            self._future.cancel()
            self._future = None

    def shutdown(self):
        if not self._closed:
            self._closed = True
            self.cancel()
            self._pool.shutdown(wait=False, cancel_futures=True)
