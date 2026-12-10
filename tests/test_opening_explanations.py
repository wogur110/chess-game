"""Opening study regressions. Run with python -m unittest discover -s tests."""

import gzip
import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import chess
from PySide6.QtGui import QTextDocument
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from app.engine_lessons import engine_lesson, load_engine_lessons
from app.i18n import current_language, set_language
from app.opening_commentary import describe_move
from app.opening_notes import opening_note
from app.opening_tab import OpeningStudyTab


def position(moves):
    board = chess.Board()
    for san in moves.split():
        board.push_san(san)
    return board


class ExplanationTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(set_language, current_language())
        set_language("en")

    def test_popular_lessons_match_book_frequencies_and_legal_engine_lines(self):
        data_dir = Path(__file__).resolve().parents[1] / "app" / "data"
        with gzip.open(data_dir / "openings.json.gz", "rt", encoding="utf-8") as source:
            stats = json.load(source)["stats"]
        ranking = sorted((-sum(results[1:]), epd, uci)
                         for epd, (_, _, _, moves) in stats.items()
                         for uci, results in moves.items())
        bundle = json.loads((data_dir / "opening_lessons.json").read_text(encoding="utf-8"))
        self.assertEqual([(-row["games"], row["epd"], row["uci"]) for row in bundle["lessons"]],
                         ranking[:50])
        for row in bundle["lessons"]:
            with self.subTest(epd=row["epd"], move=row["uci"]):
                before = chess.Board(row["epd"])
                move = before.parse_uci(row["uci"])
                lesson = engine_lesson(before, move)
                self.assertIsNotNone(lesson)
                for language in ("en", "ko"):
                    set_language(language)
                    self.assertEqual(lesson.note, row[language])
                    self.assertGreater(len(lesson.note.split()), 5)
                self.assertRegex(row["ko"], "[가-힣]")
                self.assertNotEqual(row["en"], row["ko"])
                self.assertEqual(len(lesson.pv), 3)
                self.assertNotEqual(row["score_cp"] is None, row["mate"] is None)
                before.push(move)
                for reply in lesson.pv:
                    self.assertTrue(before.is_legal(reply))
                    before.push(reply)

    def test_engine_lessons_follow_transpositions(self):
        original = position("e4 e5 Nf3 Nc6")
        other_order = position("Nf3 Nc6 e4 e5")
        move = original.parse_san("Bb5")
        self.assertIsNotNone(engine_lesson(original, move))
        self.assertEqual(engine_lesson(original, move), engine_lesson(other_order, move))

    def test_missing_or_damaged_engine_corpus_leaves_fallback_available(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "lessons.json"
            self.assertFalse(load_engine_lessons(Path(tmp) / "missing.json"))
            path.write_text("{", encoding="utf-8")
            self.assertFalse(load_engine_lessons(path))

    def test_illegal_engine_line_does_not_hide_other_lessons(self):
        bundle_path = Path(__file__).resolve().parents[1] / "app/data/opening_lessons.json"
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        damaged, valid = bundle["lessons"][:2]
        damaged["pv"] = [damaged["uci"]]  # The move was already played.
        bundle["lessons"] = [damaged, valid]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "lessons.json"
            path.write_text(json.dumps(bundle), encoding="utf-8")
            self.assertEqual(set(load_engine_lessons(path)), {(valid["epd"], valid["uci"])})

    def test_written_note_follows_the_position_across_move_orders(self):
        spanish = position("e4 e5 Nf3 Nc6")
        transposed = position("Nf3 Nc6 e4 e5")
        move = spanish.parse_san("Bb5")
        english = opening_note(spanish, move)
        self.assertTrue(english)
        self.assertEqual(opening_note(transposed, move), english)
        # The same bishop can go to b5 before the black knight reaches c6.
        other = position("e4 e5 Nf3 Nf6")
        self.assertTrue(other.is_legal(move))
        self.assertNotEqual(opening_note(other, move), english)
        set_language("ko")
        self.assertRegex(opening_note(transposed, move), "[가-힣]")

    def test_special_move_explanations_in_both_languages(self):
        mate = position("f3 e5 g4")
        cases = [
            (mate, "Qh4#", "mate", "메이트"),
            (chess.Board("8/P3k3/8/8/8/8/8/4K3 w - - 0 1"),
             "a8=N", "knight", "나이트"),
            (chess.Board("4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1"),
             "exd6", "en passant", "앙파상"),
            (chess.Board("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1"),
             "O-O-O", "rook to d1", "캐슬링"),
        ]
        for board, san, en, ko in cases:
            move = board.parse_san(san)
            original = board.fen(), list(board.move_stack)
            for language, word in (("en", en), ("ko", ko)):
                with self.subTest(san=san, language=language):
                    set_language(language)
                    self.assertIn(word, describe_move(board, move).lower())
                    self.assertEqual((board.fen(), board.move_stack), original)

    def test_pin_requires_a_clear_line_to_the_king(self):
        spanish = position("e4 e5 Nf3 Nc6")
        text = describe_move(spanish, spanish.parse_san("Bb5"))
        self.assertIn("c6", text)
        self.assertNotIn("pin", text)
        nimzo = position("d4 Nf6 c4 e6 Nc3")
        text = describe_move(nimzo, nimzo.parse_san("Bb4"))
        self.assertIn("c3", text)
        self.assertIn("pin", text)

    def test_discovered_check_identifies_the_checker(self):
        board = chess.Board("4k3/8/8/8/4B3/8/8/4R1K1 w - - 0 1")
        text = describe_move(board, board.parse_san("Bg2+"))
        self.assertIn("rook", text)
        self.assertIn("e1", text)


class StudyTabTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.addCleanup(set_language, current_language())
        set_language("ko")
        self.tab = OpeningStudyTab()
        self.addCleanup(self.tab.close)
        self.line = next(line for line in self.tab.book.families["Ruy Lopez"]
                         if line.name == "Ruy Lopez")

    def test_demo_navigation_branch_and_reset(self):
        tab = self.tab
        tab.browser.lineSelected.emit(self.line)
        self.assertFalse(tab.note_selector.isEnabled())
        tab.nav_buttons["end"].click()
        self.assertEqual(tab.note_selector.currentText(), "3. Bb5")
        before = position("e4 e5 Nf3 Nc6")
        spanish = engine_lesson(before, before.parse_san("Bb5"))
        document = QTextDocument()
        document.setHtml(tab.note_label.text())
        self.assertEqual(document.toPlainText(), spanish.note)
        self.assertIn("백 기준", tab.note_label.toolTip())
        self.assertIn(spanish.white_evaluation, tab.note_label.toolTip())
        after = position("e4 e5 Nf3 Nc6 Bb5")
        self.assertIn(after.variation_san(spanish.pv), tab.engine_line_label.text())
        tab.step_back()
        self.assertEqual(tab.note_selector.currentText(), "2... Nc6")
        # Freely explore a different continuation at the same ply.
        tab.board_widget.moveRequested.emit(before.parse_san("Bc4"))
        self.assertEqual(tab.note_selector.currentText(), "3. Bc4")
        self.assertEqual(tab.note_selector.findText("3. Bb5"), -1)
        self.assertEqual(tab.note_label.text(), engine_lesson(before, before.parse_san("Bc4")).note)
        tab.reset_button.click()
        self.assertEqual(tab.note_selector.count(), 0)
        self.assertFalse(tab.note_selector.isEnabled())
        self.assertIn("한 수", tab.note_label.text())
        self.assertTrue(tab.engine_line_label.isHidden())

    def test_free_exploration_continues_past_book_moves(self):
        tab = self.tab
        tab.moves_panel.moveClicked.emit("a2a3")
        tab.moves_panel.moveClicked.emit("h7h6")
        before = position("a3 h6")
        move = before.parse_san("Ra2")
        tab.board_widget.moveRequested.emit(move)
        self.assertEqual(tab.note_selector.currentText(), "2. Ra2")
        self.assertRegex(tab.note_label.text(), "[가-힣]")
        self.assertEqual(tab.note_label.text(), describe_move(before, move))
        self.assertTrue(tab.engine_line_label.isHidden())

    def test_drill_reviews_both_sides_after_reply(self):
        tab = self.tab
        tab.browser.lineSelected.emit(self.line)
        tab.drill_button.click()
        tab.board_widget.moveRequested.emit(chess.Move.from_uci("d2d4"))
        self.assertEqual(tab.note_selector.count(), 0)
        tab.board_widget.moveRequested.emit(chess.Move.from_uci("e2e4"))
        white_note = tab.note_label.text()
        self.assertRegex(white_note, "[가-힣]")
        self.assertTrue(tab.engine_line_label.isHidden())
        QTest.qWait(650)  # The opponent replies on the tab's 450 ms Qt timer.
        self.assertEqual(tab.note_selector.currentText(), "1... e5")
        self.assertNotEqual(tab.note_label.text(), white_note)
        history = tab.current_moves()
        tab.note_selector.setCurrentIndex(0)
        tab.set_show_arrows(False)
        self.assertEqual(tab.note_label.text(), white_note)
        self.assertEqual(tab.current_moves(), history)
        tab.reveal_note_button.click()
        self.assertEqual(tab.note_label.text(), engine_lesson(chess.Board(), history[0]).note)
        self.assertFalse(tab.engine_line_label.isHidden())
        self.assertIn("1...", tab.engine_line_label.text())
        tab.note_selector.setCurrentIndex(1)
        self.assertTrue(tab.engine_line_label.isHidden())
        tab.step_back()
        self.assertEqual(tab.note_selector.count(), 0)
        self.assertEqual(tab.current_moves(), [])
