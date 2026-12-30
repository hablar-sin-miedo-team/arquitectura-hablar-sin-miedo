"""Tono y señales de nervios (HSM-36, F16): qué significa lo que se midió.

Python puro: recibe las medidas de la voz y decide la categoría, el puntaje y los consejos.
Quién mide es un adaptador (hoy, Praat).
Categorías y puntaje de 0 a 100: docs/arquitectura/adr/0017-puntaje-del-tono.md
"""

from dataclasses import dataclass, field

# --- Categorías y puntaje (ADR-0017, propuesta: se ajustan con grabaciones reales). ---
SEGUNDOS_CON_VOZ_MINIMOS = 5.0  # con menos no se puntúa, como en el ADR-0016
RANGO_MINIMO_NATURAL = 4.0  # semitonos: menos es una voz monótona
RANGO_MAXIMO_NATURAL = 12.0  # semitonos: más es una voz agitada
SALTOS_POR_MINUTO_ALGUNOS = 5  # más de esto descuenta DESCUENTO_ALGUNOS_SALTOS
SALTOS_POR_MINUTO_MUCHOS = 10  # más de esto descuenta DESCUENTO_MUCHOS_SALTOS y es "nervioso"
JITTER_ALTO = 2.0  # %: al hablar es más alto que en una vocal sostenida (clínico: 1,04 %)
SHIMMER_ALTO = 15.0  # %: ídem (clínico: 3,81 %)

PUNTAJE_POR_RANGO = {"natural": 100, "agitado": 70, "monotono": 60}
DESCUENTO_ALGUNOS_SALTOS = 5
DESCUENTO_MUCHOS_SALTOS = 10
DESCUENTO_TEMBLOR = 10

ESTABLE = "estable"
MONOTONO = "monotono"
NERVIOSO = "nervioso"
SIN_VOZ = "sin_voz"

MENSAJES = {
    ESTABLE: "Tu voz sonó segura y con buena entonación.",
    MONOTONO: "Tu voz sonó un poco plana. Sube y baja el tono para remarcar las ideas importantes.",
    NERVIOSO: "Se notan señales de nervios en tu voz. Respira hondo y habla con calma.",
    SIN_VOZ: "No detectamos voz suficiente para medir tu tono.",
}

VOLUMEN_BAJO = -35.0  # dB: más bajo que esto, se sugiere hablar más fuerte
CONSEJOS = {
    "volumen_bajo": "Habla un poco más fuerte o acércate al micrófono.",
    "saltos": "Tu voz se quebró algunas veces. Toma aire antes de las frases largas.",
    "temblor": "Tu voz tembló un poco. Apoya bien los pies y suelta los hombros antes de empezar.",
    "agitado": "Tu tono subió y bajó mucho. Prueba a mantener un tono más parejo.",
}


@dataclass
class Medidas:
    """Lo que se midió de la voz. Las medidas son None si no hubo voz."""

    segundos_con_voz: float
    altura_habitual_hz: float | None
    rango_semitonos: float
    saltos_por_minuto: float
    volumen_db: float | None
    variacion_volumen_db: float | None
    jitter_por_ciento: float | None
    shimmer_por_ciento: float | None


@dataclass
class ResultadoTono:
    """Resultado del análisis del tono, para el informe."""

    categoria: str
    mensaje: str
    medidas: Medidas
    consejos: list[str] = field(default_factory=list)
    puntaje: int | None = None


def tiene_temblor(medidas: Medidas) -> bool:
    """La duración o la fuerza de las vibraciones cambia más de lo normal al hablar."""
    jitter, shimmer = medidas.jitter_por_ciento or 0, medidas.shimmer_por_ciento or 0
    return jitter > JITTER_ALTO or shimmer > SHIMMER_ALTO


def tipo_de_rango(rango: float) -> str:
    if rango < RANGO_MINIMO_NATURAL:
        return "monotono"
    if rango > RANGO_MAXIMO_NATURAL:
        return "agitado"
    return "natural"


def clasificar(medidas: Medidas) -> str:
    """Categoría del tono, en el orden del ADR-0017."""
    if medidas.segundos_con_voz < SEGUNDOS_CON_VOZ_MINIMOS:
        return SIN_VOZ
    rango = tipo_de_rango(medidas.rango_semitonos)
    if (
        medidas.saltos_por_minuto > SALTOS_POR_MINUTO_MUCHOS
        or tiene_temblor(medidas)
        or rango == "agitado"
    ):
        return NERVIOSO
    if rango == "monotono":
        return MONOTONO
    return ESTABLE


def calcular_puntaje(medidas: Medidas) -> int | None:
    """Puntaje de 0 a 100 según el rango, menos los saltos bruscos y el temblor."""
    if clasificar(medidas) == SIN_VOZ:
        return None
    puntaje = PUNTAJE_POR_RANGO[tipo_de_rango(medidas.rango_semitonos)]
    if medidas.saltos_por_minuto > SALTOS_POR_MINUTO_MUCHOS:
        puntaje -= DESCUENTO_MUCHOS_SALTOS
    elif medidas.saltos_por_minuto > SALTOS_POR_MINUTO_ALGUNOS:
        puntaje -= DESCUENTO_ALGUNOS_SALTOS
    if tiene_temblor(medidas):
        puntaje -= DESCUENTO_TEMBLOR
    return max(puntaje, 0)


def elegir_consejos(medidas: Medidas) -> list[str]:
    """Consejos sueltos según lo que se midió, además del mensaje de la categoría."""
    if medidas.segundos_con_voz < SEGUNDOS_CON_VOZ_MINIMOS:
        return []
    consejos = []
    if medidas.volumen_db is not None and medidas.volumen_db < VOLUMEN_BAJO:
        consejos.append(CONSEJOS["volumen_bajo"])
    if medidas.saltos_por_minuto > SALTOS_POR_MINUTO_ALGUNOS:
        consejos.append(CONSEJOS["saltos"])
    if tiene_temblor(medidas):
        consejos.append(CONSEJOS["temblor"])
    if tipo_de_rango(medidas.rango_semitonos) == "agitado":
        consejos.append(CONSEJOS["agitado"])
    return consejos


def evaluar(medidas: Medidas) -> ResultadoTono:
    """Categoría, mensaje, consejos y puntaje de una voz ya medida."""
    categoria = clasificar(medidas)
    return ResultadoTono(
        categoria=categoria,
        mensaje=MENSAJES[categoria],
        medidas=medidas,
        consejos=elegir_consejos(medidas),
        puntaje=calcular_puntaje(medidas),
    )
