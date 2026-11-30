import pygame
import random
from config import (ANCHO_BALA_ENEMIGA, ALTO_BALA_ENEMIGA, FACTOR_EXPLOSION, PROB_BONUS_AL_MATAR)
from efectos import Explosion
from jugador import tam_bala
import distribuciones as dist


def _rect_bala(b):
    w, h = tam_bala(b)
    return pygame.Rect(round(b[0]) - w // 2, round(b[1]) - h // 2, w, h)


def _rect_bala_enemiga(b):
    r = pygame.Rect(0, 0, ANCHO_BALA_ENEMIGA, ALTO_BALA_ENEMIGA)
    r.center = (round(b[0]), round(b[1]))
    return r


def _golpear(jugador, generador, explosiones, frames):
    """El jugador pierde una vida. Si era la última, explota y se limpia su zona."""
    jugador.recibir_golpe()
    jugador.sonidos.append("golpe")
    if not jugador.vivo:
        explosiones.append(Explosion(jugador.x, jugador.y, frames,
                                     round(jugador.w * FACTOR_EXPLOSION * 1.3)))
        for otro in generador.enemigos:
            otro.vida = 0
        generador.balas.clear()
        generador.jefe = None        

def _jefe_destruido(jugador, generador, explosiones, frames, bonus):
    """Puntos, explosión múltiple, dos bonus de botín y reanudar las oleadas."""
    jefe = generador.jefe
    jugador.puntos += jefe.puntos
    rng = random.Random()                     # solo estético: no altera las distribuciones
    for k in range(7):
        ex = jefe.x + rng.uniform(-jefe.w * 0.4, jefe.w * 0.4)
        ey = jefe.y + rng.uniform(-jefe.h * 0.4, jefe.h * 0.4)
        explosiones.append(Explosion(ex, ey, frames, round(jefe.w * rng.uniform(0.3, 0.5))))
    jugador.sonidos.append("jefe_derrotado")
    if bonus is not None:
        bonus.soltar(jefe.x, jefe.y - 30)
        bonus.soltar(jefe.x, jefe.y + 30)
    generador.balas.clear()
    generador.jefe_derrotado()

def resolver(jugador, generador, explosiones, frames, bonus=None):
    """Aplica los choques de un jugador con lo que hay en su zona.
    Los sonidos se dejan en jugador.sonidos para que Juego los reproduzca."""
    if not jugador.vivo:
        return

    # 1) Balas contra enemigos: cada bala quita su daño; al llegar a 0 suma puntos
    for e in generador.enemigos:
        if e.vida <= 0:
            continue
        hb = e.hitbox
        for b in jugador.balas:
            if hb.colliderect(_rect_bala(b)):
                jugador.balas.remove(b)
                e.recibir_golpe(b[2] if len(b) > 2 else 1)
                if e.vida <= 0:
                    jugador.puntos += e.tipo["puntos"]
                    explosiones.append(Explosion(e.x, e.y, frames, round(e.w * FACTOR_EXPLOSION)))
                    jugador.sonidos.append("explosion")
                    # Bernoulli: ¿este enemigo suelta un bonus?
                    if bonus is not None and dist.bernoulli(PROB_BONUS_AL_MATAR):
                        bonus.soltar(e.x, e.y)
                else:
                    jugador.sonidos.append("impacto")
                break
    # 1b) Balas contra el jefe
    jefe = generador.jefe
    if jefe is not None and not jefe.entrando:
        hb = jefe.hitbox
        for b in jugador.balas[:]:
            if hb.colliderect(_rect_bala(b)):
                jugador.balas.remove(b)
                jefe.recibir_golpe(b[2] if len(b) > 2 else 1)
                jugador.sonidos.append("impacto")
                if jefe.vida <= 0:
                    _jefe_destruido(jugador, generador, explosiones, frames, bonus)
                    break
    # 2) Enemigos contra el jugador: pierde una vida (y queda invulnerable un momento)
    if jugador.invulnerable <= 0:
        hj = jugador.hitbox
        for e in generador.enemigos:
            if e.vida > 0 and e.hitbox.colliderect(hj):
                e.vida = 0
                explosiones.append(Explosion(e.x, e.y, frames, round(e.w * FACTOR_EXPLOSION)))
                jugador.sonidos.append("explosion")
                _golpear(jugador, generador, explosiones, frames)
                break

    # 2b) Chocar con el jefe también cuesta una vida (el jefe no recibe daño)
    if jugador.vivo and jugador.invulnerable <= 0 and generador.jefe is not None:
        if generador.jefe.hitbox.colliderect(jugador.hitbox):
            _golpear(jugador, generador, explosiones, frames)
            
    # 3) Disparos enemigos contra el jugador (con invulnerabilidad lo atraviesan)
    if jugador.vivo and jugador.invulnerable <= 0:
        hj = jugador.hitbox
        for b in generador.balas:
            if hj.colliderect(_rect_bala_enemiga(b)):
                generador.balas.remove(b)
                _golpear(jugador, generador, explosiones, frames)
                break

    # 4) Bonus: se recogen al tocarlos
    if bonus is not None and jugador.vivo:
        zona_av = jugador.rect
        for b in bonus.items[:]:
            if zona_av.colliderect(b.rect):
                bonus.items.remove(b)
                jugador.recoger(b.tipo)

    generador.enemigos = [e for e in generador.enemigos if e.vida > 0]