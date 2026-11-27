import os
import sys

import pygame

import Button
import ChessMain
import Config

pygame.init()

WIDTH = Config.Config.WIDTH + Config.Config.MOVE_LOG_W
HEIGHT = Config.Config.HEIGHT
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))

AI = None

pygame.display.set_caption("Menu")

# thư mục chứa file code này -> dùng để dựng đường dẫn tài nguyên,
# nhờ đó chạy python từ bất kỳ thư mục nào cũng tìm thấy ảnh/font
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BG = pygame.transform.scale(
    pygame.image.load(os.path.join(BASE_DIR, "assets", "menu", "Background.png")),
    (WIDTH, HEIGHT),
)


_FONTS = {}


def get_font(size):  # Returns Press-Start-2P in the desired size
    # cache lại font để không phải đọc lại file .ttf từ đĩa mỗi khung hình
    if size not in _FONTS:
        _FONTS[size] = pygame.font.Font(
            os.path.join(BASE_DIR, "assets", "menu", "font.ttf"), size
        )
    return _FONTS[size]


def play_menu():
    while True:
        PLAY_MOUSE_POS = pygame.mouse.get_pos()

        SCREEN.fill("black")
        SCREEN.blit(BG, (0, 0))
        # PLAY_TEXT = get_font(45).render("This is the PLAY screen.", True, "White")
        # PLAY_RECT = PLAY_TEXT.get_rect(center=(640, 260))
        # SCREEN.blit(PLAY_TEXT, PLAY_RECT)

        PLAY_BACK = Button.Button(
            image=None,
            pos=(WIDTH * 0.5, HEIGHT * 0.75),
            text_input="BACK",
            font=get_font(75),
            base_color="White",
            hovering_color="Green",
        )
        PvP_BUTTON = Button.Button(
            image=None,  # image=pygame.image.load("Chess/assets/menu/PvP.png"),
            pos=(WIDTH * 0.5, HEIGHT * 0.25),
            text_input="PvP",
            font=get_font(75),
            base_color="#d7fcd4",
            hovering_color="Blue",
        )
        PvE_BUTTON = Button.Button(
            image=None,  # image=pygame.image.load("Chess/assets/menu/PvE.png"),
            pos=(WIDTH * 0.5, HEIGHT * 0.5),
            text_input="PvE",
            font=get_font(75),
            base_color="#d7fcd4",
            hovering_color="Yellow",
        )
        for button in [PLAY_BACK, PvP_BUTTON, PvE_BUTTON]:
            button.changeColor(PLAY_MOUSE_POS)
            button.update(SCREEN)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if PLAY_BACK.checkForInput(PLAY_MOUSE_POS):
                    return ("main", None)
                if PvE_BUTTON.checkForInput(PLAY_MOUSE_POS):
                    return ("game", True)
                if PvP_BUTTON.checkForInput(PLAY_MOUSE_POS):
                    return ("game", False)
        pygame.display.update()


def guide_menu():
    while True:
        OPTIONS_MOUSE_POS = pygame.mouse.get_pos()

        SCREEN.fill("black")
        SCREEN.blit(BG, (0, 0))

        GUIDE_BG = pygame.image.load(
            os.path.join(BASE_DIR, "assets", "menu", "Guide Rect.png")
        )
        GUIDE_BG_RECT = GUIDE_BG.get_rect(center=(WIDTH / 2, HEIGHT * 0.45))
        SCREEN.blit(GUIDE_BG, GUIDE_BG_RECT)

        GUIDE1_TEXT = get_font(60).render("Z : Undo", True, "WHITE")
        GUIDE1_RECT = GUIDE1_TEXT.get_rect(center=(WIDTH / 2, HEIGHT * 0.3))
        SCREEN.blit(GUIDE1_TEXT, GUIDE1_RECT)

        GUIDE2_TEXT = get_font(60).render("R : Reset", True, "WHITE")
        GUIDE2_RECT = GUIDE2_TEXT.get_rect(center=(WIDTH / 2, HEIGHT * 0.45))
        SCREEN.blit(GUIDE2_TEXT, GUIDE2_RECT)

        GUILD3_TEXT = get_font(60).render("M : Menu", True, "WHITE")
        GUIDE3_RECT = GUILD3_TEXT.get_rect(center=(WIDTH / 2, HEIGHT * 0.6))
        SCREEN.blit(GUILD3_TEXT, GUIDE3_RECT)

        OPTIONS_BACK = Button.Button(
            image=None,
            pos=(WIDTH / 2, HEIGHT * 0.8),
            text_input="BACK",
            font=get_font(75),
            base_color="White",
            hovering_color="Green",
        )

        OPTIONS_BACK.changeColor(OPTIONS_MOUSE_POS)
        OPTIONS_BACK.update(SCREEN)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if OPTIONS_BACK.checkForInput(OPTIONS_MOUSE_POS):
                    return "main"

        pygame.display.update()


def pause_menu():
    while True:
        PAUSE_MOUSE_POS = pygame.mouse.get_pos()

        SCREEN.fill("black")
        SCREEN.blit(BG, (0, 0))

        HOME_BUTTON = Button.Button(
            image=None,
            pos=(WIDTH / 2, HEIGHT * 0.2),
            text_input="HOME",
            font=get_font(75),
            base_color="#d7fcd4",
            hovering_color="GREEN",
        )

        RESUME_BUTTON = Button.Button(
            image=None,
            pos=(WIDTH / 2, HEIGHT * 0.4),
            text_input="RESUME",
            font=get_font(75),
            base_color="#d7fcd4",
            hovering_color="White",
        )

        RESTART_BACK = Button.Button(
            image=None,
            pos=(WIDTH / 2, HEIGHT * 0.6),
            text_input="RESTART",
            font=get_font(75),
            base_color="#d7fcd4",
            hovering_color="White",
        )

        QUIT_BUTTON = Button.Button(
            image=None,  # image=pygame.image.load("Chess/assets/menu/Quit Rect.png"),
            pos=(WIDTH * 0.5, HEIGHT * 0.8),
            text_input="QUIT",
            font=get_font(75),
            base_color="WHITE",
            hovering_color="RED",
        )

        for button in [RESUME_BUTTON, RESTART_BACK, HOME_BUTTON, QUIT_BUTTON]:
            button.changeColor(PAUSE_MOUSE_POS)
            button.update(SCREEN)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if RESUME_BUTTON.checkForInput(PAUSE_MOUSE_POS):
                    continue
                if RESTART_BACK.checkForInput(PAUSE_MOUSE_POS):
                    continue
                if HOME_BUTTON.checkForInput(PAUSE_MOUSE_POS):
                    AI = None
                    main_menu()
                if QUIT_BUTTON.checkForInput(PAUSE_MOUSE_POS):
                    pygame.quit()
                    sys.exit()

        pygame.display.update()


def end_menu(end_text):
    while True:
        END_MOUSE_POS = pygame.mouse.get_pos()

        SCREEN.fill("black")
        SCREEN.blit(BG, (0, 0))

        END_TEXT = get_font(75).render(end_text, True, "WHITE")
        END_RECT = END_TEXT.get_rect(center=(WIDTH / 2, HEIGHT * 0.3))
        SCREEN.blit(END_TEXT, END_RECT)

        HOME_BUTTON = Button.Button(
            image=None,
            pos=(WIDTH / 2, HEIGHT * 0.45),
            text_input="HOME",
            font=get_font(45),
            base_color="#d7fcd4",
            hovering_color="GREEN",
        )

        RESTART_BACK = Button.Button(
            image=None,
            pos=(WIDTH / 2, HEIGHT * 0.6),
            text_input="RESTART",
            font=get_font(45),
            base_color="#d7fcd4",
            hovering_color="White",
        )

        QUIT_BUTTON = Button.Button(
            image=None,  # image=pygame.image.load("Chess/assets/menu/Quit Rect.png"),
            pos=(WIDTH * 0.5, HEIGHT * 0.75),
            text_input="QUIT",
            font=get_font(45),
            base_color="#d7fcd4",
            hovering_color="RED",
        )

        for button in [HOME_BUTTON, RESTART_BACK, QUIT_BUTTON]:
            button.changeColor(END_MOUSE_POS)
            button.update(SCREEN)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if HOME_BUTTON.checkForInput(END_MOUSE_POS):
                    return "main"
                if RESTART_BACK.checkForInput(END_MOUSE_POS):
                    return "game"
                if QUIT_BUTTON.checkForInput(END_MOUSE_POS):
                    pygame.quit()
                    sys.exit()

        pygame.display.update()


def main_menu():
    while True:
        SCREEN.blit(BG, (0, 0))

        MENU_MOUSE_POS = pygame.mouse.get_pos()

        MENU_TEXT = get_font(100).render("CHESS", True, "#b68f40")
        MENU_RECT = MENU_TEXT.get_rect(center=(WIDTH * 0.5, HEIGHT * 0.15))

        PLAY_BUTTON = Button.Button(
            image=None,  # image=pygame.image.load("Chess/assets/menu/Play Rect.png"),
            pos=(WIDTH * 0.5, HEIGHT * 0.4),
            text_input="PLAY",
            font=get_font(75),
            base_color="#d7fcd4",
            hovering_color="White",
        )
        GUIDE_BUTTON = Button.Button(
            image=None,  # image=pygame.image.load("Chess/assets/menu/Options Rect.png"),
            pos=(WIDTH * 0.5, HEIGHT * 0.6),
            text_input="GUIDE",
            font=get_font(75),
            base_color="#d7fcd4",
            hovering_color="White",
        )
        QUIT_BUTTON = Button.Button(
            image=None,  # image=pygame.image.load("Chess/assets/menu/Quit Rect.png"),
            pos=(WIDTH * 0.5, HEIGHT * 0.8),
            text_input="QUIT",
            font=get_font(75),
            base_color="#d7fcd4",
            hovering_color="RED",
        )

        SCREEN.blit(MENU_TEXT, MENU_RECT)

        for button in [PLAY_BUTTON, GUIDE_BUTTON, QUIT_BUTTON]:
            button.changeColor(MENU_MOUSE_POS)
            button.update(SCREEN)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if PLAY_BUTTON.checkForInput(MENU_MOUSE_POS):
                    return "play_menu"
                if GUIDE_BUTTON.checkForInput(MENU_MOUSE_POS):
                    return "guide"
                if QUIT_BUTTON.checkForInput(MENU_MOUSE_POS):
                    pygame.quit()
                    sys.exit()

        pygame.display.update()


def run():
    """Vòng lặp điều phối duy nhất: các màn hình trả về trạng thái kế tiếp
    thay vì gọi lồng nhau, nhờ đó quay lại / chơi lại không chồng thêm vòng lặp."""
    global AI
    state = "main"
    end_text = None
    while True:
        if state == "main":
            state = main_menu()
        elif state == "play_menu":
            state, AI = play_menu()
        elif state == "guide":
            state = guide_menu()
        elif state == "game":
            end_text = ChessMain.play(AI)
            state = "main" if end_text is None else "end"
        elif state == "end":
            state = end_menu(end_text)
        else:
            state = "main"
