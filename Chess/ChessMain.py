import os
import sys
import pygame
import ChessEngine
import AIEngine
import Config
import Button
from Config import Theme

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

WIDTH = Config.Config.WIDTH
HEIGHT = Config.Config.HEIGHT
MOVE_LOG_W = Config.Config.MOVE_LOG_W
MOVE_LOG_H = Config.Config.MOVE_LOG_H
DIMENSION = Config.Config.DIMENSION
SQ_SIZE = Config.Config.SQ_SIZE
MAX_FPS = Config.Config.MAX_FPS
IMAGES = {}
TIME_WHILE_END = 2
DRAG_THRESHOLD = 10
colors = [Theme.LIGHT_SQ, Theme.DARK_SQ]


def loadImages():
    if IMAGES:
        return
    pieces = ["wp", "wR", "wN", "wB", "wQ", "wK", "bp", "bR", "bN", "bB", "bQ", "bK"]
    for pi in pieces:
        IMAGES[pi] = pygame.transform.scale(
            pygame.image.load(os.path.join(BASE_DIR, "assets", "images", pi + ".png")),
            (SQ_SIZE, SQ_SIZE),
        )


def _do_undo(gs, vs_ai):
    if len(gs.moveLog) == 0:
        return False
    gs.undoMove()
    if vs_ai and len(gs.moveLog) > 0:
        gs.undoMove()
    return True


def _reset_game():
    gs = ChessEngine.GameState()
    return gs, gs.getValidMoves(), (), [], False, False, False


def promoteDialog(screen, color, clock):
    """Hiện bảng chọn Q/R/B/N. Trả về ký tự quân hoặc None nếu hủy."""
    options = ["Q", "R", "B", "N"]
    labels = {"Q": "Queen", "R": "Rook", "B": "Bishop", "N": "Knight"}
    box = SQ_SIZE + 16
    total_w = box * 4 + 24
    panel = pygame.Rect(0, 0, total_w + 40, box + 100)
    panel.center = (WIDTH // 2, HEIGHT // 2)
    rects = []
    for i, p in enumerate(options):
        r = pygame.Rect(0, 0, box, box)
        r.center = (
            panel.left + 40 + box // 2 + i * (box + 8),
            panel.centery + 10,
        )
        rects.append((p, r))

    title_font = pygame.font.SysFont("Segoe UI", 28, True)
    small = pygame.font.SysFont("Segoe UI", 14)

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                return None
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                pos = pygame.mouse.get_pos()
                for p, r in rects:
                    if r.collidepoint(pos):
                        return p

        overlay = pygame.Surface((WIDTH + MOVE_LOG_W, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        screen.blit(overlay, (0, 0))
        pygame.draw.rect(screen, Theme.PANEL_HEADER, panel, border_radius=16)
        pygame.draw.rect(screen, Theme.PANEL_BORDER, panel, 2, border_radius=16)
        title = title_font.render("Promote pawn", True, Theme.TITLE)
        screen.blit(title, title.get_rect(midtop=(panel.centerx, panel.top + 14)))

        mouse = pygame.mouse.get_pos()
        for p, r in rects:
            hovered = r.collidepoint(mouse)
            bg = Theme.BTN_BG_HOVER if hovered else Theme.BTN_BG
            pygame.draw.rect(screen, bg, r, border_radius=10)
            key = color + p
            img = IMAGES[key]
            screen.blit(img, img.get_rect(center=r.center))
            lab = small.render(labels[p], True, Theme.TEXT_MUTED)
            screen.blit(lab, lab.get_rect(midtop=(r.centerx, r.bottom + 4)))

        pygame.display.flip()
        clock.tick(60)


def tryMakeMove(gs, validMoves, start, end, screen, clock):
    """Thử đi nước start->end. Trả về (moved, need_redraw_promo)."""
    move = ChessEngine.Move(start, end, gs.board)
    for i in range(len(validMoves)):
        if move == validMoves[i]:
            chosen = validMoves[i]
            if chosen.isPawnPromotion:
                # vẽ lại state trước dialog
                color = chosen.pieceMoved[0]
                promo = promoteDialog(screen, color, clock)
                if promo is None:
                    return False
                chosen.promotionChoice = promo
            gs.makeMove(chosen)
            print(chosen.getChessNotation())
            return True
    return False


def play(ai_setting):
    """
    ai_setting:
      False / None  -> PvP
      'easy'|'medium'|'hard' -> PvE với độ khó tương ứng
    """
    import Menu  # import muộn để tránh vòng import

    pygame.init()
    vs_ai = isinstance(ai_setting, str)
    if vs_ai:
        AIEngine.setDifficulty(ai_setting)
        caption = f"Chess — vs AI ({ai_setting})"
    else:
        caption = "Chess — vs Player"
    pygame.display.set_caption(caption)
    screen = pygame.display.set_mode((WIDTH + MOVE_LOG_W, HEIGHT))
    clock = pygame.time.Clock()
    screen.fill(Theme.PANEL_BG)

    titleFont = pygame.font.SysFont("Segoe UI", 26, True, False)
    moveLogFont = pygame.font.SysFont("Segoe UI", 18, False, False)
    smallFont = pygame.font.SysFont("Segoe UI", 16, False, False)
    btnFont = pygame.font.SysFont("Segoe UI", 18, True, False)
    checkFont = pygame.font.SysFont("Segoe UI", 42, True, False)

    panel_cx = WIDTH + MOVE_LOG_W // 2
    undoButton = Button.Button(
        None,
        (panel_cx - 105, HEIGHT - 42),
        "UNDO",
        btnFont,
        Theme.BTN_TEXT,
        Theme.BTN_TEXT_HOVER,
        bg_color=Theme.BTN_BG,
        hover_bg_color=Theme.BTN_BG_HOVER,
        padding=(16, 10),
        border_radius=10,
        min_width=90,
    )
    pauseButton = Button.Button(
        None,
        (panel_cx, HEIGHT - 42),
        "PAUSE",
        btnFont,
        Theme.BTN_TEXT,
        Theme.BTN_TEXT_HOVER,
        bg_color=Theme.BTN_BG,
        hover_bg_color=Theme.BTN_BG_HOVER,
        padding=(16, 10),
        border_radius=10,
        min_width=90,
    )
    backButton = Button.Button(
        None,
        (panel_cx + 105, HEIGHT - 42),
        "BACK",
        btnFont,
        Theme.BTN_TEXT,
        Theme.BTN_TEXT_HOVER,
        bg_color=Theme.BTN_DANGER,
        hover_bg_color=Theme.BTN_DANGER_HOVER,
        padding=(16, 10),
        border_radius=10,
        min_width=90,
    )

    gs, validMoves, sqSelected, playerClicks, moveMade, animate, gameOver = _reset_game()
    loadImages()
    running = True
    playerOne = True
    playerTwo = vs_ai  # AI chơi đen

    dragging = False
    dragPiece = None
    dragStart = ()
    dragPos = (0, 0)
    dragOriginPos = (0, 0)

    def handle_pause():
        nonlocal gs, validMoves, sqSelected, playerClicks, moveMade, animate, gameOver
        nonlocal dragging, dragPiece, running
        action = Menu.pause_menu()
        pygame.display.set_caption(caption)
        if action == "resume":
            return None
        if action == "restart":
            gs, validMoves, sqSelected, playerClicks, moveMade, animate, gameOver = (
                _reset_game()
            )
            dragging = False
            dragPiece = None
            return None
        if action == "home":
            running = False
            return "home"
        if action == "quit":
            pygame.quit()
            sys.exit()
        return None

    while running:
        mousePos = pygame.mouse.get_pos()
        humanTurn = (gs.whiteToMove and playerOne) or (
            not gs.whiteToMove and not playerTwo
        )

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
                pygame.quit()
                sys.exit()

            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if backButton.checkForInput(mousePos):
                    running = False
                    return None
                if pauseButton.checkForInput(mousePos):
                    if handle_pause() == "home":
                        return None
                    continue
                if undoButton.checkForInput(mousePos):
                    if _do_undo(gs, vs_ai):
                        moveMade = True
                        animate = False
                        gameOver = False
                        sqSelected = ()
                        playerClicks = []
                        dragging = False
                        dragPiece = None
                    continue

                if not gameOver and humanTurn and mousePos[0] < WIDTH:
                    col = mousePos[0] // SQ_SIZE
                    row = mousePos[1] // SQ_SIZE
                    piece = gs.board[row][col]
                    own = piece != "--" and piece[0] == (
                        "w" if gs.whiteToMove else "b"
                    )
                    if own:
                        dragging = True
                        dragStart = (row, col)
                        dragPiece = piece
                        dragPos = mousePos
                        dragOriginPos = mousePos
                        sqSelected = (row, col)
                        playerClicks = [(row, col)]
                    elif sqSelected:
                        # click ô đích (chế độ 2 click) hoặc bỏ chọn
                        if sqSelected == (row, col) or col >= 8:
                            sqSelected = ()
                            playerClicks = []
                        else:
                            if tryMakeMove(
                                gs, validMoves, sqSelected, (row, col), screen, clock
                            ):
                                moveMade = True
                                animate = True
                                sqSelected = ()
                                playerClicks = []
                            else:
                                sqSelected = ()
                                playerClicks = []

            elif e.type == pygame.MOUSEMOTION:
                if dragging:
                    dragPos = e.pos

            elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                if dragging:
                    moved_dist = (
                        (mousePos[0] - dragOriginPos[0]) ** 2
                        + (mousePos[1] - dragOriginPos[1]) ** 2
                    ) ** 0.5
                    col = mousePos[0] // SQ_SIZE
                    row = mousePos[1] // SQ_SIZE
                    if (
                        moved_dist >= DRAG_THRESHOLD
                        and mousePos[0] < WIDTH
                        and 0 <= row < 8
                        and 0 <= col < 8
                    ):
                        if tryMakeMove(gs, validMoves, dragStart, (row, col), screen, clock):
                            moveMade = True
                            animate = True
                            sqSelected = ()
                            playerClicks = []
                        else:
                            # thả sai ô — giữ chọn quân
                            sqSelected = dragStart
                            playerClicks = [dragStart]
                    # nếu kéo ít: coi như chọn quân (đã set ở mousedown)
                    dragging = False
                    dragPiece = None

            elif e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_p, pygame.K_ESCAPE):
                    if handle_pause() == "home":
                        return None
                if e.key == pygame.K_z:
                    if _do_undo(gs, vs_ai):
                        moveMade = True
                        animate = False
                        gameOver = False
                        sqSelected = ()
                        playerClicks = []
                        dragging = False
                        dragPiece = None
                if e.key == pygame.K_r:
                    gs, validMoves, sqSelected, playerClicks, moveMade, animate, gameOver = (
                        _reset_game()
                    )
                    dragging = False
                    dragPiece = None
                if e.key == pygame.K_m:
                    running = False
                    return None

        if not gameOver and not humanTurn and not dragging:
            AImove = AIEngine.findBestMove(gs, validMoves)
            if AImove is None:
                AImove = AIEngine.findRandomMove(validMoves)
            gs.makeMove(AImove)
            moveMade = True
            animate = True

        if moveMade:
            if animate and gs.moveLog:
                animateMove(
                    gs.moveLog[-1],
                    screen,
                    gs.board,
                    clock,
                    gs,
                    moveLogFont,
                    titleFont,
                    smallFont,
                )
            validMoves = gs.getValidMoves()
            moveMade = False
            animate = False

        drawGameState(
            screen,
            gs,
            validMoves,
            sqSelected,
            moveLogFont,
            titleFont,
            smallFont,
            drag_skip=dragStart if dragging else None,
        )
        if dragging and dragPiece:
            screen.blit(
                IMAGES[dragPiece],
                (dragPos[0] - SQ_SIZE // 2, dragPos[1] - SQ_SIZE // 2),
            )

        drawCheckBanner(screen, gs, checkFont)

        for btn in (undoButton, pauseButton, backButton):
            btn.changeColor(mousePos)
            btn.update(screen)

        end_text = None
        if gs.checkMate:
            gameOver = True
            running = False
            end_text = "Black wins!" if gs.whiteToMove else "White wins!"
        elif gs.staleMate:
            gameOver = True
            running = False
            end_text = "Draw!"

        clock.tick(MAX_FPS)
        pygame.display.flip()

        if gameOver:
            end_time = pygame.time.get_ticks() + int(TIME_WHILE_END * 1000)
            while pygame.time.get_ticks() < end_time:
                for e in pygame.event.get():
                    if e.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                clock.tick(60)
            return end_text


def highlightSquares(screen, gs, validMoves, sqSelected):
    if gs.inCheck():
        kr, kc = (
            gs.whiteKingLocation if gs.whiteToMove else gs.blackKingLocation
        )
        s = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
        s.fill(Theme.CHECK)
        screen.blit(s, (kc * SQ_SIZE, kr * SQ_SIZE))

    if gs.moveLog:
        last = gs.moveLog[-1]
        s = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
        s.fill(Theme.LAST_MOVE)
        screen.blit(s, (last.startCol * SQ_SIZE, last.startRow * SQ_SIZE))
        screen.blit(s, (last.endCol * SQ_SIZE, last.endRow * SQ_SIZE))

    if sqSelected != ():
        r, c = sqSelected
        if gs.board[r][c][0] == ("w" if gs.whiteToMove else "b"):
            s = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
            s.fill(Theme.SELECT)
            screen.blit(s, (c * SQ_SIZE, r * SQ_SIZE))
            for move in validMoves:
                if move.startRow == r and move.startCol == c:
                    hint = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
                    target = gs.board[move.endRow][move.endCol]
                    if target == "--" and not move.isEnpassantMove:
                        pygame.draw.circle(
                            hint,
                            Theme.MOVE_HINT,
                            (SQ_SIZE // 2, SQ_SIZE // 2),
                            SQ_SIZE // 6,
                        )
                    else:
                        pygame.draw.circle(
                            hint,
                            Theme.CAPTURE_HINT,
                            (SQ_SIZE // 2, SQ_SIZE // 2),
                            SQ_SIZE // 2 - 4,
                            width=5,
                        )
                    screen.blit(hint, (move.endCol * SQ_SIZE, move.endRow * SQ_SIZE))


def drawCheckBanner(screen, gs, font):
    if gs.checkMate or gs.staleMate:
        return
    if not gs.inCheck():
        return
    label = font.render("CHECK!", True, Theme.CHECK_BANNER)
    shadow = font.render("CHECK!", True, (0, 0, 0))
    pos = label.get_rect(center=(WIDTH // 2, 36))
    screen.blit(shadow, pos.move(2, 2))
    screen.blit(label, pos)


def drawGameState(
    screen, gs, validMoves, sqSelected, moveLogFont, titleFont, smallFont, drag_skip=None
):
    drawBoard(screen)
    highlightSquares(screen, gs, validMoves, sqSelected)
    drawPiece(screen, gs.board, skip=drag_skip)
    drawCoordinates(screen)
    drawMoveLog(screen, gs, moveLogFont, titleFont, smallFont)


def drawBoard(screen):
    global colors
    colors = [Theme.LIGHT_SQ, Theme.DARK_SQ]
    for r in range(DIMENSION):
        for c in range(DIMENSION):
            color = colors[(r + c) % 2]
            pygame.draw.rect(
                screen, color, pygame.Rect(c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE)
            )
    pygame.draw.rect(screen, Theme.BOARD_BORDER, pygame.Rect(0, 0, WIDTH, HEIGHT), 3)


def drawCoordinates(screen):
    font = pygame.font.SysFont("Segoe UI", 14, True, False)
    files = "abcdefgh"
    for i in range(8):
        text_c = Theme.DARK_SQ if (i % 2 == 0) else Theme.LIGHT_SQ
        f = font.render(files[i], True, text_c)
        screen.blit(f, (i * SQ_SIZE + SQ_SIZE - 14, HEIGHT - 18))
        rank_color = Theme.DARK_SQ if (i % 2 == 0) else Theme.LIGHT_SQ
        r = font.render(str(8 - i), True, rank_color)
        screen.blit(r, (4, i * SQ_SIZE + 4))


def drawPiece(screen, board, skip=None):
    for r in range(DIMENSION):
        for c in range(DIMENSION):
            if skip is not None and (r, c) == skip:
                continue
            piece = board[r][c]
            if piece != "--":
                screen.blit(
                    IMAGES[piece],
                    pygame.Rect(c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE),
                )


def drawMoveLog(screen, gs, font, titleFont, smallFont):
    moveLogRect = pygame.Rect(WIDTH, 0, MOVE_LOG_W, MOVE_LOG_H)
    pygame.draw.rect(screen, Theme.PANEL_BG, moveLogRect)
    pygame.draw.line(screen, Theme.PANEL_BORDER, (WIDTH, 0), (WIDTH, HEIGHT), 2)

    header = pygame.Rect(WIDTH, 0, MOVE_LOG_W, 64)
    pygame.draw.rect(screen, Theme.PANEL_HEADER, header)
    title = titleFont.render("Move Log", True, Theme.TITLE)
    screen.blit(title, title.get_rect(midleft=(WIDTH + 20, 28)))

    if gs.checkMate:
        turn_label = "Checkmate"
        turn_color = Theme.CHECK_BANNER
    elif gs.staleMate:
        turn_label = "Stalemate"
        turn_color = Theme.TEXT_MUTED
    elif gs.inCheck():
        turn_label = "CHECK! — " + ("White" if gs.whiteToMove else "Black")
        turn_color = Theme.CHECK_BANNER
    else:
        turn_label = "White to move" if gs.whiteToMove else "Black to move"
        turn_color = Theme.TURN_WHITE if gs.whiteToMove else Theme.TEXT_MUTED

    badge = pygame.Rect(WIDTH + 20, 72, MOVE_LOG_W - 40, 34)
    pygame.draw.rect(screen, Theme.MOVE_ALT, badge, border_radius=8)
    turn_surf = smallFont.render(turn_label, True, turn_color)
    screen.blit(turn_surf, turn_surf.get_rect(center=badge.center))

    moveLog = gs.moveLog
    moveTexts = []
    for i in range(0, len(moveLog), 2):
        moveString = f"{i // 2 + 1}. {moveLog[i]}"
        if i + 1 < len(moveLog):
            moveString += f"   {moveLog[i + 1]}"
        moveTexts.append(moveString)

    padding = 20
    textY = 120
    line_h = 28
    max_y = HEIGHT - 90
    max_lines = max(1, (max_y - textY) // line_h)
    visible = moveTexts[-max_lines:]

    for i, text in enumerate(visible):
        y = textY + i * line_h
        if i % 2 == 1:
            row_bg = pygame.Rect(WIDTH + 12, y - 4, MOVE_LOG_W - 24, line_h)
            pygame.draw.rect(screen, Theme.MOVE_ALT, row_bg, border_radius=6)
        textObject = font.render(text, True, Theme.MOVE_TEXT)
        screen.blit(textObject, (WIDTH + padding, y))

    hint = smallFont.render("Z undo · P pause · R reset · drag to move", True, Theme.TEXT_MUTED)
    screen.blit(hint, hint.get_rect(center=(WIDTH + MOVE_LOG_W // 2, HEIGHT - 78)))


def animateMove(
    move, screen, board, clock, gs=None, moveLogFont=None, titleFont=None, smallFont=None
):
    global colors
    dR = move.endRow - move.startRow
    dC = move.endCol - move.startCol
    framesPerSquare = 8
    frameCount = max(1, (abs(dR) + abs(dC)) * framesPerSquare)
    # animation dùng ảnh quân đã thăng cấp nếu có
    moving_img_key = move.pieceMoved
    if move.isPawnPromotion:
        moving_img_key = move.pieceMoved[0] + getattr(move, "promotionChoice", "Q")

    for frame in range(frameCount + 1):
        r = move.startRow + dR * frame / frameCount
        c = move.startCol + dC * frame / frameCount
        drawBoard(screen)
        # vẽ board nhưng bỏ quân ở ô đích (đã nằm trong board sau makeMove)
        # và bỏ quân ở start (đã trống). board đã ở trạng thái sau nước đi.
        drawPiece(screen, board)
        # che quân đã tới đích rồi vẽ lại đang bay
        color = colors[(move.endRow + move.endCol) % 2]
        endSquare = pygame.Rect(
            move.endCol * SQ_SIZE, move.endRow * SQ_SIZE, SQ_SIZE, SQ_SIZE
        )
        pygame.draw.rect(screen, color, endSquare)

        if move.pieceCaptured != "--":
            if move.isEnpassantMove:
                enPassantRow = (
                    move.endRow + 1 if move.pieceCaptured[0] == "b" else move.endRow - 1
                )
                endSquare = pygame.Rect(
                    move.endCol * SQ_SIZE, enPassantRow * SQ_SIZE, SQ_SIZE, SQ_SIZE
                )
            screen.blit(IMAGES[move.pieceCaptured], endSquare)

        screen.blit(
            IMAGES[moving_img_key],
            pygame.Rect(c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE),
        )
        drawCoordinates(screen)
        if gs is not None and moveLogFont is not None:
            drawMoveLog(screen, gs, moveLogFont, titleFont, smallFont)
        pygame.display.flip()
        clock.tick(60)


def drawText(screen, text):
    font = pygame.font.SysFont("Segoe UI", 32, True, False)
    textObject = font.render(text, True, pygame.Color("Black"))
    textLocation = pygame.Rect(0, 0, WIDTH, HEIGHT).move(
        WIDTH / 2 - textObject.get_width() / 2, HEIGHT / 2 - textObject.get_height() / 2
    )
    screen.blit(textObject, textLocation)
    textObject = font.render(text, True, pygame.Color("White"))
    screen.blit(textObject, textLocation.move(2, 2))
