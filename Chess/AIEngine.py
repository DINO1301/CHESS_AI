import os
import atexit
import random
import chess.engine

STOCKFISH_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "stockfish", "stockfish.exe"
)

# Easy / Medium / Hard — thời gian suy nghĩ + Skill Level Stockfish
DIFFICULTY_SETTINGS = {
    "easy": {"time": 0.05, "skill": 2, "depth": 4},
    "medium": {"time": 0.3, "skill": 10, "depth": None},
    "hard": {"time": 1.0, "skill": 20, "depth": None},
}

_current_difficulty = "medium"
_engine = None
_configured_skill = None


def setDifficulty(level):
    """Đặt độ khó: 'easy' | 'medium' | 'hard'."""
    global _current_difficulty, _configured_skill
    if level in DIFFICULTY_SETTINGS:
        _current_difficulty = level
        _configured_skill = None  # cấu hình lại Skill Level lần play tới


def getDifficulty():
    return _current_difficulty


def _getEngine():
    global _engine, _configured_skill
    if _engine is None:
        _engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)
        _configured_skill = None
    settings = DIFFICULTY_SETTINGS.get(_current_difficulty, DIFFICULTY_SETTINGS["medium"])
    skill = settings["skill"]
    if _configured_skill != skill:
        try:
            _engine.configure({"Skill Level": skill})
        except chess.engine.EngineError:
            pass
        _configured_skill = skill
    return _engine


def closeEngine():
    global _engine, _configured_skill
    if _engine is not None:
        _engine.quit()
        _engine = None
        _configured_skill = None


atexit.register(closeEngine)


def boardToFEN(gs):
    rows = []
    for r in range(8):
        rowStr = ""
        empty = 0
        for c in range(8):
            piece = gs.board[r][c]
            if piece == "--":
                empty += 1
            else:
                if empty:
                    rowStr += str(empty)
                    empty = 0
                rowStr += piece[1].upper() if piece[0] == "w" else piece[1].lower()
        if empty:
            rowStr += str(empty)
        rows.append(rowStr)

    activeColor = "w" if gs.whiteToMove else "b"

    cr = gs.currentCastlingRight
    castling = ""
    if cr.wks:
        castling += "K"
    if cr.wqs:
        castling += "Q"
    if cr.bks:
        castling += "k"
    if cr.bqs:
        castling += "q"
    if not castling:
        castling = "-"

    enPassant = "-"
    if gs.enpassantPossilbe:
        r, c = gs.enpassantPossilbe
        enPassant = chr(ord("a") + c) + str(8 - r)

    fullmove = 1 + len(gs.moveLog) // 2
    return "{} {} {} {} {} {}".format(
        "/".join(rows), activeColor, castling, enPassant, gs.halfmoveClock, fullmove
    )


def findBestMove(gs, validMoves):
    if not validMoves:
        return None

    # Easy: đôi khi đi ngẫu nhiên để dễ thắng hơn
    if _current_difficulty == "easy" and random.random() < 0.25:
        return findRandomMove(validMoves)

    fen = boardToFEN(gs)
    try:
        board = chess.Board(fen)
    except ValueError:
        parts = fen.split(" ")
        parts[3] = "-"
        board = chess.Board(" ".join(parts))

    settings = DIFFICULTY_SETTINGS.get(_current_difficulty, DIFFICULTY_SETTINGS["medium"])
    if settings.get("depth"):
        limit = chess.engine.Limit(depth=settings["depth"])
    else:
        limit = chess.engine.Limit(time=settings["time"])

    result = _getEngine().play(board, limit)
    if result.move is None:
        return None

    uci = result.move.uci()
    startRow, startCol = 8 - int(uci[1]), ord(uci[0]) - ord("a")
    endRow, endCol = 8 - int(uci[3]), ord(uci[2]) - ord("a")
    promo = uci[4].upper() if len(uci) > 4 else "Q"

    for move in validMoves:
        if (
            move.startRow == startRow
            and move.startCol == startCol
            and move.endRow == endRow
            and move.endCol == endCol
        ):
            if move.isPawnPromotion:
                move.promotionChoice = promo if promo in ("Q", "R", "B", "N") else "Q"
            return move
    return None


def findRandomMove(validMoves):
    return validMoves[random.randint(0, len(validMoves) - 1)]
