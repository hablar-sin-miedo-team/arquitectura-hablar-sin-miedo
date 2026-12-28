"""Velocidad al hablar y pausas (HSM-34, versión 2).

Recibe la lista de palabras con su hora que devuelve la transcripción
(Whisper vía Groq, HSM-13), por ejemplo:

    [{"word": "Hola", "start": 0.00, "end": 0.32}, ...]

Es lógica pura: no llama a ninguna API.
Rangos y fuentes: docs/investigacion/velocidad-y-pausas.md
Puntaje de 0 a 100: docs/arquitectura/adr/0010-pesos-de-la-nota.md
"""

from dataclasses import dataclass, field

# --- Velocidad (palabras por minuto). Decisión del Product Owner. ---
PPM_MINIMO_IDEAL = 100  # menos de esto es "lento"
PPM_MAXIMO_IDEAL = 150  # de 100 a 150 es "ideal"
PPM_MAXIMO_ALGO_RAPIDO = 170  # de 151 a 170 es "algo_rapido"; más es "muy_rapido"

# --- Pausas (segundos de silencio entre dos palabras). Decisión del Product Owner. ---
PAUSA_MINIMA = 0.5  # menos de esto no cuenta como pausa
PAUSA_MAXIMA_NORMAL = 2.0  # de 0.5 a 2 s es "normal"
PAUSA_MAXIMA_LARGA = 3.0  # más de 2 y hasta 3 s es "larga"; más es "muy_larga"

# --- Habla mínima para puntuar. Con menos, el ritmo no dice nada: en un audio sin voz,
# Whisper puede inventar una palabra suelta. ---
PALABRAS_MINIMAS = 10
SEGUNDOS_MINIMOS = 5.0  # de la primera palabra a la última

# --- Puntaje de 0 a 100 (ADR-0010). ---
PUNTAJE_POR_CATEGORIA = {"lento": 70, "ideal": 100, "algo_rapido": 70, "muy_rapido": 40}
DESCUENTO_PAUSA_LARGA = 5
DESCUENTO_PAUSA_MUY_LARGA = 10

SIN_DATOS = "sin_datos"  # no hay ninguna palabra
SIN_VOZ = "sin_voz"  # hay palabras, pero no alcanzan para puntuar
TIPOS_DE_PAUSA = ("normal", "larga", "muy_larga")

MENSAJES = {
    "lento": "Puedes darle un poco más de ritmo a tu exposición.",
    "ideal": "¡Buen ritmo! Tu público te puede seguir sin problema.",
    "algo_rapido": "Vas un poco rápido; baja un poco la velocidad.",
    "muy_rapido": "Hablas muy rápido, quizás por los nervios. Respira y haz pausas.",
    SIN_DATOS: "No encontramos palabras en la grabación para medir tu velocidad.",
    SIN_VOZ: "No detectamos tu voz.",
}


@dataclass
class Pausa:
    """Silencio entre dos palabras."""

    inicio: float
    fin: float
    duracion: float
    tipo: str


@dataclass
class ResultadoVelocidad:
    """Resultado del análisis de velocidad y pausas."""

    total_palabras: int
    duracion_segundos: float
    palabras_por_minuto: float
    categoria: str
    mensaje: str
    pausas: list[Pausa] = field(default_factory=list)
    pausas_por_tipo: dict[str, int] = field(default_factory=dict)
    puntaje: int | None = None


def es_palabra_valida(palabra: dict) -> bool:
    """Indica si la palabra tiene al menos una letra o número (no solo espacios o puntuación)."""
    texto = str(palabra.get("word", ""))
    return any(caracter.isalnum() for caracter in texto)


def limpiar_palabras(palabras: list[dict] | None) -> list[dict]:
    """Quita palabras vacías o de solo puntuación y ordena el resto por "start"."""
    validas = [p for p in (palabras or []) if es_palabra_valida(p)]
    return sorted(validas, key=lambda p: float(p["start"]))


def calcular_duracion(palabras: list[dict]) -> float:
    """Segundos desde el inicio de la primera palabra hasta el fin de la última."""
    inicio = float(palabras[0]["start"])
    fin = max(float(p["end"]) for p in palabras)
    return fin - inicio


def calcular_ppm(total_palabras: int, duracion_segundos: float) -> float:
    """Palabras por minuto, redondeado a 1 decimal."""
    return round(total_palabras / duracion_segundos * 60, 1)


def clasificar_velocidad(ppm: float) -> str:
    """Devuelve lento, ideal, algo_rapido o muy_rapido según las palabras por minuto."""
    if ppm < PPM_MINIMO_IDEAL:
        return "lento"
    if ppm <= PPM_MAXIMO_IDEAL:
        return "ideal"
    if ppm <= PPM_MAXIMO_ALGO_RAPIDO:
        return "algo_rapido"
    return "muy_rapido"


def clasificar_pausa(duracion: float) -> str | None:
    """Devuelve normal, larga o muy_larga; None si el silencio es muy corto para contar."""
    if duracion < PAUSA_MINIMA:
        return None
    if duracion <= PAUSA_MAXIMA_NORMAL:
        return "normal"
    if duracion <= PAUSA_MAXIMA_LARGA:
        return "larga"
    return "muy_larga"


def detectar_pausas(palabras: list[dict]) -> list[Pausa]:
    """Busca los silencios entre palabras ordenadas; los solapes no generan pausa."""
    pausas: list[Pausa] = []
    fin_anterior = float(palabras[0]["end"]) if palabras else 0.0
    for palabra in palabras[1:]:
        inicio = float(palabra["start"])
        # Se redondea para evitar errores de coma flotante en los bordes (ej. 0.49999).
        silencio = round(inicio - fin_anterior, 3)
        tipo = clasificar_pausa(silencio)
        if tipo is not None:
            pausas.append(
                Pausa(round(fin_anterior, 2), round(inicio, 2), round(silencio, 1), tipo)
            )
        # Si se solapan, el fin que vale es el mayor de los dos.
        fin_anterior = max(fin_anterior, float(palabra["end"]))
    return pausas


def contar_pausas_por_tipo(pausas: list[Pausa]) -> dict[str, int]:
    """Cuenta cuántas pausas hay de cada tipo."""
    return {tipo: sum(1 for p in pausas if p.tipo == tipo) for tipo in TIPOS_DE_PAUSA}


def calcular_puntaje(categoria: str, pausas_por_tipo: dict[str, int]) -> int | None:
    """Promedio del puntaje de velocidad y el de pausas; None si no hubo habla suficiente."""
    if categoria in (SIN_DATOS, SIN_VOZ):
        return None
    descuento = (
        pausas_por_tipo["larga"] * DESCUENTO_PAUSA_LARGA
        + pausas_por_tipo["muy_larga"] * DESCUENTO_PAUSA_MUY_LARGA
    )
    puntaje_pausas = max(0, 100 - descuento)
    # El medio punto sube (82.5 -> 83); round() de Python lo llevaría al número par.
    return (PUNTAJE_POR_CATEGORIA[categoria] + puntaje_pausas + 1) // 2


def resultado_sin_datos() -> ResultadoVelocidad:
    """Resultado cuando no hay palabras con las que medir."""
    return ResultadoVelocidad(
        total_palabras=0,
        duracion_segundos=0.0,
        palabras_por_minuto=0.0,
        categoria=SIN_DATOS,
        mensaje=MENSAJES[SIN_DATOS],
        pausas=[],
        pausas_por_tipo=contar_pausas_por_tipo([]),
    )


def analizar_velocidad(palabras: list[dict] | None) -> ResultadoVelocidad:
    """Calcula velocidad (ppm), categoría, mensaje, pausas y puntaje de las palabras con hora."""
    limpias = limpiar_palabras(palabras)
    if not limpias:
        return resultado_sin_datos()

    duracion = calcular_duracion(limpias)
    if duracion <= 0:
        return resultado_sin_datos()

    ppm = calcular_ppm(len(limpias), duracion)
    hay_voz = len(limpias) >= PALABRAS_MINIMAS and duracion >= SEGUNDOS_MINIMOS
    categoria = clasificar_velocidad(ppm) if hay_voz else SIN_VOZ
    pausas = detectar_pausas(limpias)
    pausas_por_tipo = contar_pausas_por_tipo(pausas)
    return ResultadoVelocidad(
        total_palabras=len(limpias),
        duracion_segundos=round(duracion, 2),
        palabras_por_minuto=ppm,
        categoria=categoria,
        mensaje=MENSAJES[categoria],
        pausas=pausas,
        pausas_por_tipo=pausas_por_tipo,
        puntaje=calcular_puntaje(categoria, pausas_por_tipo),
    )
