import pygame


class Button:
    def __init__(
        self,
        image,
        pos,
        text_input,
        font,
        base_color,
        hovering_color,
        bg_color=None,
        hover_bg_color=None,
        padding=(36, 14),
        border_radius=14,
        min_width=0,
    ):
        self.image = image
        self.x_pos = pos[0]
        self.y_pos = pos[1]
        self.font = font
        self.base_color = base_color
        self.hovering_color = hovering_color
        self.bg_color = bg_color
        self.hover_bg_color = hover_bg_color or bg_color
        self.padding = padding
        self.border_radius = border_radius
        self.min_width = min_width
        self.text_input = text_input
        self._hovered = False
        self._rebuild()

    def _rebuild(self):
        color = self.hovering_color if self._hovered else self.base_color
        self.text = self.font.render(self.text_input, True, color)

        if self.image is not None and not isinstance(self.image, pygame.Surface):
            pass

        if self.bg_color is not None:
            pad_x, pad_y = self.padding
            w = max(self.min_width, self.text.get_width() + pad_x * 2)
            h = self.text.get_height() + pad_y * 2
            self.rect = pygame.Rect(0, 0, w, h)
            self.rect.center = (self.x_pos, self.y_pos)
        elif self.image is not None:
            self.rect = self.image.get_rect(center=(self.x_pos, self.y_pos))
        else:
            self.rect = self.text.get_rect(center=(self.x_pos, self.y_pos))

        self.text_rect = self.text.get_rect(center=(self.x_pos, self.y_pos))

    def update(self, screen):
        if self.bg_color is not None:
            bg = self.hover_bg_color if self._hovered else self.bg_color
            shadow = self.rect.move(0, 3)
            pygame.draw.rect(
                screen, (0, 0, 0, 60), shadow, border_radius=self.border_radius
            )
            # pygame không blend alpha trên draw.rect mặc định — vẽ solid rồi viền
            pygame.draw.rect(screen, bg, self.rect, border_radius=self.border_radius)
            pygame.draw.rect(
                screen,
                (255, 255, 255, 40),
                self.rect,
                width=1,
                border_radius=self.border_radius,
            )
        elif self.image is not None:
            screen.blit(self.image, self.rect)
        screen.blit(self.text, self.text_rect)

    def checkForInput(self, position):
        return self.rect.collidepoint(position)

    def changeColor(self, position):
        hovered = self.rect.collidepoint(position)
        if hovered != self._hovered:
            self._hovered = hovered
            self._rebuild()
