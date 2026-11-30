import math
import random
from collections import Counter
from itertools import accumulate


def _ri(ri):
    return random.random() if ri is None else ri


# ---------------- Continuas (transformada inversa) ----------------
def uniforme(a, b, ri=None):
    """xi = a + (b - a) * ri. Valor continuo uniforme en [a, b). Requiere b > a."""
    if b <= a:
        raise ValueError("b debe ser mayor que a")
    return a + (b - a) * _ri(ri)


def exponencial(media, ri=None):
    """x = -media * ln(1 - ri), con media = 1/lambda. Usa 1 - ri para evitar log(0)."""
    if media <= 0:
        raise ValueError("la media debe ser mayor a 0")
    return -media * math.log(1 - _ri(ri))


# ---------------- Discretas (límites acumulados) ----------------
def limites_acumulados(probabilidades):
    """Convierte probabilidades (en % o en fracciones) en límites superiores acumulados.

    El último límite se fuerza a 1.0 para que ningún ri quede sin asignar.
    """
    total = sum(probabilidades)
    if total <= 0:
        raise ValueError("las probabilidades deben sumar más de 0")
    limites = [x / total for x in accumulate(probabilidades)]
    limites[-1] = 1.0
    return limites


def discreta(limites, ri=None):
    """Devuelve el índice del primer límite que cumpla ri < límite."""
    ri = _ri(ri)
    for i, limite in enumerate(limites):
        if ri < limite:
            return i
    return len(limites) - 1          # respaldo; no ocurre con el último límite en 1.0


def bernoulli(p, ri=None):
    """1 (éxito) si ri < p, 0 (fracaso) si no. p es fracción en [0, 1]."""
    if not 0 <= p <= 1:
        raise ValueError("p debe estar entre 0 y 1")
    return 1 if _ri(ri) < p else 0


# ---------------- Histórico (transformada inversa discreta) ----------------
def tabla_historica(datos):
    """A partir de observaciones históricas devuelve (valores_unicos, limites).

    p(x) = frecuencia / total; los límites son el acumulado, con el último en 1.0.
    """
    if not datos:
        raise ValueError("se necesita al menos un dato histórico")
    conteo = Counter(datos)
    valores = sorted(conteo)
    probs = [conteo[v] / len(datos) for v in valores]
    limites = list(accumulate(probs))
    limites[-1] = 1.0
    return valores, limites


def historico(valores, limites, ri=None):
    """Devuelve el valor histórico que corresponde a ri según los límites."""
    return valores[discreta(limites, ri)]
