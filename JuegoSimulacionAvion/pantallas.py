"""Pantallas de menú: bienvenida, selección de modo, historial, nombre y fin."""
import pygame

from config import (ANCHO, ALTO, AREA_X, AREA_ANCHO, BLANCO, NEGRO, AMARILLO, GRIS, NARANJA,
                    AZUL_OSCURO, NEGRO_PURO)
from utils import cargar_imagen

FUENTES = "dejavusansmono,monospace,consolas"
ROJO_BOTON = (190, 55, 20)


class Pantallas:
    def __init__(self, pantalla):
        self.pantalla = pantalla

        self.f_grande = pygame.font.SysFont(FUENTES, 36, bold=True)
        self.f_normal = pygame.font.SysFont(FUENTES, 26)
        self.f_chica = pygame.font.SysFont(FUENTES, 20)

        self.img_inicio = cargar_imagen("inicio.png", (ANCHO, ALTO))
        self.img_menu = cargar_imagen("menu.png", (ANCHO, ALTO))

        # Botones del menú, en el orden en que se recorren con el teclado
        self.btn_1p = pygame.Rect(0, 0, 360, 66)
        self.btn_2p = pygame.Rect(0, 0, 360, 66)
        self.btn_hist = pygame.Rect(0, 0, 360, 66)
        self.btn_1p.center = (ANCHO // 2, 225)
        self.btn_2p.center = (ANCHO // 2, 305)
        self.btn_hist.center = (ANCHO // 2, 385)
        self.botones = [self.btn_1p, self.btn_2p, self.btn_hist]
        self.etiquetas = ["1 PLAYER", "2 PLAYER", "HISTORIAL"]

    # ---------- utilidades ----------
    def texto(self, txt, fuente, color, centro):
        s = fuente.render(txt, True, color)
        self.pantalla.blit(s, s.get_rect(center=centro))

    def texto_sombra(self, txt, fuente, color, centro, desp=3):
        """Texto con sombra negra: se lee bien sobre cualquier fondo."""
        self.texto(txt, fuente, NEGRO_PURO, (centro[0] + desp, centro[1] + desp))
        self.texto(txt, fuente, color, centro)

    def texto_izq(self, txt, fuente, color, pos):
        self.pantalla.blit(fuente.render(txt, True, color), pos)

    def texto_der(self, txt, fuente, color, pos):
        """Texto alineado a la derecha; pos es la esquina inferior derecha."""
        s = fuente.render(txt, True, color)
        self.pantalla.blit(s, s.get_rect(bottomright=pos))

    def barras(self):
        """Bordes negros laterales (estilo retro). La zona de juego mide AREA_ANCHO."""
        pygame.draw.rect(self.pantalla, NEGRO_PURO, (0, 0, AREA_X, ALTO))
        pygame.draw.rect(self.pantalla, NEGRO_PURO, (AREA_X + AREA_ANCHO, 0, AREA_X, ALTO))

    def fondo(self, img):
        if img:
            self.pantalla.blit(img, (0, 0))
        else:
            self.pantalla.fill(NEGRO)
            for i in range(0, ALTO, 6):
                c = 10 + i // 14
                pygame.draw.line(self.pantalla, (c, c + 4, c + 20), (0, i), (ANCHO, i))
            self.barras()

    @staticmethod
    def _chaflan(r, c):
        """Rectángulo con las esquinas cortadas en diagonal (aspecto pixelado)."""
        return [(r.left + c, r.top), (r.right - c, r.top), (r.right, r.top + c),
                (r.right, r.bottom - c), (r.right - c, r.bottom), (r.left + c, r.bottom),
                (r.left, r.bottom - c), (r.left, r.top + c)]

    def boton(self, rect, txt, activo):
        """Botón estilo arcade: esquinas cortadas, doble borde, sombra y flechas parpadeantes."""
        pygame.draw.polygon(self.pantalla, NEGRO_PURO, self._chaflan(rect.move(5, 6), 12))
        fondo, borde, interior = ((ROJO_BOTON, AMARILLO, NARANJA) if activo
                                  else (AZUL_OSCURO, NARANJA, (70, 50, 110)))
        pygame.draw.polygon(self.pantalla, fondo, self._chaflan(rect, 12))
        pygame.draw.polygon(self.pantalla, borde, self._chaflan(rect, 12), 4)
        pygame.draw.polygon(self.pantalla, interior, self._chaflan(rect.inflate(-16, -16), 6), 2)
        self.texto_sombra(txt, self.f_grande, AMARILLO if activo else BLANCO, rect.center)
        if activo and (pygame.time.get_ticks() // 350) % 2 == 0:     # flechas a los lados
            y = rect.centery
            x = rect.left - 18
            pygame.draw.polygon(self.pantalla, AMARILLO, [(x - 18, y - 13), (x - 18, y + 13), (x, y)])
            x = rect.right + 18
            pygame.draw.polygon(self.pantalla, AMARILLO, [(x + 18, y - 13), (x + 18, y + 13), (x, y)])

    def panel(self, rect, alfa=185):
        """Rectángulo oscuro semitransparente para que el texto se lea sobre la imagen."""
        s = pygame.Surface(rect.size, pygame.SRCALPHA)
        s.fill((8, 8, 26, alfa))
        self.pantalla.blit(s, rect.topleft)
        pygame.draw.rect(self.pantalla, NARANJA, rect, 3)

    # ---------- pantallas ----------
    def bienvenida(self):
        self.fondo(self.img_inicio)
        if (pygame.time.get_ticks() // 500) % 2 == 0:  # parpadeo
            self.texto_sombra("PRESS ANY KEY FOR START", self.f_grande, BLANCO, (ANCHO // 2, 440))

    def menu(self, sel):
        self.fondo(self.img_menu)
        self.texto_sombra("SELECCIONA MODO", self.f_grande, AMARILLO, (ANCHO // 2, 130), 4)
        for i, (rect, txt) in enumerate(zip(self.botones, self.etiquetas)):
            self.boton(rect, txt, i == sel)
        self.texto_sombra("W/S o flechas + ENTER   -   atajos: 1, 2, H", self.f_chica, BLANCO,
                          (ANCHO // 2, 462), 2)
        self.texto_sombra("ESC: portada   -   M: sonido", self.f_chica, BLANCO,
                          (ANCHO // 2, 488), 2)

    def historial(self, registros, recientes=()):
        """Tabla con los mejores puntajes. Las partidas recién jugadas salen resaltadas."""
        self.fondo(self.img_menu)
        self.panel(pygame.Rect(AREA_X + 90, 22, AREA_ANCHO - 180, 435))
        self.texto_sombra("MEJORES PUNTAJES", self.f_grande, AMARILLO, (ANCHO // 2, 55))

        # fila resaltada por cada partida reciente: la más nueva con ese nombre y puntos
        marcadas = set()
        sin_lugar = []
        for nombre, puntos in recientes:
            candidatas = [i for i, r in enumerate(registros)
                          if r["nombre"] == nombre and r["puntos"] == puntos]
            if candidatas:
                marcadas.add(max(candidatas, key=lambda i: registros[i]["fecha"]))
            else:
                sin_lugar.append((nombre, puntos))

        if not registros:
            self.texto("Aún no hay partidas guardadas", self.f_normal, BLANCO, (ANCHO // 2, 270))
        else:
            enc = f"{'#':>2}  {'NOMBRE':<12}  {'PTS':>6}  {'NIV':>3}  {'MOD':<3}  FECHA"
            self.texto(enc, self.f_chica, GRIS, (ANCHO // 2, 105))
            for i, r in enumerate(registros):
                y = 140 + i * 30
                fila = (f"{i + 1:>2}  {r['nombre']:<12.12}  {r['puntos']:>6}  {r['nivel']:>3}  "
                        f"{r['modo']:<3}  {r['fecha']}")
                if i in marcadas:
                    pygame.draw.rect(self.pantalla, ROJO_BOTON, (AREA_X + 100, y - 13, AREA_ANCHO - 200, 26))
                    self.texto(fila, self.f_chica, AMARILLO, (ANCHO // 2, y))
                else:
                    self.texto(fila, self.f_chica, AMARILLO if i == 0 else BLANCO, (ANCHO // 2, y))
        for k, (nombre, puntos) in enumerate(sin_lugar):     # partida que no entró al top
            self.texto(f"Tu partida: {nombre} - {puntos} pts (fuera del top)", self.f_chica,
                       AMARILLO, (ANCHO // 2, 438 - 22 * (len(sin_lugar) - 1 - k)))
        self.texto_sombra("ENTER o ESC para volver al menú", self.f_chica, BLANCO, (ANCHO // 2, 500), 2)

    def nombre(self, modo, numero, texto):
        self.fondo(self.img_menu)
        titulo = "Escribe tu nombre" if modo == 1 else f"Jugador {numero}: escribe tu nombre"
        self.texto_sombra(titulo, self.f_grande, AMARILLO, (ANCHO // 2, 200), 4)
        caja = pygame.Rect(0, 0, 440, 64)
        caja.center = (ANCHO // 2, 290)
        pygame.draw.polygon(self.pantalla, NEGRO_PURO, self._chaflan(caja.move(5, 6), 10))
        pygame.draw.polygon(self.pantalla, AZUL_OSCURO, self._chaflan(caja, 10))
        pygame.draw.polygon(self.pantalla, AMARILLO, self._chaflan(caja, 10), 4)
        cursor = "|" if (pygame.time.get_ticks() // 400) % 2 == 0 else ""
        self.texto(texto + cursor, self.f_grande, BLANCO, caja.center)
        self.texto_sombra("ENTER para continuar  -  ESC para volver", self.f_chica, BLANCO,
                          (ANCHO // 2, 360), 2)

    def fin(self, modo, jugadores):
        """Pantalla final: 1P muestra game over y puntaje; 2P, el ganador y los puntos de ambos."""
        self.fondo(self.img_menu)
        if modo == 1:
            j = jugadores[0]
            self.texto_sombra("GAME OVER", self.f_grande, AMARILLO, (ANCHO // 2, 170), 4)
            self.texto_sombra(j.nombre, self.f_normal, BLANCO, (ANCHO // 2, 250))
            self.texto_sombra(f"Puntaje: {j.puntos}", self.f_grande, BLANCO, (ANCHO // 2, 310))
        else:
            a, b = jugadores
            if a.puntos == b.puntos:
                self.texto_sombra("EMPATE", self.f_grande, AMARILLO, (ANCHO // 2, 150), 4)
            else:
                ganador = a if a.puntos > b.puntos else b
                self.texto_sombra("GANADOR", self.f_grande, AMARILLO, (ANCHO // 2, 80), 4)
                if ganador.img:
                    self.pantalla.blit(ganador.img, ganador.img.get_rect(center=(ANCHO // 2, 175)))
                self.texto_sombra(ganador.nombre, self.f_grande, BLANCO, (ANCHO // 2, 255))
            self.texto_sombra(f"{a.nombre}: {a.puntos} pts", self.f_normal, BLANCO, (ANCHO // 2, 345))
            self.texto_sombra(f"{b.nombre}: {b.puntos} pts", self.f_normal, BLANCO, (ANCHO // 2, 385))
        self.texto_sombra("ENTER para ver el historial", self.f_chica, BLANCO, (ANCHO // 2, 480), 2)