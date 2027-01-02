"""Muletillas y palabras repetidas (HSM-35, F15).

Recibe la lista de palabras con su hora que devuelve la transcripción, por ejemplo:

    [{"word": "Eh", "start": 0.00, "end": 0.32}, ...]

Es lógica pura: no llama a ninguna API.
Qué se cuenta y por qué: docs/investigacion/transcripcion-y-muletillas.md
"""

from collections import Counter
from dataclasses import dataclass, field

# --- Muletillas. La lista de HSM-35 más "ah" y "mmm" (Whisper las confunde con "eh").
# Cada una es una tupla porque "o sea" son dos palabras. ---
MULETILLAS = (
    ("o", "sea"),
    ("eh",),
    ("este",),
    ("ya",),
    ("bueno",),
    ("entonces",),
    ("ah",),
    ("mmm",),
)

# --- Puntaje según muletillas y repeticiones por minuto. PROPUESTA: la decide el
# Product Owner (ADR-0010 todavía no la define). ---
ESCALA = ((2, 100), (5, 80), (10, 60))  # (hasta cuántas por minuto, puntaje)
PUNTAJE_MINIMO = 40
PALABRAS_MINIMAS = 10  # igual que en velocidad: con menos no se puntúa


@dataclass
class ResultadoMuletillas:
    """Resultado del análisis de muletillas y repeticiones."""

    total_muletillas: int
    muletillas: dict[str, int] = field(default_factory=dict)
    total_repeticiones: int = 0
    repeticiones: dict[str, int] = field(default_factory=dict)
    por_minuto: float = 0.0
    mensaje: str = ""
    puntaje: int | None = None


def normalizar(texto: str) -> str:
    """Minúsculas y sin signos: "¿Eh," -> "eh". Conserva tildes y la ñ."""
    return "".join(c for c in texto.lower() if c.isalnum())


def buscar_muletillas(textos: list[str]) -> tuple[Counter, set[int]]:
    """Cuenta las muletillas y devuelve qué posiciones ocupan."""
    conteo: Counter = Counter()
    usadas: set[int] = set()
    i = 0
    while i < len(textos):
        for muletilla in MULETILLAS:
            if tuple(textos[i : i + len(muletilla)]) == muletilla:
                conteo[" ".join(muletilla)] += 1
                usadas.update(range(i, i + len(muletilla)))
                i += len(muletilla)
                break
        else:
            i += 1
    return conteo, usadas


def buscar_repeticiones(textos: list[str], ignorar: set[int]) -> Counter:
    """Palabras repetidas seguidas ("la la"). No vuelve a contar las muletillas."""
    conteo: Counter = Counter()
    for i in range(1, len(textos)):
        if textos[i] == textos[i - 1] and i not in ignorar:
            conteo[textos[i]] += 1
    return conteo


def calcular_puntaje(por_minuto: float) -> int:
    for maximo, puntaje in ESCALA:
        if por_minuto <= maximo:
            return puntaje
    return PUNTAJE_MINIMO


def elegir_mensaje(muletillas: Counter, repeticiones: Counter, puntaje: int) -> str:
    if puntaje == 100:
        return "¡Muy bien! Casi no usaste muletillas."
    if muletillas:
        frecuente = muletillas.most_common(1)[0][0]
        return f'Tu muletilla más usada fue "{frecuente}". Haz una pausa corta en su lugar.'
    frecuente = repeticiones.most_common(1)[0][0]
    return f'Repetiste "{frecuente}" varias veces. Respira antes de seguir.'


def analizar_muletillas(palabras: list[dict] | None) -> ResultadoMuletillas:
    """Muletillas, repeticiones, frecuencia por minuto, mensaje y puntaje."""
    validas = [p for p in (palabras or []) if normalizar(str(p.get("word", "")))]
    validas.sort(key=lambda p: float(p["start"]))
    textos = [normalizar(str(p["word"])) for p in validas]
    duracion = (
        max(float(p["end"]) for p in validas) - float(validas[0]["start"]) if validas else 0.0
    )
    muletillas, usadas = buscar_muletillas(textos)
    repeticiones = buscar_repeticiones(textos, usadas)
    resultado = ResultadoMuletillas(
        total_muletillas=sum(muletillas.values()),
        muletillas=dict(muletillas),
        total_repeticiones=sum(repeticiones.values()),
        repeticiones=dict(repeticiones),
        mensaje="No hay suficientes palabras para medir tus muletillas.",
    )
    if len(textos) < PALABRAS_MINIMAS or duracion <= 0:
        return resultado
    total = resultado.total_muletillas + resultado.total_repeticiones
    resultado.por_minuto = round(total / duracion * 60, 1)
    resultado.puntaje = calcular_puntaje(resultado.por_minuto)
    resultado.mensaje = elegir_mensaje(muletillas, repeticiones, resultado.puntaje)
    return resultado
