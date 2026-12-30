"""Nota general de una práctica (HSM-38, F24).

Combina el puntaje de cada análisis con su peso. No recalcula nada de los análisis.
Pesos y niveles: docs/arquitectura/adr/0010-pesos-de-la-nota.md
"""

from dataclasses import dataclass

# --- Peso de cada análisis (suman 100). Decisión del Product Owner. ---
PESOS = {
    "velocidad": 15,
    "muletillas": 15,
    "tono": 10,
    "cuerpo": 30,
    "coherencia": 30,
}

# --- Niveles, de mayor a menor: nota mínima, mensaje y color. ---
NIVELES = (
    (90, "¡Excelente!", "verde"),
    (75, "Muy bien", "verde_claro"),
    (60, "Bien, vas mejorando", "ambar"),
    (40, "Por mejorar", "naranja"),
    (0, "Sigue practicando", "coral"),
)


class PuntajeNoValido(ValueError):
    """El puntaje de un análisis no está entre 0 y 100."""


@dataclass
class ResultadoNota:
    """Nota general con el mensaje y el color con que se muestra."""

    nota_general: int
    mensaje: str
    color: str


def calcular_nota(puntajes: dict[str, int | None]) -> int | None:
    """Devuelve la nota de 0 a 100, o None si no hay ningún análisis con puntaje.

    Reglas:
    1. Si falta un análisis (None o ausente), su peso se reparte entre los demás.
    2. Lo que no tiene peso, como la transcripción, no cuenta.
    3. La nota se redondea a un entero y el medio punto sube.
    """
    presentes = {
        tipo: puntaje
        for tipo, puntaje in puntajes.items()
        if tipo in PESOS and puntaje is not None
    }
    if not presentes:
        return None
    for tipo, puntaje in presentes.items():
        if not 0 <= puntaje <= 100:
            raise PuntajeNoValido(f"El puntaje de {tipo} debe estar entre 0 y 100")

    suma = sum(puntaje * PESOS[tipo] for tipo, puntaje in presentes.items())
    peso_total = sum(PESOS[tipo] for tipo in presentes)
    return int((2 * suma + peso_total) // (2 * peso_total))


def evaluar_nota(puntajes: dict[str, int | None]) -> ResultadoNota | None:
    """Calcula la nota y le pone el mensaje y el color de su nivel."""
    nota = calcular_nota(puntajes)
    if nota is None:
        return None
    for minimo, mensaje, color in NIVELES:
        if nota >= minimo:
            return ResultadoNota(nota, mensaje, color)
    return None
