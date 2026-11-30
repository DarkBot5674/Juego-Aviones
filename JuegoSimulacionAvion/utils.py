import os
import pygame

from config import ASSETS


def cargar_imagen(nombre, tam=None):
    """Carga assets/<nombre>. Si no existe devuelve None (se dibuja un reemplazo)."""
    try:
        img = pygame.image.load(os.path.join(ASSETS, nombre)).convert_alpha()
        if tam:
            img = pygame.transform.smoothscale(img, tam)
        return img
    except (pygame.error, FileNotFoundError):
        return None


def cargar_sprite(nombre, ancho):
    """Carga assets/<nombre> escalado al ancho dado, conservando la proporción."""
    try:
        img = pygame.image.load(os.path.join(ASSETS, nombre)).convert_alpha()
    except (pygame.error, FileNotFoundError):
        return None
    alto = max(1, round(img.get_height() * ancho / img.get_width()))
    return pygame.transform.smoothscale(img, (ancho, alto))
