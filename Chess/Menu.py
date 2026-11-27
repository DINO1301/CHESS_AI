import os
import sys

import pygame

import Button
import ChessMain
import Config
from Config import Theme

pygame.init()

WIDTH = Config.Config.WIDTH + Config.Config.MOVE_LOG_W
HEIGHT = Config.Config.HEIGHT
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))

AI = None  # False = PvP; "easy"|"medium"|"hard" = PvE

pygame.display.set_caption("Chess AI")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BG = pygame.transform.scale(
    pygame.image.load(os.path.join(BASE_DIR, "assets", "menu", "Background.png")),
    (WIDTH, HEIGHT),
)

_FONTS = {}
_BG_CACHE = None


def get_font(size):
    if size not in _FONTS:
        _FONTS[size] = pygame.font.Font(
            os.path.join(BASE_DIR, "assets", "menu", "font.ttf"), size
        )
    return _FONTS[size]


def _draw_backdrop():
    global _BG_CACHE
    SCREEN.blit(BG, (0, 0))
    if _BG_CACHE is None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for y in range(HEIGHT):
            t = y / max(HEIGHT - 1, 1)
            r = int(Theme.BG_TOP[0] * (1 - t) + Theme.BG_BOTTOM[0] * t)
            g = int(Theme.BG_TOP[1] * (1 - t) + Theme.BG_BOTTOM[1] * t)
            b = int(Theme.BG_TOP[2] * (1 - t) + Theme.BG_BOTTOM[2] * t)
            pygame.draw.line(overlay, (r, g, b, 175), (0, y), (WIDTH, y))
        _BG_CACHE = overlay
    SCREEN.blit(_BG_CACHE, (0, 0))


def _draw_title(text, y_ratio=0.14, size=88):
    font = get_font(size)
    shadow = font.render(text, True, Theme.TITLE_SHADOW)
    label = font.render(text, True, Theme.TITLE)
    rect = label.get_rect(center=(WIDTH * 0.5, HEIGHT * y_ratio))
    SCREEN.blit(shadow, rect.move(3, 3))
    SCREEN.blit(label, rect)
    line_w = min(220, rect.width)
    cx, cy = rect.centerx, rect.bottom + 10
    pygame.draw.line(
        SCREEN,
        pygame.Color(Theme.ACCENT),
        (cx - line_w // 2, cy),
        (cx + line_w // 2, cy),
        3,
    )


def _draw_subtitle(text, y_ratio=0.22, size=18):
    label = get_font(size).render(text, True, Theme.TEXT_MUTED)
    SCREEN.blit(label, label.get_rect(center=(WIDTH * 0.5, HEIGHT * y_ratio)))


def _menu_button(pos, text, danger=False, font_size=42, min_width=280):
    if danger:
        return Button.Button(
            None,
            pos,
            text,
            get_font(font_size),
            Theme.BTN_TEXT,
            Theme.BTN_TEXT_HOVER,
            bg_color=Theme.BTN_DANGER,
            hover_bg_color=Theme.BTN_DANGER_HOVER,
            min_width=min_width,
        )
    return Button.Button(
        None,
        pos,
        text,
        get_font(font_size),
        Theme.BTN_TEXT,
        Theme.BTN_TEXT_HOVER,
        bg_color=Theme.BTN_BG,
        hover_bg_color=Theme.BTN_BG_HOVER,
        min_width=min_width,
    )


def _draw_card(center_y, height_ratio=0.55):
    rounded = pygame.Surface(
        (int(WIDTH * 0.55), int(HEIGHT * height_ratio)), pygame.SRCALPHA
    )
    pygame.draw.rect(rounded, (18, 36, 40, 160), rounded.get_rect(), border_radius=20)
    rect = rounded.get_rect(center=(WIDTH // 2, int(HEIGHT * center_y)))
    SCREEN.blit(rounded, rect)
    return rect


def play_menu():
    while True:
        PLAY_MOUSE_POS = pygame.mouse.get_pos()
        _draw_backdrop()
        _draw_title("PLAY", 0.12, 72)
        _draw_subtitle("Choose a mode", 0.22)

        PvP_BUTTON = _menu_button((WIDTH * 0.5, HEIGHT * 0.38), "PvP")
        PvE_BUTTON = _menu_button((WIDTH * 0.5, HEIGHT * 0.52), "PvE")
        PLAY_BACK = _menu_button(
            (WIDTH * 0.5, HEIGHT * 0.72), "BACK", font_size=36, min_width=220
        )

        hint_pvp = get_font(14).render("Player vs Player", True, Theme.TEXT_MUTED)
        hint_pve = get_font(14).render("Player vs AI", True, Theme.TEXT_MUTED)
        SCREEN.blit(hint_pvp, hint_pvp.get_rect(center=(WIDTH * 0.5, HEIGHT * 0.43)))
        SCREEN.blit(hint_pve, hint_pve.get_rect(center=(WIDTH * 0.5, HEIGHT * 0.57)))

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
                    return ("difficulty", True)
                if PvP_BUTTON.checkForInput(PLAY_MOUSE_POS):
                    return ("game", False)
        pygame.display.update()


def difficulty_menu():
    """Chọn độ khó AI — trả về ('game', 'easy'|'medium'|'hard') hoặc quay lại play_menu."""
    while True:
        mouse = pygame.mouse.get_pos()
        _draw_backdrop()
        _draw_title("AI LEVEL", 0.12, 56)
        _draw_subtitle("Pick difficulty", 0.22)

        EASY = _menu_button((WIDTH * 0.5, HEIGHT * 0.34), "EASY", font_size=36)
        MEDIUM = _menu_button((WIDTH * 0.5, HEIGHT * 0.48), "MEDIUM", font_size=36)
        HARD = _menu_button((WIDTH * 0.5, HEIGHT * 0.62), "HARD", font_size=36)
        BACK = _menu_button(
            (WIDTH * 0.5, HEIGHT * 0.78), "BACK", font_size=32, min_width=220
        )

        hints = [
            (0.39, "Fast & weaker"),
            (0.53, "Balanced"),
            (0.67, "Strong Stockfish"),
        ]
        for y, text in hints:
            h = get_font(12).render(text, True, Theme.TEXT_MUTED)
            SCREEN.blit(h, h.get_rect(center=(WIDTH * 0.5, HEIGHT * y)))

        for button in [EASY, MEDIUM, HARD, BACK]:
            button.changeColor(mouse)
            button.update(SCREEN)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if BACK.checkForInput(mouse):
                    return ("play_menu", None)
                if EASY.checkForInput(mouse):
                    return ("game", "easy")
                if MEDIUM.checkForInput(mouse):
                    return ("game", "medium")
                if HARD.checkForInput(mouse):
                    return ("game", "hard")
        pygame.display.update()


def guide_menu():
    while True:
        OPTIONS_MOUSE_POS = pygame.mouse.get_pos()
        _draw_backdrop()
        _draw_title("GUIDE", 0.10, 64)

        card_rect = _draw_card(0.48, 0.58)
        lines = [
            ("UNDO", "Button or Z"),
            ("PAUSE", "Button / P / Esc"),
            ("RESET", "Press R"),
            ("DRAG", "Drag pieces to move"),
            ("CLICK", "Or click twice"),
        ]
        start_y = card_rect.top + 36
        for i, (key, desc) in enumerate(lines):
            y = start_y + i * 52
            key_surf = get_font(20).render(key, True, Theme.TITLE)
            desc_surf = get_font(14).render(desc, True, Theme.TEXT)
            SCREEN.blit(key_surf, key_surf.get_rect(midleft=(card_rect.left + 40, y)))
            SCREEN.blit(desc_surf, desc_surf.get_rect(midleft=(card_rect.left + 180, y)))

        OPTIONS_BACK = _menu_button(
            (WIDTH / 2, HEIGHT * 0.86), "BACK", font_size=36, min_width=220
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
    """Trả về: resume | restart | home | quit"""
    while True:
        PAUSE_MOUSE_POS = pygame.mouse.get_pos()
        _draw_backdrop()
        _draw_title("PAUSE", 0.12, 72)

        RESUME_BUTTON = _menu_button((WIDTH / 2, HEIGHT * 0.32), "RESUME")
        RESTART_BACK = _menu_button((WIDTH / 2, HEIGHT * 0.46), "RESTART")
        HOME_BUTTON = _menu_button((WIDTH / 2, HEIGHT * 0.60), "HOME")
        QUIT_BUTTON = _menu_button((WIDTH * 0.5, HEIGHT * 0.76), "QUIT", danger=True)

        for button in [RESUME_BUTTON, RESTART_BACK, HOME_BUTTON, QUIT_BUTTON]:
            button.changeColor(PAUSE_MOUSE_POS)
            button.update(SCREEN)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key in (
                pygame.K_p,
                pygame.K_ESCAPE,
            ):
                return "resume"
            if event.type == pygame.MOUSEBUTTONDOWN:
                if RESUME_BUTTON.checkForInput(PAUSE_MOUSE_POS):
                    return "resume"
                if RESTART_BACK.checkForInput(PAUSE_MOUSE_POS):
                    return "restart"
                if HOME_BUTTON.checkForInput(PAUSE_MOUSE_POS):
                    return "home"
                if QUIT_BUTTON.checkForInput(PAUSE_MOUSE_POS):
                    return "quit"

        pygame.display.update()


def end_menu(end_text):
    while True:
        END_MOUSE_POS = pygame.mouse.get_pos()
        _draw_backdrop()
        _draw_title("RESULT", 0.12, 64)

        result = get_font(36).render(end_text, True, Theme.TEXT)
        SCREEN.blit(result, result.get_rect(center=(WIDTH / 2, HEIGHT * 0.28)))

        HOME_BUTTON = _menu_button((WIDTH / 2, HEIGHT * 0.45), "HOME", font_size=36)
        RESTART_BACK = _menu_button((WIDTH / 2, HEIGHT * 0.58), "RESTART", font_size=36)
        QUIT_BUTTON = _menu_button(
            (WIDTH * 0.5, HEIGHT * 0.72), "QUIT", danger=True, font_size=36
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
        _draw_backdrop()
        MENU_MOUSE_POS = pygame.mouse.get_pos()

        _draw_title("CHESS", 0.16, 96)

        PLAY_BUTTON = _menu_button((WIDTH * 0.5, HEIGHT * 0.42), "PLAY")
        GUIDE_BUTTON = _menu_button((WIDTH * 0.5, HEIGHT * 0.58), "GUIDE")
        QUIT_BUTTON = _menu_button((WIDTH * 0.5, HEIGHT * 0.74), "QUIT", danger=True)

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
    global AI
    state = "main"
    end_text = None
    while True:
        if state == "main":
            state = main_menu()
        elif state == "play_menu":
            state, AI = play_menu()
        elif state == "difficulty":
            state, AI = difficulty_menu()
        elif state == "guide":
            state = guide_menu()
        elif state == "game":
            end_text = ChessMain.play(AI)
            state = "main" if end_text is None else "end"
        elif state == "end":
            state = end_menu(end_text)
        else:
            state = "main"
