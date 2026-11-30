"""Clase Jugador: movimiento, límites de zona, disparos, vidas y bonus."""
import pygame

from config import (ANCHO_AVION, VEL_JUGADOR, VEL_BALA, CADENCIA, HITBOX_ESCALA,
                    MARGEN_IZQ, VIDAS_INICIALES, AMARILLO, ANCHO_BALA, ALTO_BALA,
                    INVULNERABLE, PARPADEO, PUNTOS_POR_NIVEL, MAX_VIDAS, DANO_SUPER,
                    SEPARACION_DOBLE, ANCHO_BALA_SUPER, ALTO_BALA_SUPER, TURBO_MULT, TURBO_DURACION,
                    TURBO_ENFRIAMIENTO, TURBO_VENTANA)


def tam_bala(b):
    """Tamaño de una bala del jugador: [x, y] normal, [x, y, daño] con daño>1 es súper."""
    if len(b) > 2 and b[2] > 1:
        return ANCHO_BALA_SUPER, ALTO_BALA_SUPER
    return ANCHO_BALA, ALTO_BALA


class Jugador:
    def __init__(self, nombre, img, zona, teclas, color):
        self.nombre = nombre
        self.img = img
        self.zona = zona            # Rect donde puede moverse (pantalla completa o mitad)
        self.teclas = teclas        # dict: arriba, abajo, izq, der, disparo (listas de teclas)
        self.color = color          # color del reemplazo si falta la imagen

        if img:
            self.w, self.h = img.get_size()
        else:
            self.w, self.h = ANCHO_AVION, 44

        # Aparece en el centro del lado izquierdo de su zona
        self.x = zona.left + MARGEN_IZQ + self.w / 2
        self.y = float(zona.centery)

        self.vidas = VIDAS_INICIALES
        self.puntos = 0
        self.balas = []             # cada bala: [x, y, daño]
        self.t_doble = 0.0          # segundos restantes de disparo doble
        self.t_super = 0.0          # segundos restantes de súper disparo
        self.enfriamiento = 0.0
        self.invulnerable = 0.0     # segundos restantes sin poder ser golpeado
        self.sonidos = []           # nombres de sonidos pendientes; Juego los reproduce y vacía
                # Turbo: doble toque rápido en una dirección
        self.reloj = 0.0
        self.t_turbo = 0.0                      # segundos restantes de turbo
        self.enfriamiento_turbo = 0.0           # segundos hasta poder usarlo otra vez
        self._pulsada_antes = {a: False for a in ("arriba", "abajo", "izq", "der")}
        self._ultimo_toque = {a: -10.0 for a in self._pulsada_antes}
        self.img_estela = None
        if img:                                 # copia translúcida para la estela del turbo
            self.img_estela = img.copy()

    # ---- estado ----
    @property
    def vivo(self):
        return self.vidas > 0

    @property
    def nivel(self):
        return self.puntos // PUNTOS_POR_NIVEL + 1

    def recibir_golpe(self):
        self.vidas = max(0, self.vidas - 1)
        self.invulnerable = INVULNERABLE
        if not self.vivo:
            self.balas.clear()

    def recoger(self, bonus):
        """Aplica un bonus (diccionario de TIPOS_BONUS)."""
        if bonus["nombre"] == "vida":
            self.vidas = min(MAX_VIDAS, self.vidas + 1)
        elif bonus["nombre"] == "doble":
            self.t_doble = bonus["duracion"]
        elif bonus["nombre"] == "super":
            self.t_super = bonus["duracion"]
        self.sonidos.append(bonus.get("sonido", "bonus"))

    @property
    def turbo_listo(self):
        """0.0 a 1.0: qué tan recargado está el turbo (1.0 = listo)."""
        total = TURBO_DURACION + TURBO_ENFRIAMIENTO
        return 1.0 - min(1.0, self.enfriamiento_turbo / total)

    def _detectar_turbo(self, pulsadas):
        """Activa el turbo si una dirección se pulsa dos veces seguidas con poca pausa."""
        for a in self._pulsada_antes:
            ahora = self._pulsada(pulsadas, a)
            if ahora and not self._pulsada_antes[a]:                # acaba de pulsarse
                rapido = self.reloj - self._ultimo_toque[a] <= TURBO_VENTANA
                if rapido and self.enfriamiento_turbo <= 0:
                    self.t_turbo = TURBO_DURACION
                    self.enfriamiento_turbo = TURBO_DURACION + TURBO_ENFRIAMIENTO
                    self._ultimo_toque[a] = -10.0                   # este doble toque ya se usó
                    self.sonidos.append("turbo")
                else:
                    self._ultimo_toque[a] = self.reloj
            self._pulsada_antes[a] = ahora    

    # ---- geometría ----
    @property
    def rect(self):
        r = pygame.Rect(0, 0, self.w, self.h)
        r.center = (round(self.x), round(self.y))
        return r

    @property
    def hitbox(self):
        r = pygame.Rect(0, 0, self.w * HITBOX_ESCALA[0], self.h * HITBOX_ESCALA[1])
        r.center = (round(self.x), round(self.y))
        return r

    # ---- lógica ----
    def _pulsada(self, pulsadas, accion):
        return any(pulsadas[k] for k in self.teclas[accion])

    def actualizar(self, dt, pulsadas):
        if not self.vivo:
            return
        self.invulnerable = max(0.0, self.invulnerable - dt)
        self.t_doble = max(0.0, self.t_doble - dt)
        self.t_super = max(0.0, self.t_super - dt)
        self.reloj += dt
        self.t_turbo = max(0.0, self.t_turbo - dt)
        self.enfriamiento_turbo = max(0.0, self.enfriamiento_turbo - dt)
        self._detectar_turbo(pulsadas)        

        dx = int(self._pulsada(pulsadas, "der")) - int(self._pulsada(pulsadas, "izq"))
        dy = int(self._pulsada(pulsadas, "abajo")) - int(self._pulsada(pulsadas, "arriba"))
        if dx and dy:                       # diagonal: misma velocidad que en recto
            dx *= 0.7071
            dy *= 0.7071

        vel = VEL_JUGADOR * (TURBO_MULT if self.t_turbo > 0 else 1.0)
        self.x += dx * vel * dt
        self.y += dy * vel * dt

        # Límites: el avión no puede salirse de su zona
        self.x = max(self.zona.left + self.w / 2, min(self.zona.right - self.w / 2, self.x))
        self.y = max(self.zona.top + self.h / 2, min(self.zona.bottom - self.h / 2, self.y))

        # Disparo con cadencia
        self.enfriamiento = max(0.0, self.enfriamiento - dt)
        if self._pulsada(pulsadas, "disparo") and self.enfriamiento <= 0:
            dano = DANO_SUPER if self.t_super > 0 else 1
            alturas = [self.y]
            if self.t_doble > 0:                    # disparo doble: dos balas paralelas
                alturas = [self.y - SEPARACION_DOBLE / 2, self.y + SEPARACION_DOBLE / 2]
            for y in alturas:
                self.balas.append([self.x + self.w / 2, y, dano])
            self.enfriamiento = CADENCIA
            self.sonidos.append("disparo")

        # Mover balas y quitar las que salen de la zona
        for b in self.balas:
            b[0] += VEL_BALA * dt
        self.balas = [b for b in self.balas if b[0] - tam_bala(b)[0] // 2 < self.zona.right]

    # ---- dibujo ----
    def dibujar(self, pantalla):
        if not self.vivo:
            return
        for b in self.balas:
            w, h = tam_bala(b)
            caja = (round(b[0]) - w // 2, round(b[1]) - h // 2, w, h)
            if w > ANCHO_BALA:                      # súper disparo: naranja con centro amarillo
                pygame.draw.rect(pantalla, (255, 120, 20), caja, border_radius=4)
                pygame.draw.rect(pantalla, AMARILLO, (caja[0] + 4, caja[1] + 3, w - 8, h - 6),
                                 border_radius=3)
            else:
                pygame.draw.rect(pantalla, AMARILLO, caja, border_radius=2)
        parpadeo_oculto = self.invulnerable > 0 and int(self.invulnerable / PARPADEO) % 2 == 0
        if parpadeo_oculto:
            return
        if self.t_turbo > 0:                         # estela: copias translúcidas detrás del avión
            for k, alfa in ((1, 110), (2, 70), (3, 35)):
                r = self.rect.move(-22 * k, 0)
                if self.img_estela:
                    self.img_estela.set_alpha(alfa)
                    pantalla.blit(self.img_estela, r)
                else:
                    pygame.draw.rect(pantalla, self.color, r, 2, border_radius=8)        
        if self.img:
            pantalla.blit(self.img, self.rect)
        else:
            pygame.draw.rect(pantalla, self.color, self.rect, border_radius=8)