import math
import sys
import pygame
from config import (ANCHO, ALTO, AREA_X, AREA_ANCHO, FPS, MAX_NOMBRE, ANCHO_AVION, BLANCO, GRIS, AMARILLO, RETRASO_FIN, DURACION_AVISO_NIVEL, ANCHO_MINI_AVION, ANCHO_JEFE, ANCHO_JEFE_2P)
from utils import cargar_sprite
from jugador import Jugador
from pantallas import Pantallas
from enemigos import Generador, cargar_sprites_enemigos
from jefes import cargar_sprites_jefes
from efectos import cargar_frames_explosion
from sonidos import Sonidos
from escenario import Escenario
from bonus import GeneradorBonus
import colisiones
import historial


class Juego:
    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 2, 512)    # buffer chico = menos retraso en los sonidos
        pygame.init()
        pygame.display.set_caption("Batalla de Aviones")
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO), pygame.SCALED | pygame.RESIZABLE)
        self.reloj = pygame.time.Clock()

        self.ui = Pantallas(self.pantalla)
        self.spr_jugador1 = cargar_sprite("jugador1.png", ANCHO_AVION)
        self.spr_jugador2 = cargar_sprite("jugador2.png", ANCHO_AVION)
        self.spr_enemigos = cargar_sprites_enemigos()
        self.mini = [cargar_sprite("jugador1.png", ANCHO_MINI_AVION),    # iconos de vidas
                     cargar_sprite("jugador2.png", ANCHO_MINI_AVION)]
        self.frames_exp = cargar_frames_explosion()
        self.sonidos = Sonidos()
        self.escenario = Escenario()

        self.estado = "bienvenida"   # bienvenida -> menu -> nombre -> jugando -> fin -> historial
        self.t_inicio = pygame.time.get_ticks()
        self.modo = 1                # 1 o 2 jugadores
        self.nombres = []
        self.texto_nombre = ""
        self.jugadores = []
        self.generadores = []        # uno por jugador (cada zona tiene sus propios enemigos)
        self.explosiones = []        # una lista por jugador
        self.bonus = []
        self.avisos = []             # segundos restantes del cartel "NIVEL n" de cada jugador
        self.t_fin = 0.0             # tiempo transcurrido desde que murieron todos
        self.registros = []          # mejores puntajes que muestra la pantalla de historial
        self.recientes = []          # (nombre, puntos) de la partida que acaba de terminar
        self.sel = 0                 # botón seleccionado en el menú (0=1P, 1=2P, 2=historial)

    # ---------- eventos ----------
    def eventos(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # M silencia / activa el sonido (menos al escribir el nombre)
            if (e.type == pygame.KEYDOWN and e.key == pygame.K_m and self.estado != "nombre"):
                self.sonidos.alternar_silencio()
                continue

            if self.estado == "bienvenida":
                # se ignora la entrada los primeros 800 ms para no saltarse la pantalla
                if pygame.time.get_ticks() - self.t_inicio > 800:
                    if e.type == pygame.KEYDOWN or (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1):
                        self.ir_a("menu")

            elif self.estado == "menu":
                if e.type == pygame.MOUSEMOTION:
                    for i, r in enumerate(self.ui.botones):
                        if r.collidepoint(e.pos):
                            self.sel = i
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    for i, r in enumerate(self.ui.botones):
                        if r.collidepoint(e.pos):
                            self.elegir(i)
                elif e.type == pygame.KEYDOWN:
                    if e.key in (pygame.K_UP, pygame.K_w):
                        self.sel = (self.sel - 1) % 3
                    elif e.key in (pygame.K_DOWN, pygame.K_s):
                        self.sel = (self.sel + 1) % 3
                    elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        self.elegir(self.sel)
                    elif e.key == pygame.K_1:
                        self.elegir(0)
                    elif e.key == pygame.K_2:
                        self.elegir(1)
                    elif e.key == pygame.K_h:
                        self.elegir(2)
                    elif e.key == pygame.K_ESCAPE:           # regresar a la portada
                        self.ir_a("bienvenida")
                        self.t_inicio = pygame.time.get_ticks()

            elif self.estado == "nombre":
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_RETURN:
                        self.confirmar_nombre()
                    elif e.key == pygame.K_BACKSPACE:
                        self.texto_nombre = self.texto_nombre[:-1]
                    elif e.key == pygame.K_ESCAPE:
                        self.ir_a("menu")
                    elif e.unicode and e.unicode.isprintable() and len(self.texto_nombre) < MAX_NOMBRE:
                        self.texto_nombre += e.unicode

            elif self.estado == "jugando":
                if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                    self.ir_a("bienvenida")
                    self.t_inicio = pygame.time.get_ticks()

            elif self.estado == "fin":
                if e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                    self.abrir_historial(self.recientes)      # el historial sale solo al terminar

            elif self.estado == "historial":
                if e.type == pygame.MOUSEBUTTONDOWN or (
                        e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_ESCAPE)):
                    self.recientes = []
                    self.ir_a("menu")

    def ir_a(self, estado):
        """Cambia de pantalla con el sonido de menú."""
        self.estado = estado
        self.sonidos.reproducir("menu")

    def elegir(self, i):
        """Ejecuta la opción i del menú."""
        self.sel = i
        if i == 0:
            self.iniciar_captura(1)
        elif i == 1:
            self.iniciar_captura(2)
        else:
            self.abrir_historial()

    def abrir_historial(self, recientes=()):
        self.registros = historial.mejores()
        self.recientes = list(recientes)
        self.ir_a("historial")

    def iniciar_captura(self, modo):
        self.modo = modo
        self.nombres = []
        self.texto_nombre = ""
        self.ir_a("nombre")

    def confirmar_nombre(self):
        nombre = self.texto_nombre.strip()
        if not nombre:
            return
        self.nombres.append(nombre)
        self.texto_nombre = ""
        if len(self.nombres) == self.modo:
            self.iniciar_partida()

    # ---------- partida ----------
    def iniciar_partida(self):
        if self.modo == 1:
            zona = pygame.Rect(AREA_X, 0, AREA_ANCHO, ALTO)
            teclas = {
                "arriba": [pygame.K_w, pygame.K_UP],
                "abajo": [pygame.K_s, pygame.K_DOWN],
                "izq": [pygame.K_a, pygame.K_LEFT],
                "der": [pygame.K_d, pygame.K_RIGHT],
                "disparo": [pygame.K_SPACE],
            }
            self.jugadores = [Jugador(self.nombres[0], self.spr_jugador1, zona, teclas, (80, 140, 70))]
        else:
            zona1 = pygame.Rect(AREA_X, 0, AREA_ANCHO, ALTO // 2)
            zona2 = pygame.Rect(AREA_X, ALTO // 2, AREA_ANCHO, ALTO // 2)
            teclas1 = {
                "arriba": [pygame.K_w], "abajo": [pygame.K_s],
                "izq": [pygame.K_a], "der": [pygame.K_d],
                "disparo": [pygame.K_SPACE],
            }
            teclas2 = {
                "arriba": [pygame.K_UP], "abajo": [pygame.K_DOWN],
                "izq": [pygame.K_LEFT], "der": [pygame.K_RIGHT],
                "disparo": [pygame.K_RETURN, pygame.K_RCTRL],
            }
            self.jugadores = [
                Jugador(self.nombres[0], self.spr_jugador1, zona1, teclas1, (80, 140, 70)),
                Jugador(self.nombres[1], self.spr_jugador2, zona2, teclas2, (130, 80, 190)),
            ]
        spr_jefes = cargar_sprites_jefes(ANCHO_JEFE if self.modo == 1 else ANCHO_JEFE_2P)
        self.generadores = [Generador(j.zona, self.spr_enemigos, sprites_jefe=spr_jefes)
                            for j in self.jugadores]        
        self.explosiones = [[] for _ in self.jugadores]
        self.bonus = [GeneradorBonus(j.zona) for j in self.jugadores]
        self.avisos = [0.0 for _ in self.jugadores]
        self.t_fin = 0.0
        self.ir_a("jugando")

    def actualizar(self, dt):
        if self.estado == "jugando":                 # pista según la pantalla
            self.sonidos.musica("juego")
        elif self.estado in ("bienvenida", "menu", "nombre", "historial"):
            self.sonidos.musica("menu")
        else:                                        # pantalla de fin: solo suena el game over
            self.sonidos.musica(None)
        if self.estado != "jugando":
            return
        self.escenario.actualizar(dt)
        pulsadas = pygame.key.get_pressed()
        for i, (j, g, ex, bn) in enumerate(zip(self.jugadores, self.generadores,
                                               self.explosiones, self.bonus)):
            j.actualizar(dt, pulsadas)
            if j.vivo:
                g.actualizar(dt)
                bn.actualizar(dt)
            colisiones.resolver(j, g, ex, self.frames_exp, bn)
            for nombre in j.sonidos + g.sonidos:     # sonidos del jugador, colisiones y enemigos
                self.sonidos.reproducir(nombre)
            j.sonidos.clear()
            g.sonidos.clear()

            # Subida de nivel: más enemigos por oleada y más velocidad
            if j.vivo and j.nivel != g.nivel:
                g.cambiar_nivel(j.nivel)
                self.avisos[i] = DURACION_AVISO_NIVEL
                self.sonidos.reproducir("nivel")
            self.avisos[i] = max(0.0, self.avisos[i] - dt)

            for x in ex:
                x.actualizar(dt)
            ex[:] = [x for x in ex if not x.terminada]

        # Fin de la partida cuando todos murieron (con una pausa para ver la explosión)
        if not any(j.vivo for j in self.jugadores):
            if self.t_fin == 0.0:
                self.sonidos.reproducir("gameover")
            self.t_fin += dt
            if self.t_fin >= RETRASO_FIN:
                historial.guardar_partida(self.modo, self.jugadores)   # se guarda una sola vez
                self.recientes = [(historial._limpiar(j.nombre), j.puntos) for j in self.jugadores]
                self.estado = "fin"

    # ---------- dibujo ----------
    def dibujar(self):
        if self.estado == "bienvenida":
            self.ui.bienvenida()
        elif self.estado == "menu":
            self.ui.menu(self.sel)
        elif self.estado == "nombre":
            self.ui.nombre(self.modo, len(self.nombres) + 1, self.texto_nombre)
        elif self.estado == "jugando":
            self.dibujar_juego()
        elif self.estado == "fin":
            self.ui.fin(self.modo, self.jugadores)
        elif self.estado == "historial":
            self.ui.historial(self.registros, self.recientes)
        pygame.display.flip()

    def dibujar_juego(self):
        self.escenario.dibujar(self.pantalla)
        for i, (j, g, ex, bn) in enumerate(zip(self.jugadores, self.generadores,
                                               self.explosiones, self.bonus)):
            self.pantalla.set_clip(j.zona)          # cada jugador dibuja solo en su zona
            g.dibujar(self.pantalla)
            bn.dibujar(self.pantalla, self.ui.f_chica)
            j.dibujar(self.pantalla)
            for x in ex:
                x.dibujar(self.pantalla)
            self.dibujar_hud(i, j)
            if self.avisos[i] > 0 and j.vivo:       # cartel al subir de nivel
                self.ui.texto(f"NIVEL {j.nivel}", self.ui.f_grande, AMARILLO,
                              (j.zona.centerx, j.zona.top + 70))
            if g.jefe is not None and j.vivo:
                g.jefe.dibujar_barra(self.pantalla, self.ui)
                if g.jefe.aviso > 0 and int(g.jefe.aviso * 4) % 2 == 0:     # cartel parpadeante
                    self.ui.texto("¡¡ ADVERTENCIA !!", self.ui.f_grande, (240, 70, 60),
                                  (j.zona.centerx, j.zona.top + 115))
            if not j.vivo and not ex:               # eliminado: se espera a que acabe su explosión
                self.ui.texto("GAME OVER", self.ui.f_grande, AMARILLO, j.zona.center)
        self.pantalla.set_clip(None)

        if self.modo == 2:                           # línea divisoria
            pygame.draw.line(self.pantalla, BLANCO, (AREA_X, ALTO // 2),
                             (AREA_X + AREA_ANCHO, ALTO // 2), 3)
        self.ui.barras()                             # bordes negros laterales
        estado_sonido = "OFF" if self.sonidos.silencio else "ON"
        self.ui.texto_der(f"M: sonido {estado_sonido}", self.ui.f_chica, GRIS,
                          (AREA_X + AREA_ANCHO - 10, ALTO - 6))

    def dibujar_hud(self, i, j):
        """Nombre, nivel y puntos en texto; las vidas como iconos de avión."""
        x, y = j.zona.left + 12, j.zona.top + 8
        self.ui.texto_izq(f"{j.nombre}   Nivel: {j.nivel}   Pts: {j.puntos}",
                          self.ui.f_chica, BLANCO, (x, y))
        icono = self.mini[i] if i < len(self.mini) else None
        if icono:
            for k in range(j.vidas):
                self.pantalla.blit(icono, (x + k * (icono.get_width() + 8), y + 28))
        else:                                        # sin imagen: texto
            self.ui.texto_izq(f"Vidas: {j.vidas}", self.ui.f_chica, BLANCO, (x, y + 28))

        activos = []                                 # bonus temporales con su tiempo restante
        if j.t_doble > 0:
            activos.append(f"DOBLE {math.ceil(j.t_doble)}s")
        if j.t_super > 0:
            activos.append(f"SUPER {math.ceil(j.t_super)}s")
        if activos:
            self.ui.texto_izq("   ".join(activos), self.ui.f_chica, AMARILLO, (x, y + 56))   
        # medidor del turbo: se llena mientras se recarga; celeste cuando está listo
        listo = j.turbo_listo
        pygame.draw.rect(self.pantalla, (30, 30, 30), (x, y + 84, 64, 8), border_radius=3)
        pygame.draw.rect(self.pantalla, (80, 220, 255) if listo >= 1 else (120, 130, 140),
                         (x, y + 84, round(64 * listo), 8), border_radius=3)
        self.ui.texto_izq("TURBO", self.ui.f_chica, BLANCO, (x + 72, y + 80))

    def correr(self):
        while True:
            dt = min(self.reloj.tick(FPS) / 1000.0, 0.05)  # tope evita saltos si la ventana se congela
            self.eventos()
            self.actualizar(dt)
            self.dibujar()