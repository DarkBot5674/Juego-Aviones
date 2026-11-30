import os
import sys

# Rutas: funcionan igual ejecutando main.py que dentro de un .exe de PyInstaller
if getattr(sys, "frozen", False):                      # ejecutable empaquetado
    _BASE = sys._MEIPASS                               # aquí quedan los assets (solo lectura)
    _DATOS = os.path.dirname(sys.executable)           # junto al .exe: aquí se guarda historial.txt
else:
    _BASE = _DATOS = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(_BASE, "assets")

# ---- Pantalla ----
ANCHO, ALTO = 960, 540
AREA_X, AREA_ANCHO = 48, 864     # zona de juego: 48 px de borde negro a cada lado
FPS = 60

# ---- Jugador ----
MAX_NOMBRE = 12
VIDAS_INICIALES = 3
ANCHO_AVION = 96            # ancho en pantalla del avión del jugador (px)
VEL_JUGADOR = 320            # px por segundo
VEL_BALA = 760               # px por segundo
CADENCIA = 0.22              # segundos entre disparos
HITBOX_ESCALA = (0.60, 0.45)  # proporción del sprite que cuenta para colisiones
MARGEN_IZQ = 40              # separación inicial del borde izquierdo

# ---- Colores ----
BLANCO = (240, 240, 240)
NEGRO = (10, 12, 20)
AZUL = (60, 120, 220)
AZUL_CLARO = (110, 170, 255)
AMARILLO = (255, 210, 60)
GRIS = (90, 95, 110)
CIELO = (22, 34, 58)
NARANJA = (240, 120, 20)
AZUL_OSCURO = (22, 20, 52)
NEGRO_PURO = (0, 0, 0)

# ---- Enemigos ----
# prob = % de aparición 
# p_disparo = probabilidad (Bernoulli) de que dispare cada vez que le toca intentarlo;
# balas = balas por disparo (aumentan con el nivel, ver BALAS_EXTRA_CADA)
TIPOS_ENEMIGO = [
    {"nombre": "Ligero",      "archivo": "enemigo1.png", "ancho": 88, "color": (70, 110, 170),
     "puntos": 10, "velocidad": 180, "vida": 1, "prob": 50, "p_disparo": 0.35, "balas": 1},
    {"nombre": "Interceptor", "archivo": "enemigo2.png", "ancho": 96, "color": (200, 50, 50),
     "puntos": 15, "velocidad": 280, "vida": 2, "prob": 30, "p_disparo": 0.50, "balas": 2},
    {"nombre": "Pesado",      "archivo": "enemigo3.png", "ancho": 120, "color": (170, 130, 40),
     "puntos": 20, "velocidad": 110, "vida": 3, "prob": 20, "p_disparo": 0.70, "balas": 3},
]
MEDIA_APARICION = 2.0        # segundos promedio entre oleadas en el nivel 1 (media de la exponencial)
ESPERA_MINIMA = 0.25         # evita dos enemigos casi encimados
HITBOX_ENEMIGO = (0.95, 0.85)   # fracción del sprite que cuenta para chocar / recibir disparos
ESPERA_ZONA_CHICA = 1.8      # en 2P (zona de media altura) la espera entre oleadas se multiplica por esto

ANCHO_BALA, ALTO_BALA = 20, 4
INVULNERABLE = 1.6           # segundos sin poder ser golpeado tras recibir un golpe
PARPADEO = 0.1               # velocidad del parpadeo mientras es invulnerable
RETRASO_FIN = 1.6            # segundos entre la última explosión y la pantalla final
FACTOR_EXPLOSION = 2.0       # ancho de la explosión = ancho del avión * este factor
NUM_CUADROS_EXPLOSION = 5    # explosion_0.png ... explosion_4.png
DURACION_CUADRO = 0.07       # segundos por cuadro
PASOS_DESVANECER = (200, 150, 100, 60, 25)   # transparencia del humo al apagarse
DURACION_DESVANECER = 0.06


# ---- Niveles ----
PUNTOS_POR_NIVEL = 250      
# Datos históricos: cuántos enemigos trajo cada oleada observada. Se convierten en una tabla
# de probabilidades (transformada inversa). Para niveles mayores al último se usa el último.
HISTORICO_OLEADA = {
    1: [1, 1, 1, 1, 1, 1, 1, 2, 2, 2],
    2: [1, 1, 1, 1, 2, 2, 2, 2, 2, 3],
    3: [1, 1, 2, 2, 2, 2, 3, 3, 3, 3],
    4: [2, 2, 2, 3, 3, 3, 3, 4, 4, 4],
}
INCREMENTO_VEL = 0.15        # cada nivel suma 15 % a la velocidad de los enemigos
MAX_MULT_VEL = 2.2           # tope de la velocidad
FACTOR_MEDIA = 0.92          # cada nivel multiplica la media entre oleadas por este valor
MEDIA_MINIMA = 0.9           # la media entre oleadas nunca baja de esto (segundos)
SEPARACION_OLEADA = 40       # px entre aviones de una misma oleada (entran en fila)
DURACION_AVISO_NIVEL = 1.8   # segundos que se muestra "NIVEL n"


# ---- Historial ----
ARCHIVO_HISTORIAL = os.path.join(_DATOS, "historial.txt")
TOP_HISTORIAL = 10           # cuántos puntajes se muestran en la pantalla de historial

# ---- Sonido ----
VOLUMEN_EFECTOS = 0.6
VOLUMEN_MUSICA = 0.45

# ---- Fondo y HUD ----
CIELO_ARRIBA = (20, 32, 72)      # color del cielo arriba del todo
CIELO_ABAJO = (96, 150, 210)     # color del cielo abajo
VEL_NUBES_LEJOS = 18             # px por segundo (capa de fondo)
VEL_NUBES_CERCA = 55             # px por segundo (capa de enfrente)
ANCHO_MINI_AVION = 40            # ancho de los iconos de vidas

FONDO_IMAGEN = "fondo_loop.png"
FONDO_MOVIL = True
VEL_FONDO = 35


# ---- Disparos enemigos ----
VEL_BALA_ENEMIGA = 300           # px por segundo, siempre hacia la izquierda
ANCHO_BALA_ENEMIGA, ALTO_BALA_ENEMIGA = 16, 8
MEDIA_DISPARO_ENEMIGO = 1.2      # segundos promedio entre intentos de disparo (exponencial)
BALAS_EXTRA_CADA = 3
MAX_BALAS_DISPARO = 5
SEPARACION_BALAS_ENEMIGAS = 10
ANGULO_DISPERSION = 9
ESPERA_DISPARO_MIN = 0.8         # nunca dispara más seguido que esto

# ---- Bonus (caen de arriba) ----
MAX_VIDAS = 5                    # una vida extra nunca pasa de aquí
TIPOS_BONUS = [
    {"nombre": "doble", "etiqueta": "x2", "color": (60, 140, 255), "prob": 45, "duracion": 8.0,
     "sonido": "bonus_doble"},
    {"nombre": "super", "etiqueta": "S",  "color": (255, 140, 20), "prob": 30, "duracion": 6.0,
     "sonido": "bonus_super"},
    {"nombre": "vida",  "etiqueta": "+1", "color": (60, 200, 90),  "prob": 25, "duracion": 0.0,
     "sonido": "bonus_vida"},
]
MEDIA_BONUS = 14.0               # segundos promedio entre bonus del cielo (exponencial)
ESPERA_BONUS_MIN = 4.0
VEL_CAIDA_BONUS = 100            # px por segundo
RADIO_BONUS = 18
PROB_BONUS_AL_MATAR = 0.10       # Bernoulli: probabilidad de que un enemigo destruido suelte bonus
DANO_SUPER = 3                   # disparo súper: daño por bala
SEPARACION_DOBLE = 14            # px entre las dos balas del disparo doble
ANCHO_BALA_SUPER, ALTO_BALA_SUPER = 38, 10

# ---- Turbo (doble toque en una dirección) ----
TURBO_MULT = 2.0                 # velocidad durante el turbo
TURBO_DURACION = 0.35            # segundos que dura el impulso
TURBO_ENFRIAMIENTO = 0.2         # segundos de espera extra antes de poder repetirlo
TURBO_VENTANA = 0.25             # tiempo máximo entre los dos toques de la flecha

# ---- Jefes ----
JEFE_CADA_NIVELES = 5            # aparece un jefe al llegar al nivel 5, 10, 15, 20...
ANCHO_JEFE = 300                 # ancho del sprite en 1 jugador
ANCHO_JEFE_2P = 230              # más chico en 2P (la zona es la mitad de alta)
JEFES = [                        # se turnan en este orden; vida = disparos normales que aguanta
    {"nombre": "Acorazado Goliat",       "archivo": "jefe1.png", "vida": 20, "puntos": 100,
     "balas": 5, "p_disparo": 0.80, "vel_y": 60},
    {"nombre": "Destructor Vulcano",     "archivo": "jefe2.png", "vida": 40, "puntos": 200,
     "balas": 6, "p_disparo": 0.85, "vel_y": 80},
    {"nombre": "Portaaviones Leviatán",  "archivo": "jefe3.png", "vida": 50, "puntos": 300,
     "balas": 8, "p_disparo": 0.85, "vel_y": 55},
    {"nombre": "Mega-caza Segador",      "archivo": "jefe4.png", "vida": 60, "puntos": 400,
     "balas": 10, "p_disparo": 0.90, "vel_y": 110},
]
VIDA_EXTRA_POR_CICLO = 0.5       # tras el 4.º jefe vuelven con +50 % de vida por vuelta completa
HITBOX_JEFE = (0.85, 0.65)
MARGEN_JEFE = 30                 # px que deja entre su nariz y el borde derecho al detenerse
VEL_ENTRADA_JEFE = 120           # px por segundo al entrar
MEDIA_DISPARO_JEFE = 1.4         # segundos promedio entre disparos (exponencial)
ESPERA_DISPARO_JEFE_MIN = 0.6
MEDIA_PAUSA_JEFE = 0.6           # pausa promedio (exponencial) al llegar a su altura destino
AVISO_JEFE = 2.5                 # segundos que se muestra el cartel de jefe
ESPERA_TRAS_JEFE = 2.5           # segundos antes de que vuelvan las oleadas normales