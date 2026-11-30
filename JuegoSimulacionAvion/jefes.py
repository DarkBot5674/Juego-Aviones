import math

import pygame

from config import (JEFES, VIDA_EXTRA_POR_CICLO, HITBOX_JEFE, MARGEN_JEFE, VEL_ENTRADA_JEFE,
                    MEDIA_DISPARO_JEFE, ESPERA_DISPARO_JEFE_MIN, MEDIA_PAUSA_JEFE, AVISO_JEFE,
                    MAX_BALAS_DISPARO, ANGULO_DISPERSION, VEL_BALA_ENEMIGA, SEPARACION_BALAS_ENEMIGAS,
                    BLANCO, AMARILLO)
from utils import cargar_sprite
import distribuciones as dist


def _destello(img):
    d = img.copy()
    d.fill((110, 110, 110, 0), special_flags=pygame.BLEND_RGB_ADD)
    return d


def cargar_sprites_jefes(ancho):
    """Por cada jefe: (sprite, destello) mirando a la izquierda (los archivos ya vienen volteados)."""
    res = []
    for j in JEFES:
        img = cargar_sprite(j["archivo"], ancho)
        res.append((img, _destello(img)) if img else (None, None))
    return res


class Jefe:
    def __init__(self, numero, sprites, zona, ancho_aprox):
        """numero: 0 para el primer jefe de la partida, 1 para el segundo..."""
        self.indice = numero % len(JEFES)
        ciclo = numero // len(JEFES)
        self.datos = JEFES[self.indice]
        self.nombre = self.datos["nombre"]
        self.puntos = self.datos["puntos"]
        self.vida_max = round(self.datos["vida"] * (1 + VIDA_EXTRA_POR_CICLO * ciclo))
        self.vida = self.vida_max
        self.img, self.img_destello = sprites[self.indice]
        if self.img:
            self.w, self.h = self.img.get_size()
        else:
            self.w, self.h = ancho_aprox, round(ancho_aprox * 0.4)
        self.zona = zona
        self.x = zona.right + self.w / 2                  # entra por la derecha
        self.x_final = zona.right - self.w / 2 - MARGEN_JEFE
        self.y = float(zona.centery)
        self.y_destino = self.y
        self.pausa = 0.0
        self.destello = 0.0
        self.aviso = AVISO_JEFE
        self.t_disparo = 1.2
        self.t = 0.0

    @property
    def entrando(self):
        return self.x > self.x_final

    @property
    def fase2(self):
        return self.vida <= self.vida_max / 2

    @property
    def rect(self):
        r = pygame.Rect(0, 0, self.w, self.h)
        r.center = (round(self.x), round(self.y))
        return r

    @property
    def hitbox(self):
        r = pygame.Rect(0, 0, self.w * HITBOX_JEFE[0], self.h * HITBOX_JEFE[1])
        r.center = (round(self.x), round(self.y))
        return r

    def recibir_golpe(self, dano=1):
        self.vida -= dano
        self.destello = 0.08

    def actualizar(self, dt):
        """Mueve al jefe y devuelve la lista de balas nuevas [x, y, vy] (vacía casi siempre)."""
        self.t += dt
        self.aviso = max(0.0, self.aviso - dt)
        self.destello = max(0.0, self.destello - dt)
        if self.entrando:
            self.x = max(self.x_final, self.x - VEL_ENTRADA_JEFE * dt)
            return []
        # sube y baja: elige una altura uniforme en su zona y va hacia ella
        mitad = self.h / 2
        if abs(self.y - self.y_destino) < 3:
            self.pausa -= dt
            if self.pausa <= 0:
                self.y_destino = dist.uniforme(self.zona.top + mitad + 4, self.zona.bottom - mitad - 4)
                self.pausa = dist.exponencial(MEDIA_PAUSA_JEFE)
        else:
            paso = self.datos["vel_y"] * dt
            self.y += max(-paso, min(paso, self.y_destino - self.y))
        # disparo
        self.t_disparo -= dt
        if self.t_disparo > 0:
            return []
        media = MEDIA_DISPARO_JEFE * (0.7 if self.fase2 else 1.0)
        self.t_disparo = max(ESPERA_DISPARO_JEFE_MIN, dist.exponencial(media))
        if not dist.bernoulli(self.datos["p_disparo"]):
            return []
        n = min(MAX_BALAS_DISPARO + 2, self.datos["balas"] + (1 if self.fase2 else 0))
        balas = []
        for k in range(n):
            centro = k - (n - 1) / 2
            ang = math.radians(centro * ANGULO_DISPERSION)
            balas.append([self.x - self.w / 2, self.y + centro * SEPARACION_BALAS_ENEMIGAS,
                          VEL_BALA_ENEMIGA * math.sin(ang)])
        return balas

    def dibujar(self, pantalla):
        if self.img:
            pantalla.blit(self.img_destello if self.destello > 0 else self.img, self.rect)
        else:
            pygame.draw.rect(pantalla, (120, 60, 60), self.rect, border_radius=10)

    def dibujar_barra(self, pantalla, ui):
        """Barra de vida y nombre, arriba a la derecha de la zona."""
        ancho, alto = 260, 12
        x = self.zona.right - ancho - 12
        y = self.zona.top + 30
        ui.texto_der(self.nombre.upper(), ui.f_chica, AMARILLO, (self.zona.right - 12, self.zona.top + 8))
        pygame.draw.rect(pantalla, (30, 30, 30), (x - 2, y - 2, ancho + 4, alto + 4), border_radius=4)
        frac = max(0.0, self.vida / self.vida_max)
        color = (230, 60, 50) if self.fase2 else (90, 200, 90)
        pygame.draw.rect(pantalla, color, (x, y, round(ancho * frac), alto), border_radius=3)
        pygame.draw.rect(pantalla, BLANCO, (x - 2, y - 2, ancho + 4, alto + 4), 1, border_radius=4)