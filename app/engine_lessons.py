"""Offline, AI-authored opening notes with precomputed Stockfish continuations."""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import chess
import chess.engine

from .eval_utils import format_score_white
from .i18n import current_language


@dataclass(frozen=True)
class EngineLesson:
    en: str
    ko: str
    pv: tuple[chess.Move, ...]
    engine_name: str
    depth: int
    games: int
    white_evaluation: str
    illustration: tuple[chess.Move, ...] = ()
    targets: tuple[chess.Square, ...] = ()

    @property
    def note(self) -> str:
        return self.ko if current_language() == "ko" else self.en


def _read_moves(board: chess.Board, codes: list) -> tuple[chess.Move, ...]:
    moves = []
    for code in codes:
        move = chess.Move.from_uci(code)
        if not board.is_legal(move):
            raise ValueError("Illegal move in lesson")
        board.push(move)
        moves.append(move)
    return tuple(moves)


@lru_cache(maxsize=1)
def load_engine_lessons(
    path: Path = Path(__file__).with_name("data") / "opening_lessons.json",
) -> dict[tuple[str, str], EngineLesson]:
    """Load optional lessons once, omitting malformed or illegal entries."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        return {}
    engine, rows = data.get("engine"), data.get("lessons")
    if not isinstance(engine, dict) or not isinstance(rows, list):
        return {}
    if engine.get("score_pov") != "white":
        return {}
    name, depth = engine.get("name"), engine.get("depth")
    if not isinstance(name, str) or not name.strip() or type(depth) is not int or depth <= 0:
        return {}

    lessons = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        en, ko, games, pv = (row.get(k) for k in ("en", "ko", "games", "pv"))
        epd, uci = row.get("epd"), row.get("uci")
        if not all(isinstance(s, str) and s.strip() for s in (epd, uci, en, ko)):
            continue
        if type(games) is not int or games < 1 or not isinstance(pv, list):
            continue
        cp, mate = row.get("score_cp"), row.get("mate")
        if type(cp) is int and mate is None:
            score = chess.engine.Cp(cp)
        elif type(mate) is int and cp is None:
            score = chess.engine.Mate(mate)
        else:
            continue
        try:
            board = chess.Board(epd)
            if not board.is_valid():
                continue
            key = (board.epd(), uci)
            _read_moves(board, [uci])
            if not pv and not board.is_game_over():
                continue
            replies = _read_moves(board.copy(stack=False), pv)
        except (TypeError, ValueError):
            continue
        illustration = targets = ()
        example = row.get("illustration")
        if isinstance(example, dict):
            try:
                illustration = _read_moves(board, example["moves"])
                targets = tuple(chess.parse_square(sq) for sq in example.get("targets", []))
            except (KeyError, TypeError, ValueError):
                illustration = targets = ()
        evaluation = format_score_white(chess.engine.PovScore(score, chess.WHITE))
        lessons[key] = EngineLesson(en, ko, replies, name, depth, games, evaluation,
                                    illustration, targets)
    return lessons


def engine_lesson(before: chess.Board, move: chess.Move) -> EngineLesson | None:
    """Look up a lesson by the position and the played move, including transpositions."""
    return load_engine_lessons().get((before.epd(), move.uci()))
