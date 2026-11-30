"""Fondo del juego: imagen que se desplaza sin cortes, o (si no hay imagen) cielo con nubes."""
import random

import pygame

from config import (ANCHO, ALTO, CIELO_ARRIBA, CIELO_ABAJO, VEL_NUBES_LEJOS, VEL_NUBES_CERCA,
                    FONDO_IMAGEN, FONDO_MOVIL, VEL_FONDO)
from utils import cargar_imagen


def _degradado():
    s = pygame.Surface((ANCHO, ALTO))
    for y in range(ALTO):
        k = y / (ALTO - 1)
        color = tuple(round(a + (b - a) * k) for a, b in zip(CIELO_ARRIBA, CIELO_ABAJO))
        pygame.draw.line(s, color, (0, y), (ANCHO, y))
    return s.convert()


def _capa(rng, cantidad, rmin, rmax, color):
    """Capa transparente con nubes. Se dibujan también desplazadas +-ANCHO para que empalme."""
    capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    for _ in range(cantidad):
        cx = rng.randint(0, ANCHO - 1)
        cy = rng.randint(40, ALTO - 40)
        r = rng.randint(rmin, rmax)
        for _ in range(rng.randint(3, 5)):       # varias elipses forman una nube
            dx = rng.randint(-r, r)
            dy = rng.randint(-r // 4, r // 4)
            rr = rng.randint(r // 2, r)
            for desfase in (-ANCHO, 0, ANCHO):
                caja = pygame.Rect(cx + dx - rr + desfase, cy + dy - rr // 2, rr * 2, rr)
                pygame.draw.ellipse(capa, color, caja)
    return capa.convert_alpha()


class Escenario:
    def __init__(self):
        rng = random.Random(7)       # generador propio: no altera los números de las distribuciones
        # Con FONDO_MOVIL la imagen se usa a su tamaño real y se repite al desplazarse;
        # si no es móvil, se ajusta a la pantalla y queda fija.
        tam = None if FONDO_MOVIL else (ANCHO, ALTO)
        self.imagen = cargar_imagen(FONDO_IMAGEN, tam) if FONDO_IMAGEN else None
        self.x_fondo = 0.0
        self.cielo = None if self.imagen else _degradado()
        self.capas = [
            (_capa(rng, 9, 30, 60, (205, 222, 255, 70)), VEL_NUBES_LEJOS),
            (_capa(rng, 6, 55, 100, (240, 247, 255, 100)), VEL_NUBES_CERCA),
        ]
        self.desp = [0.0 for _ in self.capas]

    def actualizar(self, dt):
        if self.imagen:
            if FONDO_MOVIL:
                self.x_fondo = (self.x_fondo + VEL_FONDO * dt) % self.imagen.get_width()
            return
        for i, (_, vel) in enumerate(self.capas):
            self.desp[i] = (self.desp[i] + vel * dt) % ANCHO

    def dibujar(self, pantalla):
        if self.imagen:
            if FONDO_MOVIL:
                ancho = self.imagen.get_width()
                x = -round(self.x_fondo)
                while x < ANCHO:                 # repite la imagen hasta cubrir la pantalla
                    pantalla.blit(self.imagen, (x, 0))
                    x += ancho
            else:
                pantalla.blit(self.imagen, (0, 0))
            return
        pantalla.blit(self.cielo, (0, 0))
        for (capa, _), d in zip(self.capas, self.desp):
            x = -round(d)
            pantalla.blit(capa, (x, 0))
            pantalla.blit(capa, (x + ANCHO, 0))