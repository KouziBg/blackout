# Auteur : Maximilien
"""Menu principal et écrans de fin."""

import pygame

TITLE_COLOR = (220, 40, 40)
TEXT_COLOR = (230, 230, 230)
TITLE_SIZE = 40
TEXT_SIZE = 16
SHADE_ALPHA = 180


def draw_menu(surface: pygame.Surface, title: str, lines: list[str]) -> None:
    """Assombrit l'image puis affiche le titre et les lignes, centrés."""
    shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    shade.fill((0, 0, 0, SHADE_ALPHA))
    surface.blit(shade, (0, 0))

    title_font = pygame.font.Font(None, TITLE_SIZE)
    text_font = pygame.font.Font(None, TEXT_SIZE)
    rendered = [title_font.render(title, True, TITLE_COLOR)]
    rendered += [text_font.render(line, True, TEXT_COLOR) for line in lines]

    total_height = sum(image.get_height() for image in rendered)
    y = (surface.get_height() - total_height) // 2
    center_x = surface.get_width() // 2
    for image in rendered:
        surface.blit(image, image.get_rect(midtop=(center_x, y)))
        y += image.get_height()
