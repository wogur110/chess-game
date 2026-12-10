"""Bilingual opening lessons for specific position/move pairs."""

from __future__ import annotations

import chess

from .i18n import current_language


# Each SAN path identifies the position before its final move and that move.
# The lookup uses EPD so the same lesson works after a different move order.
_LESSONS = (
    ("e4",
     "The e-pawn takes space and controls d5. Leaving e2 also opens diagonals for the bishop on f1 and the queen on d1.",
     "e폰이 중앙 공간을 차지하고 d5를 통제합니다. e2가 비면서 f1 비숍과 d1 퀸의 대각선도 열립니다."),
    ("d4",
     "The d-pawn controls e5 and opens the c1 bishop’s diagonal. The queen on d1 already protects the pawn on d4.",
     "d폰이 e5를 통제하고 c1 비숍의 대각선을 엽니다. d1 퀸이 뒤에서 d4 폰을 지키고 있습니다."),
    ("c4",
     "The c-pawn contests d5 from the flank. White can develop the b1 knight to c3 behind it.",
     "c폰으로 측면에서 중앙의 d5를 견제합니다. 이제 b1 나이트를 c3로 전개해도 c폰의 앞길을 막지 않습니다."),
    ("Nf3",
     "From f3 the knight controls d4 and e5. White can wait to see Black’s setup before choosing which central pawn to advance.",
     "f3 나이트가 d4와 e5를 통제합니다. 백은 흑의 배치를 보고 어느 중앙 폰을 전진시킬지 정할 수 있습니다."),

    # Open games, including the Spanish, Italian and Scotch.
    ("e4 e5",
     "Black claims a share of the center, controls d4 and opens a diagonal for the f8 bishop.",
     "흑도 중앙에 폰을 세워 d4를 통제하고 f8 비숍의 대각선을 엽니다."),
    ("e4 e5 Nf3",
     "White develops a knight with a threat against the e5 pawn. The knight also supports a later d4 advance.",
     "백은 나이트를 전개하면서 e5 폰을 공격합니다. f3 나이트는 이후 d4에 전진할 백 폰도 지켜 줍니다."),
    ("e4 e5 Nf3 Nc6",
     "The b8 knight defends the attacked e5 pawn while developing toward the center.",
     "b8 나이트를 중앙 쪽으로 전개해 공격받던 e5 폰을 지킵니다."),
    ("e4 e5 Nf3 Nf6",
     "Black answers the attack on e5 with a counterattack on e4. Both sides must now account for an attacked central pawn.",
     "흑은 e5 폰을 공격받자 나이트로 e4 폰을 역공합니다. 양쪽 모두 공격받는 중앙 폰을 어떻게 처리할지 고려해야 합니다."),
    ("e4 e5 Nf3 Nc6 Bb5",
     "The bishop attacks the c6 knight, a defender of e5. Exchanging on c6 later can remove that defender.",
     "비숍이 e5 폰을 지키는 c6 나이트를 공격합니다. 백에게는 나중에 c6에서 교환해 그 수비 기물을 없애는 선택이 생깁니다."),
    ("e4 e5 Nf3 Nc6 Bb5 a6",
     "The a-pawn attacks the bishop on b5. White must decide whether to retreat or exchange it for the c6 knight.",
     "a폰으로 b5 비숍을 공격합니다. 백은 비숍을 물릴지, c6 나이트와 교환할지 결정해야 합니다."),
    ("e4 e5 Nf3 Nc6 Bb5 a6 Ba4",
     "Retreating to a4 keeps the bishop and preserves its diagonal toward the c6 knight.",
     "비숍을 a4로 물려 살리면서 c6 나이트를 겨누는 대각선을 유지합니다."),
    ("e4 e5 Nf3 Nc6 Bb5 a6 Bxc6",
     "White trades the bishop for a defender of e5. If Black recaptures with a pawn, Black will have two pawns on the c-file.",
     "백은 비숍을 e5 폰의 수비 기물인 나이트와 교환합니다. 흑이 폰으로 되잡으면 c파일에 흑 폰이 두 개 겹칩니다."),
    ("e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6",
     "Black develops the kingside knight with an attack on e4. This creates a counterthreat while White’s bishop eyes c6.",
     "흑은 킹사이드 나이트를 전개해 e4 폰을 공격합니다. 백 비숍이 c6을 겨누는 동안 흑도 중앙에서 위협을 만듭니다."),
    ("e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6 O-O",
     "White castles while e4 is under attack. The rook on f1 can now move to e1 to support the e-pawn.",
     "백은 e4 폰이 공격받는 상황에서 먼저 캐슬링합니다. 이제 f1 룩은 한 수 만에 e1으로 가서 e폰을 도울 수 있습니다."),
    ("e4 e5 Nf3 Nc6 Bc4",
     "The bishop develops to a diagonal aimed at f7, which only Black’s king defends. White also clears the way to castle.",
     "비숍을 c4로 전개해 흑 킹만 지키는 f7을 겨눕니다. 백은 킹사이드 캐슬링에 필요한 칸도 모두 비웠습니다."),
    ("e4 e5 Nf3 Nc6 Bc4 Bc5",
     "Black’s bishop looks down the diagonal to f2 and controls d4, where White might try to build a pawn center.",
     "흑 비숍이 f2를 향한 대각선에 자리를 잡고 d4를 통제합니다. 백이 d폰을 두 칸 밀면 이 비숍과 중앙에서 맞부딪칩니다."),
    ("e4 e5 Nf3 Nc6 Bc4 Bc5 c3",
     "The c-pawn supports a future d4 push. If Black then takes on d4 with the e-pawn, White can recapture with the c-pawn.",
     "c폰으로 d4를 지켜 d폰의 전진을 준비합니다. 이후 흑 e폰이 d4에서 잡더라도 백은 c폰으로 되잡을 수 있습니다."),
    ("e4 e5 Nf3 Nc6 Bc4 Nf6",
     "Black develops the second knight and immediately attacks e4. White’s f3 knight cannot defend that pawn from its current square.",
     "흑은 두 번째 나이트를 전개하며 곧바로 e4 폰을 공격합니다. 백의 f3 나이트는 지금 자리에서 e4 폰을 지킬 수 없습니다."),
    ("e4 e5 Nf3 Nc6 d4",
     "The d-pawn immediately challenges e5. A pawn exchange on d4 would open the center while both kings are still on their starting squares.",
     "d폰을 바로 밀어 e5 폰에 도전합니다. d4에서 폰이 교환되면 두 킹이 아직 제자리에 있는 동안 중앙이 열립니다."),

    # Sicilian Defense, including the Open Sicilian and its branches.
    ("e4 c5",
     "The c-pawn controls d4 from the flank. If White advances the d-pawn there, Black can trade a wing pawn for a central pawn.",
     "흑은 c폰으로 측면에서 d4를 통제합니다. 백이 d폰을 d4로 밀면 흑은 측면 폰을 백의 중앙 폰과 교환할 수 있습니다."),
    ("e4 c5 Nf3",
     "The knight develops and supports d4. If Black exchanges the c5 pawn for White’s d-pawn there, this knight can recapture.",
     "나이트를 전개해 d4 전진을 준비합니다. 흑 c5 폰이 d4에서 백 d폰을 잡으면 이 나이트가 되잡을 수 있습니다."),
    ("e4 c5 Nf3 d6",
     "The d6 pawn supports c5 and controls e5, so a white pawn advancing to e5 would come under attack.",
     "d6 폰은 c5 폰을 지키고 e5도 통제합니다. 백 e폰이 e5로 전진하면 흑 d폰의 공격을 받습니다."),
    ("e4 c5 Nf3 Nc6",
     "The knight joins the c5 pawn in controlling d4, the square White’s f3 knight is supporting for a d-pawn advance.",
     "나이트가 c5 폰과 함께 d4를 통제합니다. 백이 d폰을 전진시키려는 칸에 흑의 기물 두 개가 작용합니다."),
    ("e4 c5 Nf3 d6 d4",
     "White offers to exchange the d-pawn for Black’s c-pawn. Vacating d2 also frees the c1 bishop.",
     "백은 d폰을 흑 c폰과 교환하자고 제안합니다. d2가 비면서 c1 비숍의 대각선도 열립니다."),
    ("e4 c5 Nf3 d6 d4 cxd4",
     "Black exchanges a flank pawn for White’s central d-pawn. The c-file is now half-open for Black, with White’s c2 pawn still on it.",
     "흑의 c폰이 백의 중앙 폰을 잡고 d4로 옮겨 갑니다. 흑 폰이 c파일을 떠나면서 그 파일에는 백의 c2 폰만 남습니다."),
    ("e4 c5 Nf3 d6 d4 cxd4 Nxd4",
     "White recaptures with a knight. From d4 it reaches into Black’s camp, attacking both c6 and e6.",
     "백은 나이트로 되잡아 중앙에 자리를 잡습니다. d4의 나이트는 흑 진영의 c6과 e6을 모두 겨눕니다."),
    ("e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6",
     "Developing the knight attacks e4, asking White how to defend the remaining central pawn.",
     "나이트를 전개하면서 e4를 공격합니다. 백은 중앙에 남은 e폰을 지킬 방법을 찾아야 합니다."),
    ("e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3",
     "White develops the second knight to defend e4. From c3 it also controls d5.",
     "두 번째 나이트를 전개해 e4 폰을 지킵니다. c3 나이트는 중앙의 d5도 통제합니다."),
    ("e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 a6",
     "The a-pawn keeps White’s knights out of b5 and supports a future queenside expansion with ...b5.",
     "a폰이 b5를 통제해 백 나이트의 진입을 견제합니다. 흑은 이 폰의 지원을 받아 나중에 b폰을 b5로 밀 수도 있습니다."),
    ("e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 g6",
     "Black prepares to develop the f8 bishop to g7. From there its long diagonal runs toward d4, where White has a knight.",
     "흑은 f8 비숍을 g7에 전개할 준비를 합니다. g7에서 시작하는 긴 대각선에는 백의 d4 나이트가 놓여 있습니다."),

    # French and Caro-Kann pawn structures.
    ("e4 e6",
     "The e6 pawn prepares to support ...d5 against White’s center. Even after the d-pawn moves, the e6 pawn will limit the c8 bishop’s diagonal.",
     "e6 폰이 흑의 다음 중앙 도전인 d5 전진을 뒷받침합니다. 다만 d폰이 움직여 d7이 비더라도 e6 폰이 c8 비숍의 대각선을 가로막습니다."),
    ("e4 e6 d4",
     "White places two pawns side by side in the center. The d4 pawn can support the e-pawn if it advances to e5.",
     "백은 두 폰을 중앙에 나란히 세웁니다. e폰이 e5로 전진하면 d4 폰이 그 뒤를 받쳐 줍니다."),
    ("e4 e6 d4 d5",
     "Supported by e6, the d-pawn attacks e4. White can advance, exchange or add a defender to the attacked pawn.",
     "e6 폰의 지원을 받는 d폰이 e4를 공격합니다. 백은 e폰을 밀거나 교환하거나, 수비 기물을 더할 수 있습니다."),
    ("e4 e6 d4 d5 e5",
     "The pawn chain d4–e5 gives White more space and takes f6 away from Black’s g8 knight.",
     "d4와 e5를 잇는 폰 사슬로 백의 공간이 넓어집니다. e5 폰이 f6을 통제해 흑 g8 나이트가 나오기 까다로워집니다."),
    ("e4 e6 d4 d5 e5 c5",
     "Black attacks d4, the base of the pawn chain. Exchanging that pawn would remove a defender of e5.",
     "흑은 백 폰 사슬의 밑동인 d4를 공격합니다. d4 폰을 교환하면 e5 폰의 수비가 약해집니다."),
    ("e4 c6",
     "The c-pawn prepares to support ...d5 against e4. Black’s c8 bishop still has a route out once the d-pawn moves.",
     "c폰을 올려 e4에 도전할 d5 전진을 준비합니다. d폰이 움직이면 c8 비숍이 나올 대각선도 열립니다."),
    ("e4 c6 d4",
     "White establishes pawns on d4 and e4 before Black’s planned ...d5 challenge.",
     "흑이 d5로 중앙에 도전하기 전에 백은 d4와 e4에 폰을 나란히 세워 공간을 차지합니다."),
    ("e4 c6 d4 d5",
     "Black challenges e4 with a pawn supported by c6. After an exchange on d5, the c-pawn can recapture and keep a black pawn in the center.",
     "흑은 c6 폰의 지원을 받으며 e4를 공격합니다. 백이 d5에서 잡으면 c폰으로 되잡아 중앙에 흑 폰을 유지할 수 있습니다."),
    ("e4 c6 d4 d5 e5",
     "White gains space and controls f6. With the center closed, Black has time to bring the c8 bishop outside the pawn chain.",
     "백은 공간을 넓히고 f6을 통제합니다. 중앙 폰들이 맞물린 동안 흑은 c8 비숍을 폰 사슬 밖으로 꺼낼 수 있습니다."),
    ("e4 c6 d4 d5 e5 Bf5",
     "Black develops the bishop before playing ...e6, which would block its route out. From f5 it controls the central e4 square.",
     "흑은 e6에 폰을 세워 길을 막기 전에 비숍부터 꺼냅니다. f5에 자리 잡은 비숍은 중앙의 e4를 통제합니다."),

    # Queen’s Gambit and Indian defenses.
    ("d4 d5",
     "Black prevents White from establishing a pawn on e4 unchallenged. White can attack the d5 pawn from the side with c4.",
     "흑은 백이 e4까지 폰을 나란히 세우면 잡을 수 있도록 d5를 차지합니다. 백에게는 c폰으로 이 d5 폰을 공격하는 방법이 있습니다."),
    ("d4 d5 c4",
     "White offers the c-pawn to draw Black’s d5 pawn away from the center. If Black declines, the c4 pawn keeps pressure on d5.",
     "백은 c폰을 내주고 흑의 d5 폰을 중앙에서 끌어내려 합니다. 흑이 잡지 않으면 c4 폰이 계속 d5를 압박합니다."),
    ("d4 d5 c4 e6",
     "Black reinforces d5. If White captures there, the e6 pawn can recapture and preserve a central foothold.",
     "흑은 e폰으로 d5를 보강합니다. 백이 d5에서 잡아도 e6 폰으로 되잡아 중앙의 거점을 유지할 수 있습니다."),
    ("d4 d5 c4 c6",
     "The c6 pawn reinforces d5 while leaving the c8 bishop’s diagonal through d7 and e6 clear.",
     "c6 폰으로 d5를 지킵니다. d7과 e6을 지나는 c8 비숍의 대각선은 열린 채로 남습니다."),
    ("d4 d5 c4 dxc4",
     "Black accepts the offered pawn, moving the d-pawn away from the center. White can open the f1 bishop’s diagonal with e3 or e4 to attack c4.",
     "흑은 d폰을 중앙에서 옮겨 백이 내준 c폰을 잡습니다. 백은 e3 또는 e4로 f1 비숍의 대각선을 열어 c4 폰을 노릴 수 있습니다."),
    ("d4 d5 c4 e6 Nc3",
     "The knight increases the pressure on d5 and supports a future e4 advance.",
     "나이트를 전개해 d5 폰을 한 번 더 공격합니다. 이 나이트는 백이 나중에 e4로 전진할 때도 폰을 지켜 줍니다."),
    ("d4 d5 c4 e6 Nc3 Nf6",
     "The knight adds another defender to d5 and contests e4, where White’s c3 knight could support a pawn advance.",
     "f6 나이트가 d5 폰의 수비를 보강합니다. 백 c3 나이트가 지원하는 중앙의 e4도 함께 견제합니다."),
    ("d4 Nf6",
     "The knight immediately controls e4. Black can choose a central pawn structure after seeing how White develops.",
     "나이트를 먼저 꺼내 e4를 통제합니다. 흑은 백의 전개를 본 뒤 중앙 폰을 어떻게 배치할지 정할 수 있습니다."),
    ("d4 Nf6 c4",
     "White increases control of d5 and gains queenside space. The b1 knight can now come to c3 behind the c-pawn.",
     "백은 d5 통제를 강화하며 퀸사이드 공간을 넓힙니다. 이제 b1 나이트를 c폰 뒤의 c3에 전개할 수 있습니다."),
    ("d4 Nf6 c4 e6",
     "Black opens the f8 bishop’s diagonal. If White plays Nc3, the bishop can go to b4 to pin that knight to the king.",
     "흑은 f8 비숍의 대각선을 엽니다. 백이 나이트를 c3에 전개하면 비숍을 b4로 보내 나이트를 킹에 핀으로 묶을 수 있습니다."),
    ("d4 Nf6 c4 e6 Nc3",
     "White develops a knight that supports e4 and adds pressure on d5. Black can challenge this knight with ...Bb4.",
     "백은 나이트를 전개해 e4 전진을 지원하고 d5를 더 강하게 통제합니다. 흑에게는 비숍을 b4로 보내 이 나이트를 견제하는 수가 있습니다."),
    ("d4 Nf6 c4 e6 Nc3 Bb4",
     "The bishop pins the c3 knight to the king on e1. The knight can no longer move to capture a piece on e4 while the pin lasts.",
     "b4 비숍이 c3 나이트를 e1 킹에 핀으로 묶습니다. 핀이 풀릴 때까지 나이트는 e4에 들어온 흑 기물을 잡으러 움직일 수 없습니다."),
    ("d4 Nf6 c4 g6",
     "Black prepares ...Bg7, aiming the bishop along the long diagonal toward White’s central d4 pawn.",
     "흑은 비숍을 g7에 전개할 준비를 합니다. 그곳에서 뻗는 긴 대각선이 백 중앙의 d4 폰을 향합니다."),
)


def _index_lessons() -> dict[tuple[str, str], tuple[str, str]]:
    notes = {}
    for path, english, korean in _LESSONS:
        board = chess.Board()
        *prefix, san = path.split()
        for previous in prefix:
            board.push_san(previous)
        move = board.parse_san(san)
        key = (board.epd(), move.uci())
        if key in notes:
            raise ValueError(f"Duplicate opening note at {path}")
        notes[key] = (english, korean)
    return notes


_NOTES = _index_lessons()


def opening_note(before: chess.Board, move: chess.Move) -> str | None:
    """Return the authored lesson for a played move in the current UI language."""
    note = _NOTES.get((before.epd(), move.uci()))
    if note is None:
        return None
    english, korean = note
    return korean if current_language() == "ko" else english
