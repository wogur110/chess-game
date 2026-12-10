"""Lightweight UI translation: English source strings -> selected language.

Usage:  from .i18n import tr
        label.setText(tr("Analyze game"))
        status.setText(tr("Saved to {path}", path=path))

The English string is the lookup key (and the fallback), so untranslated or
brand-new strings degrade gracefully to English. The language is chosen once
at startup (main.py reads the "language" QSettings key before any window is
built); switching in the Options menu takes effect on the next launch.
"""

from __future__ import annotations

LANGUAGES = {"en": "English", "ko": "한국어"}

_current = "en"


def set_language(code: str):
    global _current
    _current = code if code in LANGUAGES else "en"


def current_language() -> str:
    return _current


def tr(text: str, /, **kwargs) -> str:
    translated = TRANSLATIONS.get(_current, {}).get(text, text)
    return translated.format(**kwargs) if kwargs else translated


TRANSLATIONS: dict[str, dict[str, str]] = {"ko": {
    # ---- shared ----
    "White": "백",
    "Black": "흑",
    "Human": "사람",

    # ---- game controller: status line ----
    "Reviewing — position after move {view} of {total}":
        "복기 중 — {total}수 중 {view}수 이후 포지션",
    "Coach — that looks like a {label}. Take back or keep it?":
        "코치 — {label}(으)로 보입니다. 무를까요, 그대로 둘까요?",
    "{turn} to move — AI paused": "{turn} 차례 — AI 일시정지됨",
    "{turn} to move — Stockfish is thinking…": "{turn} 차례 — Stockfish가 생각 중…",
    "{turn} to move — your turn": "{turn} 차례 — 당신의 차례입니다",
    "Checkmate": "체크메이트",
    "Stalemate": "스테일메이트",
    "Insufficient material": "기물 부족",
    "Fifty-move rule": "50수 규칙",
    "Threefold repetition": "3회 동형반복",
    "75-move rule": "75수 규칙",
    "Fivefold repetition": "5회 동형반복",
    "Draw — {reason} ({result})": "무승부 — {reason} ({result})",
    "{reason} — {winner} wins ({result})": "{reason} — {winner} 승리 ({result})",

    # ---- move-quality labels ----
    "Brilliant": "브릴리언트",
    "Great": "훌륭한 수",
    "Best": "최선",
    "Book": "북 무브",
    "Good": "좋은 수",
    "Inaccuracy": "부정확",
    "Miss": "놓침",
    "Mistake": "실수",
    "Blunder": "블런더",

    # ---- difficulty labels ----
    "Beginner · ~800": "입문 · ~800",
    "Casual · 1320": "캐주얼 · 1320",
    "Club · 1500": "클럽 · 1500",
    "Club+ · 1700": "클럽+ · 1700",
    "Strong · 1900": "강함 · 1900",
    "Expert · 2100": "전문가 · 2100",
    "Master · 2300": "마스터 · 2300",
    "IM · 2500": "IM · 2500",
    "GM · 2800": "GM · 2800",
    "Maximum · 3200+": "최대 · 3200+",

    # ---- sidebar ----
    "White to move": "백 차례",
    "Win probability": "승률",
    "Game review": "게임 리뷰",
    "Players": "플레이어",
    "AI difficulty": "AI 난이도",
    "AI suggestions": "AI 추천 수",
    "Moves": "기보",
    "Eval: {text}": "평가: {text}",
    "Analyze game": "게임 분석",
    "Analyzing… {done}/{total}": "분석 중… {done}/{total}",
    "Evaluate every move so accuracy and ?!/?/?? annotations are complete":
        "모든 수를 평가해 정확도와 ?!/?/?? 주석을 완성합니다",
    "Coach": "코치",
    "Warn immediately when your move throws away 10%+ win chance,\n"
    "holding the AI reply so you can take the move back and retry":
        "승률을 10% 이상 잃는 수를 두면 즉시 경고하고,\n"
        "AI 응수를 보류해 무르고 다시 시도할 수 있게 합니다",
    "Threats": "위협",
    "Show what the opponent is threatening (red arrows) and your\n"
    "hanging pieces (red rings). Tip: hold T to peek instead — first\n"
    "find the threats yourself, then check":
        "상대가 노리는 수(빨간 화살표)와 잡힐 위기의 내 기물(빨간 원)을\n"
        "표시합니다. 팁: 항상 켜는 대신 T 키를 눌러 잠깐 확인하세요 —\n"
        "먼저 스스로 위협을 찾은 뒤 검산하는 습관이 좋습니다",
    "Arrows": "화살표",
    "⚪ White": "⚪ 백",
    "⚫ Black": "⚫ 흑",
    "AI · Stockfish": "AI · Stockfish",
    "No AI players — set White or Black to AI.":
        "AI 플레이어가 없습니다 — 백 또는 흑을 AI로 설정하세요.",
    "⚪ White AI": "⚪ 백 AI",
    "⚫ Black AI": "⚫ 흑 AI",
    "{name} — Level {value} · {label}": "{name} — 레벨 {value} · {label}",
    "Go to start (Home)": "처음으로 (Home)",
    "Back (←)": "뒤로 (←)",
    "Forward (→)": "앞으로 (→)",
    "Go to end (End)": "끝으로 (End)",
    "⏸ Pause AI": "⏸ AI 일시정지",
    "▶ Resume AI": "▶ AI 재개",
    "Pause / resume AI vs AI play": "AI 대 AI 대국 일시정지/재개",
    "New game": "새 게임",
    "↩ Undo": "↩ 무르기",
    "Save…": "저장…",
    "Load…": "불러오기…",
    "Flip board": "보드 뒤집기",
    "⟲ Replay from here": "⟲ 여기서 다시 두기",
    "Rewind to just before this mistake and play the position out "
    "against the engine — the current game is backed up first":
        "이 실수 직전으로 되감아 엔진을 상대로 다시 둡니다 — "
        "현재 게임은 먼저 백업됩니다",
    "best was {alt}": "최선은 {alt}",
    "Accuracy: — (analyze the game for a full report)":
        "정확도: — (전체 리포트는 게임 분석을 실행하세요)",
    "Accuracy:  ⚪ {white}   ⚫ {black}": "정확도:  ⚪ {white}   ⚫ {black}",
    "Win probability over the game — click to jump to a move":
        "게임 전체의 승률 그래프 — 클릭하면 해당 수로 이동합니다",
    "Play or analyze a game": "게임을 두거나 분석하세요",
    "Analyzing position…": "포지션 분석 중…",
    "win {p}%": "승률 {p}%",

    # ---- main window ----
    "&File": "파일(&F)",
    "&New game": "새 게임(&N)",
    "&Save game…": "게임 저장(&S)…",
    "&Open game…": "게임 열기(&O)…",
    "E&xit": "종료(&X)",
    "&Options": "옵션(&O)",
    "Language / 언어": "Language / 언어",
    "Sound": "소리",
    "Sound on": "소리 켜기",
    "Volume {percent}%": "음량 {percent}%",
    "♟  Play": "♟  대국",
    "📖  Opening Study": "📖  오프닝 학습",
    "🧩  Tactics": "🧩  전술",
    "🧩  Tactics ({due} due)": "🧩  전술 ({due} 복습)",
    "↩ Take back": "↩ 무르기",
    "Show why": "이유 보기",
    "Keep move": "그대로 두기",
    "{label} {symbol} — your win chance fell {before}% → {after}%.":
        "{label} {symbol} — 승률이 {before}% → {after}%로 떨어졌습니다.",
    "Best was {san}.": "최선은 {san}였습니다.",
    "Punished by: {line}": "응징 수순: {line}",
    "Start a new game? The current game will be discarded "
    "unless you have saved it.":
        "새 게임을 시작할까요? 저장하지 않은 현재 게임은 사라집니다.",
    "Save game": "게임 저장",
    "Open game": "게임 열기",
    "PGN files (*.pgn);;All files (*)": "PGN 파일 (*.pgn);;모든 파일 (*)",
    "Could not save the game:\n{error}": "게임을 저장할 수 없습니다:\n{error}",
    "Could not load the game:\n{error}": "게임을 불러올 수 없습니다:\n{error}",
    "Saved to {path}": "{path}에 저장했습니다",
    "Loaded {name} — {count} moves. Use ◀ ▶ to replay.":
        "{name} 불러옴 — {count}수. ◀ ▶로 재생하세요.",
    "Continuing from the opening — good luck!":
        "오프닝에서 이어서 대국합니다 — 행운을 빕니다!",
    "Could not back up the current game. Replay anyway? "
    "The rest of the line will be discarded.":
        "현재 게임을 백업할 수 없습니다. 그래도 다시 둘까요? "
        "이후 수순은 사라집니다.",
    "Replaying from before {san} — find a better move!{note}":
        "{san} 직전부터 다시 둡니다 — 더 나은 수를 찾아보세요!{note}",
    " (game backed up to {name})": " (게임을 {name}에 백업했습니다)",
    "Added {added} puzzle(s) from this game's mistakes — "
    "retrain them in the Tactics tab":
        "이 게임의 실수에서 퍼즐 {added}개를 추가했습니다 — "
        "전술 탭에서 다시 훈련하세요",

    # ---- opening replay ----
    "Example replay": "예시 수순 재생",
    "Return to opening study": "오프닝 학습으로 돌아가기",
    "Compare moves here": "여기서 후보 수 비교",
    "Select a move to see its position": "수를 누르면 해당 포지션으로 이동합니다",
    "Previous move": "이전 수",
    "Next move": "다음 수",

    # ---- board widget ----
    "Promotion": "프로모션",
    "Promote to:": "승격할 기물:",

    # ---- opening tab ----
    "Out of book — no known moves": "북 범위 밖 — 알려진 수 없음",
    "book line": "북 라인",
    "no data": "자료 없음",
    "Search openings…  (e.g. Sicilian)": "오프닝 검색…  (예: Sicilian)",
    "OPENINGS": "오프닝",
    "MOVE EXPLANATION": "수 해설",
    "Show full explanation": "전체 해설 보기",
    "Read the full note and see the engine continuation": "자세한 해설과 엔진의 예시 수순을 봅니다",
    "Stockfish example · {line}": "Stockfish 예시 수순 · {line}",
    "Replay this line on the board": "보드에서 이 수순을 재생합니다",
    "Stockfish example": "Stockfish 예시 수순",
    "Example from the explanation": "해설 속 수순",
    "Compare moves": "후보 수 비교",
    "Compare two legal moves from the current board": "현재 보드에서 둘 수 있는 두 수를 비교합니다",
    "AI-written note. {engine} calculated the example at depth {depth} "
    "and evaluated the position after the move at {score} for White. "
    "This move appeared {games} times in master play.":
        "AI가 작성한 해설입니다. 예시 수순은 {engine}의 깊이 {depth} 분석 결과이며, "
        "이 수를 둔 직후의 평가는 백 기준 {score}입니다. 마스터 기보에 {games}회 등장했습니다.",
    "Choose a played move": "해설을 읽을 수를 고르세요",
    "Explanations appear as moves are played.": "한 수 두면 여기에 해설이 표시됩니다.",
    "Starting position": "시작 포지션",
    "Unnamed position": "이름 없는 포지션",
    "  ·  out of book": "  ·  북 범위 밖",
    "MASTERS RESULTS  ·  W / D / B": "마스터 전적  ·  백 / 무 / 흑",
    "White wins / draws / Black wins": "백 승 / 무승부 / 흑 승",
    "{total} master games from this position":
        "이 포지션에서 마스터 게임 {total}판",
    "No master-game statistics here": "이 포지션의 마스터 게임 통계 없음",
    "BOOK MOVES": "북 무브",
    "Line start": "라인 처음",
    "Next line move (→)": "라인 다음 수 (→)",
    "Line end": "라인 끝",
    "↩ Back": "↩ 무르기",
    "Take back the last move": "마지막 수를 무릅니다",
    "Drill as": "드릴 진영",
    "Start drill": "드릴 시작",
    "Stop drill": "드릴 중지",
    "Pick an opening on the left, or just move pieces.":
        "왼쪽에서 오프닝을 고르거나 자유롭게 기물을 움직여 보세요.",
    "Reset board": "보드 초기화",
    "Continue vs AI →": "AI와 이어서 →",
    "Take this position into the Play tab and finish the game "
    "against Stockfish":
        "이 포지션을 대국 탭으로 가져가 Stockfish를 상대로 게임을 끝냅니다",
    "Opening data not found": "오프닝 데이터를 찾을 수 없음",
    "app/data/openings.json.gz is missing — run tools/build_opening_data.py.":
        "app/data/openings.json.gz가 없습니다 — "
        "tools/build_opening_data.py를 실행하세요.",
    "Demo: {name} — step through with ▶, or start a drill.":
        "데모: {name} — ▶로 한 수씩 재생하거나 드릴을 시작하세요.",
    "Drill: {name} — you play {side}, exactly along the line.":
        "드릴: {name} — {side}을(를) 잡고 라인을 그대로 둡니다.",
    "Drill: you play {side}. Any book move counts; the opponent "
    "follows master-game popularity.":
        "드릴: {side}을(를) 잡습니다. 어떤 북 무브든 정답이며, "
        "상대는 마스터 게임 빈도를 따릅니다.",
    "Drill stopped — free exploration.": "드릴 중지 — 자유 탐색 모드.",
    "✗ {san} is not the line move — the arrow shows it (misses: {misses}).":
        "✗ {san}은(는) 라인의 수가 아닙니다 — 화살표를 확인하세요 "
        "(실패: {misses}).",
    "✗ {san} is not a book move here — try one of the arrows "
    "(misses: {misses}).":
        "✗ {san}은(는) 여기서 북 무브가 아닙니다 — 화살표 중 하나를 "
        "시도하세요 (실패: {misses}).",
    "✓ Book move!": "✓ 북 무브!",
    "✓ Book move!  (misses so far: {misses})":
        "✓ 북 무브!  (지금까지 실패: {misses})",
    "★ Line complete after {ply} plies — {name}, misses: {misses}. "
    "Continue against the AI to finish the game!":
        "★ {ply}수 만에 라인 완주 — {name}, 실패 {misses}회. "
        "AI와 이어서 게임을 끝내 보세요!",
    "Board reset — pick an opening or explore freely.":
        "보드 초기화 — 오프닝을 고르거나 자유롭게 탐색하세요.",

    "Compare candidate moves": "후보 수 비교",
    "{side} to move · move {number}": "{number}수째 · {side} 차례",
    "Candidate A": "후보 A",
    "Candidate B": "후보 B",
    "Close comparison": "비교 닫기",
    "Stockfish · evaluation for White {score}": "Stockfish · 백 기준 평가 {score}",
    "Game result · {result}": "대국 결과 · {result}",
    "Analyzing with Stockfish…": "Stockfish 분석 중…",
    "Stockfish analysis unavailable": "Stockfish 분석을 사용할 수 없습니다",

    # ---- tactics tab ----
    "MY MISTAKES": "내 실수",
    "Review due": "복습하기",
    "Review due ({due})": "복습하기 ({due})",
    "Work through every puzzle scheduled for today, oldest first "
    "(spaced repetition: clean solves come back later, fails tomorrow)":
        "오늘 예정된 퍼즐을 오래된 것부터 차례로 풉니다 "
        "(간격 반복: 깔끔하게 풀면 더 나중에, 실패하면 내일 다시)",
    "Pick a puzzle on the left.": "왼쪽에서 퍼즐을 고르세요.",
    "No puzzles yet.": "아직 퍼즐이 없습니다.",
    "Play a game and run “Analyze game” — every mistake with a "
    "clear best answer becomes a puzzle here, so you retrain on "
    "exactly the positions you misplayed.":
        "게임을 두고 “게임 분석”을 실행하세요 — 명확한 정답이 있는 실수가 "
        "모두 퍼즐이 되어, 실제로 틀렸던 바로 그 포지션을 다시 훈련할 수 "
        "있습니다.",
    "Hint": "힌트",
    "Show the next move of the solution "
    "(the attempt no longer counts as clean)":
        "정답의 다음 수를 보여줍니다 "
        "(이번 시도는 첫 시도 성공으로 인정되지 않습니다)",
    "Show solution": "정답 보기",
    "Next puzzle →": "다음 퍼즐 →",
    "Next due ({left} left) →": "다음 복습 ({left}개 남음) →",
    "Finish session →": "세션 마치기 →",
    "Remove this puzzle": "이 퍼즐 삭제",
    "{side} to move — find the best move.": "{side} 차례 — 최선의 수를 찾으세요.",
    "{label} {symbol} from your game {white} vs {black} ({date}), "
    "move {move_no} — you played {played}.":
        "{white} vs {black} ({date}) 게임의 {label} {symbol}, "
        "{move_no}수째 — 당신은 {played}를 두었습니다.",
    "✓ Correct — the reply is coming…": "✓ 정답 — 상대 응수가 나옵니다…",
    "Your move — continue the line.": "당신 차례 — 수순을 이어가세요.",
    "✗ {san} isn’t it — try again.": "✗ {san}이(가) 아닙니다 — 다시 시도하세요.",
    "★ Solved — first try!": "★ 해결 — 첫 시도 성공!",
    "★ Solved (wrong tries: {wrong}).": "★ 해결 (오답 {wrong}회).",
    "★ Solved (wrong tries: {wrong}, hint used).":
        "★ 해결 (오답 {wrong}회, 힌트 사용).",
    "Solution: {line}": "정답: {line}",
    "Solution revealed — counted as a fail; it will come back tomorrow.":
        "정답 공개 — 실패로 기록되며 내일 다시 나옵니다.",
    "Deck clear — nothing due. Analyze more games to add puzzles.":
        "덱 클리어 — 복습할 퍼즐이 없습니다. 게임을 더 분석해 퍼즐을 "
        "추가하세요.",
    "★ Review done — {clean}/{total} clean. Failed cards come back "
    "tomorrow; clean ones moved up a box.":
        "★ 복습 완료 — {clean}/{total} 첫 시도 성공. 실패한 카드는 내일 "
        "다시, 성공한 카드는 다음 박스로 올라갑니다.",
    "· due now": "· 지금 복습",
    "· next {due}": "· 다음 {due}",
    "{mover} move {move_no}": "{mover} {move_no}수째",
    "{total} puzzle(s) · {solved} solved · {due} due for review":
        "퍼즐 {total}개 · 해결 {solved} · 복습 대기 {due}",
    "Boxes ({days} days): {counts}": "박스 ({days}일): {counts}",
    "Leitner boxes: how many puzzles sit at each review interval — "
    "the further right, the better you know them":
        "라이트너 박스: 각 복습 간격에 있는 퍼즐 수 — 오른쪽일수록 "
        "잘 아는 문제입니다",

    # ---- puzzle rush / themed practice ----
    "PUZZLE RUSH": "퍼즐 러시",
    "All themes": "모든 테마",
    "Mate in 1": "1수 메이트",
    "Mate in 2": "2수 메이트",
    "Back-rank mate": "백랭크 메이트",
    "Fork": "포크",
    "Pin": "핀",
    "Skewer": "스큐어",
    "Discovered attack": "디스커버드 어택",
    "Hanging piece": "매달린 기물",
    "Deflection": "디플렉션",
    "Sacrifice": "희생",
    "Start rush": "러시 시작",
    "Practice": "테마 연습",
    "Stop rush": "러시 중지",
    "3 strikes or 3 minutes — puzzles get harder as you solve. "
    "A wrong move fails the puzzle.":
        "3스트라이크 또는 3분 — 풀수록 어려워집니다. "
        "오답을 두면 그 퍼즐은 실패입니다.",
    "Practice the selected theme untimed, in random order.":
        "선택한 테마를 시간 제한 없이 무작위 순서로 연습합니다.",
    "Best: {best}": "최고 기록: {best}",
    "⏱ {time} · Score {score} · ✗ {strikes}/3":
        "⏱ {time} · 점수 {score} · ✗ {strikes}/3",
    "Solved! Next…": "정답! 다음 문제…",
    "✗ Wrong — the answer was {line}.": "✗ 오답 — 정답은 {line}였습니다.",
    "Rush over — score {score} (best {best}).":
        "러시 종료 — 점수 {score} (최고 기록 {best}).",
    "No more puzzles in this theme — pick another.":
        "이 테마의 퍼즐을 모두 풀었습니다 — 다른 테마를 골라 보세요.",
    "Rating {rating}": "레이팅 {rating}",
    "Rating {rating} · {themes}": "레이팅 {rating} · {themes}",
    "Puzzle pack not found — run tools/build_puzzle_pack.py.":
        "퍼즐 팩이 없습니다 — tools/build_puzzle_pack.py를 실행하세요.",

    # ---- puzzle rating ----
    "Puzzle rating: — (solve rush or practice puzzles)":
        "퍼즐 레이팅: — (러시나 테마 연습을 풀어보세요)",
    "Puzzle rating: ~{rating} (provisional, {n} attempts)":
        "퍼즐 레이팅: ~{rating} (예비 추정, {n}회 풀이)",
    "Puzzle rating: {rating} ({n} attempts)":
        "퍼즐 레이팅: {rating} ({n}회 풀이)",
    "Elo estimate from your rush and practice results — a clean "
    "solve counts as a win, any wrong move or hint as a loss.":
        "러시·테마 연습 결과로 계산한 Elo 추정치 — 깔끔하게 풀면 승리,\n"
        "오답이나 힌트 사용은 패배로 계산합니다.",

    # ---- suggestions toggle ----
    "Suggestions": "추천 수",
    "Show the engine's top moves (arrows on the board and the "
    "list below). Off by default so you can play a normal game.":
        "엔진의 추천 수를 표시합니다 (보드 화살표 + 아래 목록).\n"
        "일반적인 대국을 위해 기본값은 꺼짐입니다.",
    "Suggestions hidden — enable to see the engine's moves":
        "추천 수 숨김 — 켜면 엔진의 수를 볼 수 있습니다",

    # ---- game library & insights ----
    "🗂  Library": "🗂  라이브러리",
    "GAMES": "게임 목록",
    "TRAINING INSIGHTS": "훈련 인사이트",
    "Open in Play tab": "대국 탭에서 열기",
    "Delete": "삭제",
    "Delete this game from the library?":
        "이 게임을 라이브러리에서 삭제할까요?",
    "Game saved to the library ({name})":
        "게임을 라이브러리에 저장했습니다 ({name})",
    "{n} archived game(s)": "보관된 게임 {n}판",
    "{n} plies": "{n}수",
    "No games yet — finished games are saved here automatically.":
        "아직 게임이 없습니다 — 게임이 끝나면 자동으로 이곳에 저장됩니다.",
    "No insights yet — play and analyze games; your recurring "
    "mistake patterns will show up here.":
        "아직 인사이트가 없습니다 — 게임을 두고 분석하면 반복되는 실수 "
        "패턴이 여기에 나타납니다.",
    "{total} analyzed mistakes — {categories}":
        "분석된 실수 {total}개 — {categories}",
    "Most common pattern: {tag} ({count}×), mostly in the {phase}.":
        "가장 잦은 패턴: {tag} ({count}회), 주로 {phase}에서.",
    "By phase:": "단계별:",
    "By pattern:": "패턴별:",
    "Opening": "오프닝",
    "Middlegame": "미들게임",
    "Endgame": "엔드게임",
    "Hung a piece": "기물을 공짜로 내줌",
    "Allowed a mate": "메이트를 허용함",
    "Missed a mate": "메이트를 놓침",
    "Missed a free capture": "공짜 기물을 안 잡음",
    "Missed a fork": "포크를 놓침",
    "Other": "기타",

    # ---- position-based move commentary ----
    "pawn": "폰",
    "knight": "나이트",
    "bishop": "비숍",
    "rook": "룩",
    "queen": "퀸",
    "king": "킹",
    "{first} and {last}": "{first}, {last}",
    "Castling brings the king to {king} and the rook to {rook}.":
        "캐슬링으로 킹은 {king} 칸에, 룩은 {rook} 칸에 자리 잡습니다.",
    "The pawn captures on {square} and promotes to a {piece}.":
        "폰이 {square} 칸에서 상대 기물을 잡으며 승격합니다. 새 기물은 {piece}입니다.",
    "The pawn promotes to a {piece} on {square}.":
        "폰이 마지막 줄의 {square} 칸에서 승격합니다. 새 기물은 {piece}입니다.",
    "The pawn captures en passant, landing on {square} and removing the pawn on {victim}.":
        "내 폰이 {square} 칸으로 비스듬히 전진하면서 {victim} 칸의 상대 폰을 앙파상으로 잡습니다.",
    "This captures the opposing {piece} on {square}.":
        "잡힌 기물은 {square} 칸에 있던 상대 {piece}입니다.",
    "The pawn occupies {square} in the center.":
        "폰이 중앙의 {square} 칸을 차지합니다.",
    "The knight develops from the back rank to {square}.":
        "나이트를 맨 뒷줄에서 {square} 칸으로 전개합니다.",
    "The bishop develops from the back rank to {square}.":
        "비숍을 맨 뒷줄에서 {square} 칸으로 전개합니다.",
    "This is checkmate. The king has no legal way out of check.":
        "체크메이트입니다. 상대는 어떤 수로도 체크에서 벗어날 수 없습니다.",
    "Two pieces give check at once. The king must move.":
        "두 기물이 동시에 체크를 겁니다. 상대는 킹을 움직여야 합니다.",
    "The {piece} on {square} gives check. The opponent must answer it.":
        "{square} 칸의 {piece} 때문에 체크입니다. 상대는 먼저 체크를 해소해야 합니다.",
    "This answers the check on the king.":
        "이 수로 내 킹에 걸린 체크를 해소합니다.",
    "The {piece} on {square} is pinned to its king and cannot leave that line.":
        "{square} 칸의 상대 {piece}에 핀이 걸립니다. 뒤에 킹이 있어서 그 선을 벗어날 수 없습니다.",
    "The {piece} on {square} attacks several pieces at once ({targets}).":
        "{square} 칸의 {piece} 하나로 여러 상대 기물을 동시에 공격합니다({targets}).",
    "The {attacker} on {dest} attacks the {piece} on {target}.":
        "{dest} {attacker}의 표적은 {target} 칸의 상대 {piece}입니다.",
    "Moving the king gives up the right to castle for the rest of the game.":
        "킹을 움직였으므로 이번 대국에서는 더 이상 캐슬링할 수 없습니다.",
    "Moving this rook gives up the right to castle on the kingside.":
        "이 룩을 움직였으므로 이번 대국에서는 킹사이드 캐슬링을 할 수 없습니다.",
    "Moving this rook gives up the right to castle on the queenside.":
        "이 룩을 움직였으므로 이번 대국에서는 퀸사이드 캐슬링을 할 수 없습니다.",
    "The {piece} leaves {origin}, escaping the attack from {attacker}.":
        "{origin} 칸을 떠나 {attacker} 쪽에서 오는 공격을 피합니다.",
    "Vacating {origin} opens a diagonal for the bishop on {bishop}.":
        "{origin} 칸을 비워 {bishop} 비숍이 나갈 대각선을 엽니다.",
    "From {square}, the piece now covers {center} in the center.":
        "이제 {square} 칸에서 중앙의 {center} 칸을 제어합니다.",
    "On the {file}-file, the rook has no pawns of either color in its way.":
        "룩이 놓인 {file} 파일에는 양쪽 모두 폰이 없습니다.",
    "The rook sits on the half-open {file}-file, with no friendly pawn on it.":
        "룩이 놓인 {file} 파일에는 내 폰이 없고 상대 폰만 남아 있습니다.",
    "From {square}, the piece now supports the friendly {piece} on {target}.":
        "이제 {square} 칸에서 {target} 칸의 아군 {piece}에 수비를 보탭니다.",
    "From {square}, the pawn covers {targets}.":
        "이제 {square} 폰이 {targets} 칸을 제어합니다.",
    "The {piece} moves from {origin} to {square}.":
        "{piece}의 위치가 {origin} 칸에서 {square} 칸으로 바뀝니다.",
}}
