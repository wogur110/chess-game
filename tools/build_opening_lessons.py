"""Prepare offline writing drafts for the most played moves in the bundled book.

    python tools/build_opening_lessons.py --output tools/cache/lesson_drafts.json

Use --notes with an earlier bundle to keep wording for unchanged evidence.
Add the English and Korean explanations after reviewing the engine variations.
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import sys
import tempfile
from pathlib import Path

import chess
import chess.engine

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.engine_manager import find_stockfish


def ranked_moves(book: dict, limit: int) -> list[tuple[int, str, str]]:
    """Count occurrences of each (position before the move, played move)."""
    moves = [
        (white + draws + black, epd, uci)
        for epd, (_, _, _, stats) in book["stats"].items()
        for uci, (_, white, draws, black) in stats.items()
    ]
    return sorted(moves, key=lambda entry: (-entry[0], entry[1], entry[2]))[:limit]


def analyse_moves(book: dict, engine_path: str, count: int, depth: int) -> dict:
    lessons = []
    with chess.engine.SimpleEngine.popen_uci(engine_path) as engine:
        engine.configure({"Threads": 1, "Hash": 16})
        engine_name = engine.id["name"]
        for games, epd, uci in ranked_moves(book, count):
            board = chess.Board(epd)
            played = chess.Move.from_uci(uci)
            if played not in board.legal_moves:
                raise ValueError(f"Illegal book move {uci} at {epd}")
            board.push(played)
            # Each position gets a fresh UCI game, including cleared search tables.
            analysis = engine.analyse(board, chess.engine.Limit(depth=depth), game=object())
            score = analysis["score"].white()
            pv = analysis.get("pv", [])[:3]
            if not pv and not board.is_game_over():
                raise ValueError(f"Missing Stockfish continuation after {epd} {uci}")
            for move in pv:
                if move not in board.legal_moves:
                    raise ValueError(f"Illegal Stockfish move {move} at {board.epd()}")
                board.push(move)
            lessons.append({
                "epd": epd, "uci": uci, "games": games,
                "pv": [move.uci() for move in pv],
                "score_cp": score.score(), "mate": score.mate(), "en": "", "ko": "",
            })
    return {
        "schema_version": 1, "source": book["source"], "games_used": book["games_used"],
        "engine": {"name": engine_name, "depth": depth, "score_pov": "white"},
        "lessons": lessons,
    }


def copy_notes(old: dict, new: dict, *, protect_destination: bool):
    indexed = {(row["epd"], row["uci"]): row for row in new["lessons"]}
    for old_row in old["lessons"]:
        if not (old_row["en"] or old_row["ko"]):
            continue
        row = indexed.get((old_row["epd"], old_row["uci"]))
        unchanged = (
            row is not None and old["engine"] == new["engine"]
            and all(row[k] == old_row[k] for k in ("games", "pv", "score_cp", "mate"))
        )
        if unchanged:
            for field in ("en", "ko", "illustration"):
                if old_row.get(field):
                    if protect_destination and row.get(field) and row[field] != old_row[field]:
                        raise ValueError("Conflicting lesson material at destination. Choose a new --output.")
                    row[field] = old_row[field]
        elif protect_destination:
            raise ValueError("Destination has notes for changed evidence. Choose a new --output.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--book", type=Path, default=ROOT / "app/data/openings.json.gz")
    parser.add_argument("--engine", help="Local Stockfish executable (default: bundled engine or PATH)")
    parser.add_argument("--count", type=int, default=50)
    parser.add_argument("--depth", type=int, default=16)
    parser.add_argument("--notes", type=Path, help="Previous lesson bundle with edited text")
    parser.add_argument("--output", type=Path, default=ROOT / "tools/cache/opening_lesson_drafts.json")
    args = parser.parse_args()
    if args.count < 1 or args.depth < 1:
        parser.error("--count and --depth must be positive")
    engine_path = args.engine or find_stockfish()
    if not engine_path:
        parser.error("Stockfish not found. Set --engine to a local executable.")
    with gzip.open(args.book, "rt", encoding="utf-8") as source:
        result = analyse_moves(json.load(source), engine_path, args.count, args.depth)
    if args.notes:
        copy_notes(json.loads(args.notes.read_text(encoding="utf-8")), result, protect_destination=False)
    if args.output.exists():
        copy_notes(json.loads(args.output.read_text(encoding="utf-8")), result, protect_destination=True)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    with tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False) as out:
        staging = Path(out.name)
    try:
        staging.write_bytes(payload.encode("utf-8"))
        os.replace(staging, args.output)
    finally:
        staging.unlink(missing_ok=True)
    print(f"Wrote {len(result['lessons'])} lessons to {args.output}")


if __name__ == "__main__":
    main()
