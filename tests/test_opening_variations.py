"""End-to-end checks for opening replays and candidate comparisons."""

import os
import time
import unittest
from concurrent.futures import Future
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import chess
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from app.engine_lessons import engine_lesson
from app.engine_manager import find_stockfish
from app.opening_candidates import CandidateAnalysis
from app.opening_compare import CandidateComparisonDialog
from app.opening_replay import OpeningReplayDialog
from app.opening_tab import OpeningStudyTab


def play(board, san_line):
    for san in san_line.split():
        board.push_san(san)
    return board


class OpeningVariationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.tab = OpeningStudyTab()
        self.addCleanup(self.tab.close)
        self.tab.show()

    def test_note_link_replays_the_selected_ply_and_compares_from_it(self):
        tab = self.tab
        for move in play(chess.Board(), "e4 e5 Nf3 Nc6 Bb5 a6").move_stack:
            tab.board_widget.moveRequested.emit(move)
        original = tab.current_moves()
        tab.board_widget.set_orientation(chess.BLACK)
        tab.note_selector.setCurrentIndex(4)  # Read 3.Bb5 while 3...a6 is on the main board.
        self.assertIn('href="lesson/5"', tab.note_label.text())
        tab.note_label.linkActivated.emit("lesson/5")
        dialog = tab.findChild(OpeningReplayDialog)
        replay = dialog.replay
        tactic = play(chess.Board(), "e4 e5 Nf3 Nc6 Bb5 a6 Bxc6 dxc6 Nxe5 Qd4")
        self.assertEqual(replay.current_position().fen(), tactic.fen())
        self.assertEqual(replay.board_widget.orientation(), chess.BLACK)
        self.assertEqual(set(replay.board_widget._marked_squares), {chess.E5, chess.E4})
        replay.line_label.linkActivated.emit("1")  # After 3...a6.
        self.assertFalse(replay.board_widget._marked_squares)
        with patch("app.opening_candidates.find_stockfish", return_value=None):
            dialog.compare_button.click()
        comparison = dialog.findChild(CandidateComparisonDialog)
        self.assertEqual(comparison.base.move_stack, original)
        self.assertEqual(comparison.move_selectors[0].currentText(), "Bxc6")
        self.assertEqual(comparison.move_selectors[1].currentText(), "Ba4")
        self.assertTrue(all(r.board_widget.orientation() == chess.BLACK for r in comparison.replays))
        for r in comparison.replays:
            r.nav_buttons["start"].click()
            self.assertEqual(r.current_position().move_stack, original)
        comparison.accept()
        self.assertEqual(replay.ply, 1)
        dialog.close_button.click()
        self.assertEqual(tab.note_selector.currentIndex(), 4)
        self.assertEqual(tab.current_moves(), original)

    def test_pending_drill_reply_resumes_once_after_replay_closes(self):
        tab = self.tab
        line = next(line for line in tab.book.families["Ruy Lopez"] if line.name == "Ruy Lopez")
        tab.browser.lineSelected.emit(line)
        tab.drill_button.click()
        e4 = chess.Move.from_uci("e2e4")
        tab.board_widget.moveRequested.emit(e4)
        self.assertTrue(tab.engine_line_label.isHidden())
        tab.reveal_note_button.click()
        tab.engine_line_label.linkActivated.emit("engine")
        dialog = tab.findChild(OpeningReplayDialog)
        after_e4 = play(chess.Board(), "e4")
        self.assertEqual(dialog.replay.current_position().fen(), after_e4.fen())
        dialog.replay.nav_buttons["end"].click()
        for reply in engine_lesson(chess.Board(), e4).pv:
            after_e4.push(reply)
        self.assertEqual(dialog.replay.current_position().fen(), after_e4.fen())
        QTest.qWait(600)
        self.assertEqual(tab.current_moves(), [e4])
        dialog.reject()
        self.assertEqual(tab.current_moves(), [e4])
        QTest.qWait(650)
        self.assertEqual(tab.current_moves(), play(chess.Board(), "e4 e5").move_stack)
        self.assertEqual(tab._drill_mistakes, 0)

    def test_comparison_offline_swaps_candidates_and_accepts_out_of_book_moves(self):
        tab = self.tab
        with patch("app.opening_candidates.find_stockfish", return_value=None):
            tab.compare_button.click()
        dialog = tab.findChild(CandidateComparisonDialog)
        a, b = dialog.move_selectors
        self.assertEqual((a.currentText(), b.currentText()), ("e4", "d4"))
        self.assertEqual(a.count(), 20)
        a.setCurrentIndex(a.findText("d4"))
        self.assertEqual((a.currentText(), b.currentText()), ("d4", "e4"))
        b.setCurrentIndex(b.findText("Nh3"))
        self.assertEqual([r.status for r in dialog._reports], ["ready", "unavailable"])
        self.assertTrue(all(label.text() for label in dialog.note_labels))
        self.assertEqual(dialog.replays[1].current_position().fen(), play(chess.Board(), "Nh3").fen())
        dialog.reject()
        self.assertEqual(tab.current_moves(), [])
        for move in play(chess.Board(), "f3 e5 g4 Qh4#").move_stack:
            tab.board_widget.moveRequested.emit(move)
        self.assertFalse(tab.compare_button.isEnabled())

    @unittest.skipUnless(find_stockfish(), "requires a local Stockfish")
    def test_uncached_candidate_gets_a_live_reply_and_white_score(self):
        before = play(chess.Board(), "e4 e5 Nf3 Nc6 Bb5 a6")
        moves = before.parse_san("Ba4"), before.parse_san("Bxc6")
        service = CandidateAnalysis()
        self.addCleanup(service.shutdown)
        completed = []
        service.updated.connect(completed.append)
        initial = service.request(before, moves)
        self.assertEqual([r.status for r in initial], ["ready", "loading"])
        deadline = time.monotonic() + 12
        while not completed and time.monotonic() < deadline:
            QTest.qWait(40)
        self.assertTrue(completed)
        cached, live = completed[0]
        self.assertEqual(cached, initial[0])
        self.assertEqual(live.status, "ready")
        self.assertTrue(live.white_evaluation)
        self.assertTrue(live.pv)
        position = before.copy()
        position.push(live.move)
        for reply in live.pv:
            self.assertTrue(position.is_legal(reply))
            position.push(reply)
        self.assertEqual(service.request(before, moves), (cached, live))

    def test_old_engine_response_cannot_replace_new_selection(self):
        with patch("app.opening_candidates.find_stockfish", return_value="stockfish"):
            service = CandidateAnalysis()
        self.addCleanup(service.shutdown)
        updates = []
        service.updated.connect(updates.append)
        before = chess.Board()
        old_job = Future()
        old_job.set_running_or_notify_cancel()
        with patch.object(service._pool, "submit", return_value=old_job):
            original = service.request(before, (before.parse_san("e4"), before.parse_san("a3")))
            current = service.request(before, (before.parse_san("d4"), before.parse_san("e4")))
        old_job.set_result(original)
        service._collect()
        self.assertFalse(updates)
        self.assertEqual([r.status for r in current], ["ready", "ready"])
