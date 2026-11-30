import pygame

from config import (NUM_CUADROS_EXPLOSION, DURACION_CUADRO, PASOS_DESVANECER,
                    DURACION_DESVANECER)
from utils import cargar_imagen

_cache = {}   # ancho -> (cuadros escalados, versiones desvanecidas del último cuadro)


def cargar_frames_explosion():
    """Carga explosion_0.png ... explosion_N.png. Devuelve [] si faltan los archivos."""
    frames = [cargar_imagen(f"explosion_{k}.png") for k in range(NUM_CUADROS_EXPLOSION)]
    return [f for f in frames if f]


def _preparar(frames, ancho):
    if ancho not in _cache:
        escalados = []
        for f in frames:
            alto = max(1, round(f.get_height() * ancho / f.get_width()))
            escalados.append(pygame.transform.smoothscale(f, (ancho, alto)))
        desvanecidos = []
        for a in PASOS_DESVANECER:
            c = escalados[-1].copy()
            c.set_alpha(a)
            desvanecidos.append(c)
        _cache[ancho] = (escalados, desvanecidos)
    return _cache[ancho]


class Explosion:
    def __init__(self, x, y, frames, ancho):
        self.x = x
        self.y = y
        self.ancho = ancho
        self.t = 0.0
        if frames:
            self.cuadros, self.desv = _preparar(frames, ancho)
            self.total = len(self.cuadros) * DURACION_CUADRO + len(self.desv) * DURACION_DESVANECER
        else:                         # respaldo si no hay imágenes: un círculo que crece
            self.cuadros, self.desv = [], []
            self.total = 0.4

    @property
    def terminada(self):
        return self.t >= self.total

    def actualizar(self, dt):
        self.t += dt

    def dibujar(self, pantalla):
        centro = (round(self.x), round(self.y))
        if not self.cuadros:
            radio = int(self.ancho * 0.25 * (0.4 + self.t / self.total))
            pygame.draw.circle(pantalla, (255, 150, 40), centro, max(2, radio))
            return
        n = len(self.cuadros)
        if self.t < n * DURACION_CUADRO:
            img = self.cuadros[int(self.t / DURACION_CUADRO)]
        else:
            k = int((self.t - n * DURACION_CUADRO) / DURACION_DESVANECER)
            img = self.desv[min(k, len(self.desv) - 1)]
        pantalla.blit(img, img.get_rect(center=centro))