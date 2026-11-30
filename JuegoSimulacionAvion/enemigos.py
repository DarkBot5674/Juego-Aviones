
import math
import pygame

from config import (TIPOS_ENEMIGO, MEDIA_APARICION, ESPERA_MINIMA, HITBOX_ENEMIGO,
                    HISTORICO_OLEADA, INCREMENTO_VEL, MAX_MULT_VEL, FACTOR_MEDIA,
                    MEDIA_MINIMA, SEPARACION_OLEADA, ALTO, ESPERA_ZONA_CHICA, BALAS_EXTRA_CADA,
                    MAX_BALAS_DISPARO, SEPARACION_BALAS_ENEMIGAS, ANGULO_DISPERSION,
                    VEL_BALA_ENEMIGA, ANCHO_BALA_ENEMIGA,ALTO_BALA_ENEMIGA, MEDIA_DISPARO_ENEMIGO, 
                    ESPERA_DISPARO_MIN, JEFE_CADA_NIVELES, ESPERA_TRAS_JEFE)
from jefes import Jefe
from utils import cargar_sprite
import distribuciones as dist


def _destello(img):
    """Copia aclarada del sprite, se muestra un instante cuando recibe un disparo."""
    d = img.copy()
    d.fill((110, 110, 110, 0), special_flags=pygame.BLEND_RGB_ADD)
    return d


def cargar_sprites_enemigos():
    """Por cada tipo: (sprite, sprite_destello), volteados para mirar a la izquierda.
    Si falta el archivo, (None, None)."""
    sprites = []
    for t in TIPOS_ENEMIGO:
        img = cargar_sprite(t["archivo"], t["ancho"])
        if img:
            img = pygame.transform.flip(img, True, False)
            sprites.append((img, _destello(img)))
        else:
            sprites.append((None, None))
    return sprites


class Enemigo:
    def __init__(self, indice_tipo, img, img_destello, x, y):
        self.indice_tipo = indice_tipo
        self.tipo = TIPOS_ENEMIGO[indice_tipo]
        self.img = img
        self.img_destello = img_destello
        if img:
            self.w, self.h = img.get_size()
        else:
            self.w, self.h = self.tipo["ancho"], round(self.tipo["ancho"] * 0.4)
        self.x = x
        self.y = y
        self.vida = self.tipo["vida"]
        self.destello = 0.0
        self.t_disparo = max(ESPERA_DISPARO_MIN, dist.exponencial(MEDIA_DISPARO_ENEMIGO))

    @property
    def rect(self):
        r = pygame.Rect(0, 0, self.w, self.h)
        r.center = (round(self.x), round(self.y))
        return r

    @property
    def hitbox(self):
        r = pygame.Rect(0, 0, self.w * HITBOX_ENEMIGO[0], self.h * HITBOX_ENEMIGO[1])
        r.center = (round(self.x), round(self.y))
        return r

    def recibir_golpe(self, dano=1):
        self.vida -= dano
        self.destello = 0.08

    def actualizar(self, dt, mult_vel=1.0):
        self.x -= self.tipo["velocidad"] * mult_vel * dt      # avanza hacia la izquierda
        self.destello = max(0.0, self.destello - dt)

    def dibujar(self, pantalla):
        if self.img:
            usar = self.img_destello if self.destello > 0 else self.img
            pantalla.blit(usar, self.rect)
        else:
            pygame.draw.rect(pantalla, self.tipo["color"], self.rect, border_radius=8)


class Generador:
    """Genera y mueve las oleadas de enemigos de una zona (una por jugador)."""

    def __init__(self, zona, sprites, nivel=1, sprites_jefe = None):
        self.zona = zona
        self.sprites = sprites
        self.sprites_jefe = sprites_jefe
        self.jefe = None
        self.jefes_aparecidos = 0
        self.ultimo_nivel_jefe = 0
        self.enemigos = []
        self.balas = []              # disparos enemigos: [x, y, velocidad vertical]
        self.sonidos = []            # sonidos pendientes; Juego los reproduce y vacía
        self.dispara = True          # False desactiva los disparos (útil para pruebas)
        self.limites_tipo = dist.limites_acumulados([t["prob"] for t in TIPOS_ENEMIGO])
        self.cambiar_nivel(nivel)
        self.espera = self._nueva_espera()

    def cambiar_nivel(self, nivel):
        """Ajusta la tabla histórica de oleadas y la velocidad al nivel indicado."""
        self.nivel = nivel
        if (self.sprites_jefe is not None and nivel % JEFE_CADA_NIVELES == 0
                and nivel != self.ultimo_nivel_jefe and self.jefe is None):
            self._aparecer_jefe()
        datos = HISTORICO_OLEADA[min(nivel, max(HISTORICO_OLEADA))]        
        self.cantidades, self.limites_oleada = dist.tabla_historica(datos)
        self.mult_vel = min(MAX_MULT_VEL, 1 + INCREMENTO_VEL * (nivel - 1))

    def _aparecer_jefe(self):
        self.ultimo_nivel_jefe = self.nivel
        self.jefe = Jefe(self.jefes_aparecidos, self.sprites_jefe, self.zona,
                         round(self.zona.height * 0.8))
        self.jefes_aparecidos += 1
        self.sonidos.append("jefe_aviso")

    def jefe_derrotado(self):
        """Quita al jefe y reanuda las oleadas normales tras una pausa."""
        self.jefe = None
        self.espera = ESPERA_TRAS_JEFE

    def _nueva_espera(self):
        media = max(MEDIA_MINIMA, MEDIA_APARICION * FACTOR_MEDIA ** (self.nivel - 1))
        if self.zona.height < ALTO:          # zona chica (2P): menos oleadas para no llenarla
            media *= ESPERA_ZONA_CHICA
        return max(ESPERA_MINIMA, dist.exponencial(media))

    def _crear_oleada(self):
        cantidad = dist.historico(self.cantidades, self.limites_oleada)   # cuántos salen
        desplazamiento = 0.0                  # los de una oleada entran en fila, sin encimarse
        for _ in range(cantidad):
            i = dist.discreta(self.limites_tipo)                          # tipo de enemigo
            img, destello = self.sprites[i]
            ancho = TIPOS_ENEMIGO[i]["ancho"]
            alto = img.get_height() if img else round(ancho * 0.4)
            # altura uniforme entre los bordes de la zona, dejando espacio para el sprite
            y = dist.uniforme(self.zona.top + alto / 2, self.zona.bottom - alto / 2)
            x = self.zona.right + desplazamiento + ancho / 2              # fuera, lado derecho
            self.enemigos.append(Enemigo(i, img, destello, x, y))
            desplazamiento += ancho + SEPARACION_OLEADA

    def actualizar(self, dt):
        if self.jefe is None:                    # mientras hay jefe no salen oleadas nuevas
            self.espera -= dt
            if self.espera <= 0:
                self._crear_oleada()
                self.espera = self._nueva_espera()
        else:
            nuevas = self.jefe.actualizar(dt)
            if self.dispara:
                self.balas.extend(nuevas)
                if nuevas:
                    self.sonidos.append("disparo_enemigo")

        for e in self.enemigos:
            e.actualizar(dt, self.mult_vel)
            if self.dispara and e.vida > 0:
                e.t_disparo -= dt
                if e.t_disparo <= 0:                     # le toca intentar un disparo
                    e.t_disparo = max(ESPERA_DISPARO_MIN, dist.exponencial(MEDIA_DISPARO_ENEMIGO))
                    visible = e.x - e.w / 2 < self.zona.right
                    if visible and dist.bernoulli(e.tipo.get("p_disparo", 0.3)):
                        n = min(MAX_BALAS_DISPARO,
                                e.tipo.get("balas", 1) + (self.nivel - 1) // BALAS_EXTRA_CADA)
                        for k in range(n):               # abanico: cada bala sale con su ángulo
                            centro = k - (n - 1) / 2
                            ang = math.radians(centro * ANGULO_DISPERSION)
                            dy = centro * SEPARACION_BALAS_ENEMIGAS
                            self.balas.append([e.x - e.w / 2, e.y + dy,
                                               VEL_BALA_ENEMIGA * math.sin(ang)])
                        self.sonidos.append("disparo_enemigo")
        for b in self.balas:
            vy = b[2] if len(b) > 2 else 0.0
            b[0] -= VEL_BALA_ENEMIGA * math.sqrt(max(0.0, 1 - (vy / VEL_BALA_ENEMIGA) ** 2)) * dt
            b[1] += vy * dt
        self.balas = [b for b in self.balas
                      if b[0] + ANCHO_BALA_ENEMIGA > self.zona.left
                      and self.zona.top - 20 < b[1] < self.zona.bottom + 20]   # no salen de su zona
        # fuera de pantalla por la izquierda o sin vida
        self.enemigos = [e for e in self.enemigos
                         if e.x + e.w / 2 > self.zona.left and e.vida > 0]


    def dibujar(self, pantalla):
        for e in self.enemigos:
            e.dibujar(pantalla)
        if self.jefe:
            self.jefe.dibujar(pantalla)
        for b in self.balas:
            bx, by = b[0], b[1]
            r = pygame.Rect(0, 0, ANCHO_BALA_ENEMIGA, ALTO_BALA_ENEMIGA)
            r.center = (round(bx), round(by))
            pygame.draw.rect(pantalla, (230, 50, 40), r, border_radius=3)
            pygame.draw.rect(pantalla, (255, 220, 120), r.inflate(-8, -4), border_radius=2)