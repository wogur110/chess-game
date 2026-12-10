"""Explain observable effects of a legal opening move without an engine."""

from __future__ import annotations

import chess

from .i18n import tr


def _square_names(squares: chess.SquareSet) -> str:
    names = [chess.square_name(square) for square in squares]
    if len(names) == 1:
        return names[0]
    return tr("{first} and {last}", first=", ".join(names[:-1]), last=names[-1])


def _action(before: chess.Board, move: chess.Move) -> str:
    src, dst = move.from_square, move.to_square
    dest = chess.square_name(dst)
    piece = before.piece_type_at(src)

    if before.is_castling(move):
        rank = chess.square_rank(src)
        rook_file = 5 if before.is_kingside_castling(move) else 3
        return tr("Castling brings the king to {king} and the rook to {rook}.",
                  king=dest, rook=chess.square_name(chess.square(rook_file, rank)))
    if move.promotion:
        wording = ("The pawn captures on {square} and promotes to a {piece}."
                   if before.is_capture(move) else "The pawn promotes to a {piece} on {square}.")
        return tr(wording, square=dest, piece=tr(chess.piece_name(move.promotion)))
    if before.is_en_passant(move):
        captured = chess.square(chess.square_file(dst), chess.square_rank(src))
        return tr("The pawn captures en passant, landing on {square} and removing the pawn on {victim}.",
                  square=dest, victim=chess.square_name(captured))
    if before.is_capture(move):
        return tr("This captures the opposing {piece} on {square}.",
                  piece=tr(chess.piece_name(before.piece_type_at(dst))), square=dest)
    if piece == chess.PAWN and chess.BB_SQUARES[dst] & chess.BB_CENTER:
        return tr("The pawn occupies {square} in the center.", square=dest)
    home_rank = 0 if before.turn == chess.WHITE else 7
    if (piece in (chess.KNIGHT, chess.BISHOP)
            and chess.square_rank(src) == home_rank and chess.square_rank(dst) != home_rank):
        wording = ("The knight develops from the back rank to {square}." if piece == chess.KNIGHT
                   else "The bishop develops from the back rank to {square}.")
        return tr(wording, square=dest)
    return ""


def _effect(before: chess.Board, after: chess.Board, move: chess.Move) -> str:
    src, dst = move.from_square, move.to_square
    mover = before.turn
    if after.is_check():
        if after.is_checkmate():
            return tr("This is checkmate. The king has no legal way out of check.")
        checkers = after.checkers()
        if len(checkers) == 2:
            return tr("Two pieces give check at once. The king must move.")
        checker = next(iter(checkers))
        return tr("The {piece} on {square} gives check. The opponent must answer it.",
                  piece=tr(chess.piece_name(after.piece_type_at(checker))),
                  square=chess.square_name(checker))
    if before.is_check():
        return tr("This answers the check on the king.")
    if before.is_castling(move):
        return ""

    dest = chess.square_name(dst)
    piece = before.piece_type_at(src)
    moved_kind = move.promotion or piece
    # Limit attacks by an absolutely pinned mover to its pinning line.
    attacks = after.attacks(dst) & after.pin(mover, dst)
    gained = attacks - (before.attacks(src) & before.pin(mover, src))
    enemy_targets = attacks & after.occupied_co[after.turn]
    for target in enemy_targets:
        if (not before.is_pinned(after.turn, target) and after.is_pinned(after.turn, target)
                and dst in after.pin(after.turn, target)):
            return tr("The {piece} on {square} is pinned to its king and cannot leave that line.",
                      piece=tr(chess.piece_name(after.piece_type_at(target))),
                      square=chess.square_name(target))

    piece_targets = enemy_targets - after.pawns
    if len(piece_targets) >= 2 and gained & piece_targets:
        return tr("The {piece} on {square} attacks several pieces at once ({targets}).",
                  piece=tr(chess.piece_name(moved_kind)), square=dest,
                  targets=_square_names(piece_targets))
    # Prefer newly attacked pieces over incidental pawn contacts.
    for kind in (chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT, chess.PAWN):
        targets = gained & after.pieces(kind, after.turn)
        if targets:
            return tr("The {attacker} on {dest} attacks the {piece} on {target}.",
                      dest=dest, attacker=tr(chess.piece_name(moved_kind)),
                      piece=tr(chess.piece_name(kind)), target=chess.square_name(next(iter(targets))))

    if piece == chess.KING and before.has_castling_rights(mover):
        return tr("Moving the king gives up the right to castle for the rest of the game.")
    if piece == chess.ROOK:
        if (before.has_kingside_castling_rights(mover)
                and not after.has_kingside_castling_rights(mover)):
            return tr("Moving this rook gives up the right to castle on the kingside.")
        if (before.has_queenside_castling_rights(mover)
                and not after.has_queenside_castling_rights(mover)):
            return tr("Moving this rook gives up the right to castle on the queenside.")
    if not after.is_attacked_by(after.turn, dst):
        for attacker in before.attackers(after.turn, src):
            if src in before.pin(after.turn, attacker):
                return tr("The {piece} leaves {origin}, escaping the attack from {attacker}.",
                          piece=tr(chess.piece_name(piece)), origin=chess.square_name(src),
                          attacker=chess.square_name(attacker))

    if piece == chess.PAWN:
        for bishop in before.attackers(mover, src) & after.pieces(chess.BISHOP, mover):
            if src in after.attacks(bishop) & after.pin(mover, bishop):
                return tr("Vacating {origin} opens a diagonal for the bishop on {bishop}.",
                          origin=chess.square_name(src), bishop=chess.square_name(bishop))
    center = gained & chess.BB_CENTER
    if center:
        return tr("From {square}, the piece now covers {center} in the center.",
                  square=dest, center=_square_names(center))
    if moved_kind == chess.ROOK:
        file = chess.square_file(dst)
        pawns_on_file = after.pawns & chess.BB_FILES[file]
        if not pawns_on_file:
            return tr("On the {file}-file, the rook has no pawns of either color in its way.",
                      file=chess.FILE_NAMES[file])
        if not pawns_on_file & after.occupied_co[mover]:
            return tr("The rook sits on the half-open {file}-file, with no friendly pawn on it.",
                      file=chess.FILE_NAMES[file])
    supported = gained & after.occupied_co[mover] & ~after.kings
    if supported:
        target = next(iter(supported))
        return tr("From {square}, the piece now supports the friendly {piece} on {target}.",
                  square=dest, piece=tr(chess.piece_name(after.piece_type_at(target))),
                  target=chess.square_name(target))
    if moved_kind == chess.PAWN and attacks:
        return tr("From {square}, the pawn covers {targets}.", square=dest, targets=_square_names(attacks))
    return ""


def describe_move(before: chess.Board, move: chess.Move) -> str:
    """Return localized commentary for a legal standard-chess move, leaving before intact."""
    after = before.copy(stack=False)
    after.push(move)
    action = _action(before, move)
    effect = _effect(before, after, move)
    if action or effect:
        return " ".join(part for part in (action, effect) if part)
    return tr("The {piece} moves from {origin} to {square}.",
              piece=tr(chess.piece_name(before.piece_type_at(move.from_square))),
              origin=chess.square_name(move.from_square), square=chess.square_name(move.to_square))
