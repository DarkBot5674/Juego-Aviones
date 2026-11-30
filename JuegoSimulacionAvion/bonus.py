import math

import pygame

from config import (TIPOS_BONUS, MEDIA_BONUS, ESPERA_BONUS_MIN, VEL_CAIDA_BONUS, RADIO_BONUS,
                    BLANCO, NEGRO_PURO)
import distribuciones as dist


class Bonus:
    def __init__(self, indice, x, y):
        self.tipo = TIPOS_BONUS[indice]
        self.x = x
        self.y = y
        self.t = 0.0

    @property
    def rect(self):
        r = pygame.Rect(0, 0, RADIO_BONUS * 2, RADIO_BONUS * 2)
        r.center = (round(self.x), round(self.y))
        return r

    def actualizar(self, dt):
        self.y += VEL_CAIDA_BONUS * dt
        self.t += dt

    def dibujar(self, pantalla, fuente):
        centro = (round(self.x), round(self.y))
        pulso = round(3 * abs(math.sin(self.t * 5)))             # late para llamar la atención
        pygame.draw.circle(pantalla, NEGRO_PURO, (centro[0] + 3, centro[1] + 4), RADIO_BONUS + pulso)
        pygame.draw.circle(pantalla, self.tipo["color"], centro, RADIO_BONUS + pulso)
        pygame.draw.circle(pantalla, BLANCO, centro, RADIO_BONUS + pulso, 3)
        s = fuente.render(self.tipo["etiqueta"], True, BLANCO)
        pantalla.blit(s, s.get_rect(center=centro))


class GeneradorBonus:
    """Bonus de una zona (uno por jugador)."""

    def __init__(self, zona):
        self.zona = zona
        self.items = []
        self.limites = dist.limites_acumulados([t["prob"] for t in TIPOS_BONUS])
        self.espera = self._nueva_espera()

    def _nueva_espera(self):
        return max(ESPERA_BONUS_MIN, dist.exponencial(MEDIA_BONUS))

    def _crear(self, x, y):
        x = max(self.zona.left + RADIO_BONUS, min(self.zona.right - RADIO_BONUS, x))
        self.items.append(Bonus(dist.discreta(self.limites), x, y))

    def soltar(self, x, y):
        """Un enemigo destruido suelta un bonus en su posición."""
        self._crear(x, y)

    def actualizar(self, dt):
        self.espera -= dt
        if self.espera <= 0:
            x = dist.uniforme(self.zona.left + RADIO_BONUS, self.zona.right - RADIO_BONUS)
            self._crear(x, self.zona.top - RADIO_BONUS)             # entra por arriba
            self.espera = self._nueva_espera()
        for b in self.items:
            b.actualizar(dt)
        self.items = [b for b in self.items if b.y - RADIO_BONUS < self.zona.bottom]

    def dibujar(self, pantalla, fuente):
        for b in self.items:
            b.dibujar(pantalla, fuente)