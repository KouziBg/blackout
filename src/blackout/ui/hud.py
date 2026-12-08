# Auteur : Maximilien
"""Informations affichées pendant la partie."""

import pygame

TEXT_COLOR = (230, 230, 230)
FONT_SIZE = 16
MARGIN = 4


def draw_hud(surface: pygame.Surface, fuses: int, fuses_total: int, floor: int) -> None:
    """Affiche l'étage en haut à droite et les fusibles trouvés en bas à droite."""
    font = pygame.font.Font(None, FONT_SIZE)

    fuses_text = font.render(f"Fusibles {fuses}/{fuses_total}", True, TEXT_COLOR)
    fuses_x = surface.get_width() - fuses_text.get_width() - MARGIN
    fuses_y = surface.get_height() - fuses_text.get_height() - MARGIN
    surface.blit(fuses_text, (fuses_x, fuses_y))

    floor_text = font.render(f"Étage {floor}", True, TEXT_COLOR)
    surface.blit(floor_text, (surface.get_width() - floor_text.get_width() - MARGIN, MARGIN))
