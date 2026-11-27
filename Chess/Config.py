class Config:
    WIDTH = 768
    HEIGHT = 768
    DIMENSION = 8  # chiều của bàn cờ là 8x8
    SQ_SIZE = HEIGHT // DIMENSION  # kich cỡ của một ô vuông trong bàn cờ
    MAX_FPS = 60  # for animation / UI mượt hơn
    MOVE_LOG_W = 350
    MOVE_LOG_H = HEIGHT


class Theme:
    """Bảng màu chung cho menu + bàn cờ — tông teal/pearl, dịu mắt."""

    # Nền tổng
    BG_TOP = (18, 42, 48)
    BG_BOTTOM = (28, 58, 64)
    OVERLAY = (12, 28, 32, 170)

    # Chữ
    TITLE = "#E8C87A"
    TITLE_SHADOW = (20, 30, 32)
    TEXT = "#EAF2F4"
    TEXT_MUTED = "#9BB4B8"
    ACCENT = "#7EC8B8"

    # Nút menu
    BTN_BG = (36, 72, 78)
    BTN_BG_HOVER = (52, 110, 112)
    BTN_TEXT = "#EAF2F4"
    BTN_TEXT_HOVER = "#FFF6D8"
    BTN_DANGER = (120, 52, 52)
    BTN_DANGER_HOVER = (160, 70, 70)

    # Bàn cờ (pearl + teal đậm — khác brown cổ điển)
    LIGHT_SQ = (232, 236, 230)       # pearl xanh nhạt
    DARK_SQ = (62, 122, 118)         # teal sâu
    BOARD_BORDER = (28, 56, 58)
    COORD = (200, 220, 218)

    # Highlight
    SELECT = (90, 170, 210, 120)
    MOVE_HINT = (230, 190, 90, 140)
    LAST_MOVE = (180, 210, 120, 110)
    CAPTURE_HINT = (220, 100, 90, 150)
    CHECK = (220, 70, 70, 160)
    CHECK_BANNER = (200, 60, 60)

    # Panel bên phải
    PANEL_BG = (22, 36, 40)
    PANEL_HEADER = (34, 58, 62)
    PANEL_BORDER = (56, 90, 94)
    MOVE_TEXT = (230, 238, 240)
    MOVE_ALT = (32, 52, 56)
    TURN_WHITE = (240, 236, 220)
    TURN_BLACK = (70, 90, 94)
