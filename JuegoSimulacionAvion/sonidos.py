"""Efectos de sonido y música. Si no hay audio o faltan archivos, el juego sigue sin sonido.

Música (carpeta assets/musica): los archivos que empiezan con "menu" suenan en portada y menús;
los que empiezan con "juego" suenan al jugar, en orden aleatorio, uno tras otro.
"""
import os
import random

import pygame

from config import ASSETS, VOLUMEN_EFECTOS, VOLUMEN_MUSICA

EFECTOS = ("disparo", "impacto", "explosion", "golpe", "nivel", "gameover", "menu",
           "disparo_enemigo", "bonus", "bonus_doble", "bonus_super", "bonus_vida",
           "turbo", "jefe_aviso", "jefe_derrotado")
CARPETA = os.path.join(ASSETS, "sonidos")
CARPETA_MUSICA = os.path.join(ASSETS, "musica")
EXTENSIONES = (".wav", ".ogg", ".mp3")      # se usa el primer archivo que exista con ese nombre


def _ruta(nombre):
    """assets/sonidos/<nombre>.wav, .ogg o .mp3 (el que encuentre)."""
    for ext in EXTENSIONES:
        ruta = os.path.join(CARPETA, nombre + ext)
        if os.path.exists(ruta):
            return ruta
    return os.path.join(CARPETA, nombre + ".wav")


def _pistas(prefijo):
    """Archivos de assets/musica cuyo nombre empieza con prefijo, en orden alfabético."""
    try:
        nombres = sorted(os.listdir(CARPETA_MUSICA))
    except OSError:
        return []
    return [os.path.join(CARPETA_MUSICA, n) for n in nombres
            if n.lower().startswith(prefijo) and n.lower().endswith(EXTENSIONES)]


class Sonidos:
    def __init__(self):
        self.activo = False          # False si no hay tarjeta de sonido
        self.silencio = False        # tecla M
        self.efectos = {}
        self.contexto = None         # None, "menu" o "juego": qué música debe sonar
        self.musica_disponible = True
        self.ruta_musica = _ruta("musica")           # música sintetizada, por si no hay pistas
        self.listas = {"menu": _pistas("menu"),
                       "juego": _pistas("juego") or [self.ruta_musica]}
        self.rng = random.Random()   # propio: no altera los números de las distribuciones
        self.ultima = None
        try:
            pygame.mixer.init()
            pygame.mixer.set_num_channels(16)
        except pygame.error:
            return
        self.activo = True
        for nombre in EFECTOS:
            try:
                s = pygame.mixer.Sound(_ruta(nombre))
                s.set_volume(VOLUMEN_EFECTOS)
                self.efectos[nombre] = s
            except (pygame.error, FileNotFoundError):
                pass                 # ese efecto simplemente no suena

    @property
    def musica_sonando(self):
        return self.contexto is not None

    def reproducir(self, nombre):
        s = self.efectos.get(nombre)
        if s and not self.silencio:
            s.play()

    def _siguiente_pista(self):
        """Carga y reproduce la siguiente pista del contexto actual (aleatoria, sin repetir seguida)."""
        pistas = self.listas.get(self.contexto, [])
        if not pistas:
            return
        candidatas = pistas[:]
        self.rng.shuffle(candidatas)
        if len(candidatas) > 1 and candidatas[0] == self.ultima:
            candidatas.append(candidatas.pop(0))
        for ruta in candidatas:
            try:
                pygame.mixer.music.load(ruta)
                pygame.mixer.music.set_volume(0.0 if self.silencio else VOLUMEN_MUSICA)
                pygame.mixer.music.play(-1 if len(pistas) == 1 else 0)  # una sola pista: en bucle
                self.ultima = ruta
                return
            except (pygame.error, FileNotFoundError):
                continue                                  # ese archivo no sirve: prueba otro
        self.musica_disponible = False                    # ninguna cargó: no se reintenta
        self.contexto = None

    def musica(self, contexto):
        """Elige la música según la pantalla; se puede llamar en cada cuadro.
        contexto: "menu", "juego" o None (silencio). True/False equivalen a "juego"/None."""
        if contexto is True:
            contexto = "juego"
        elif contexto is False:
            contexto = None
        if not self.activo or not self.musica_disponible:
            return
        if contexto != self.contexto:
            habia = self.contexto is not None
            self.contexto = contexto
            if contexto is None:
                if habia:
                    pygame.mixer.music.fadeout(400)
                return
            if habia:
                pygame.mixer.music.stop()                 # cambio directo menú <-> juego
            self._siguiente_pista()
        elif contexto and not pygame.mixer.music.get_busy():
            self._siguiente_pista()                       # terminó la pista: sigue otra

    def alternar_silencio(self):
        self.silencio = not self.silencio
        if self.activo:
            pygame.mixer.music.set_volume(0.0 if self.silencio else VOLUMEN_MUSICA)