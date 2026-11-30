from datetime import datetime

from config import ARCHIVO_HISTORIAL, TOP_HISTORIAL

SEP = "|"


def _limpiar(texto):
    """Quita el separador y saltos de línea para no romper el formato del archivo."""
    return texto.replace(SEP, " ").replace("\n", " ").replace("\r", " ").strip()


def guardar_partida(modo, jugadores):
    """Agrega una línea por jugador. Devuelve True si se pudo guardar."""
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M")
    lineas = []
    for j in jugadores:
        if modo == 2:
            otros = [o.puntos for o in jugadores if o is not j]
            if j.puntos > max(otros):
                resultado = "GANO"
            elif j.puntos < max(otros):
                resultado = "PERDIO"
            else:
                resultado = "EMPATE"
        else:
            resultado = "-"
        lineas.append(SEP.join([ahora, f"{modo}P", _limpiar(j.nombre),
                                str(j.puntos), str(j.nivel), resultado]))
    try:
        with open(ARCHIVO_HISTORIAL, "a", encoding="utf-8") as f:
            f.write("\n".join(lineas) + "\n")
        return True
    except OSError:
        return False


def cargar():
    """Lee todas las partidas guardadas. Ignora líneas dañadas; si no hay archivo devuelve []."""
    registros = []
    try:
        with open(ARCHIVO_HISTORIAL, "r", encoding="utf-8") as f:
            for linea in f:
                partes = linea.rstrip("\n").split(SEP)
                if len(partes) != 6:
                    continue
                fecha, modo, nombre, puntos, nivel, resultado = partes
                try:
                    registros.append({"fecha": fecha, "modo": modo, "nombre": nombre,
                                      "puntos": int(puntos), "nivel": int(nivel),
                                      "resultado": resultado})
                except ValueError:
                    continue
    except OSError:
        return []
    return registros


def mejores(n=TOP_HISTORIAL):
    """Los n mejores puntajes (a igualdad de puntos, primero el más reciente)."""
    return sorted(cargar(), key=lambda r: (r["puntos"], r["fecha"]), reverse=True)[:n]