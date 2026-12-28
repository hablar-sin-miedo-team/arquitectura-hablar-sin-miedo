"""Tono y señales de nervios (HSM-36, F16).

Recibe la onda del audio que abre app/servicios/audio.py y la mide con Praat
(Parselmouth): la altura de la voz unas 100 veces por segundo, cuánto se mueve, si da
saltos bruscos, el volumen y el temblor.

Es lógica local: no llama a ninguna API.
Cómo se mide y por qué: docs/investigacion/tono-y-nervios.md
Categorías y puntaje de 0 a 100: docs/arquitectura/adr/0017-puntaje-del-tono.md
"""

from dataclasses import dataclass, field

import numpy as np
import parselmouth
from parselmouth.praat import call

from app.modulos.analisis.servicios.audio import TASA

# --- Altura de la voz (Praat). ---
ALTURA_MINIMA = 75  # Hz: por debajo, ninguna voz humana al hablar
ALTURA_MAXIMA = 600  # Hz: por encima, ninguna voz humana al hablar
PASO = 0.01  # una medida cada 10 ms

# Praat no suelta el procesador mientras calcula. Por trozos de 10 s, el servidor atiende
# las demás peticiones entre uno y otro (con 5 minutos de una vez se frenaba casi 1 s).
# En cada unión se pierden 3 medidas (30 ms cada 10 s), que no cambian el resultado.
SEGUNDOS_POR_TROZO = 10
# Un trozo final más corto que esto no tiene voz que medir.
SEGUNDOS_MINIMOS_POR_TROZO = 0.1

# --- Movimiento de la voz, en semitonos (12 semitonos = el doble de altura). ---
# El rango va del 10 % más grave al 10 % más agudo de la voz: así no cuentan los pocos
# errores de Praat, que a veces confunde la altura con el doble o la mitad.
PERCENTIL_GRAVE = 10
PERCENTIL_AGUDO = 90
# Cambio en 10 ms que ya no es entonación sino un quiebre de la voz (un "gallo").
SALTO_BRUSCO = 4.0
# En el quiebre Praat suele dejar una o dos medidas sin voz: se comparan las dos medidas con
# voz que lo rodean si están a 30 ms o menos. Más separadas ya es una pausa.
HUECO_MAXIMO_DEL_SALTO = 0.03

# --- Volumen, en dB respecto al máximo que admite el archivo (0 dB es el máximo). ---
VENTANA_DE_VOLUMEN = 0.04  # segundos alrededor de cada medida con voz

# --- Temblor (Praat): valores habituales de Praat para la voz al hablar. ---
PERIODO_MINIMO = 0.0001  # segundos
PERIODO_MAXIMO = 0.02  # segundos
FACTOR_DE_PERIODO = 1.3  # dos vibraciones seguidas no pueden diferir más que esto
FACTOR_DE_AMPLITUD = 1.6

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


def trozos(onda: np.ndarray):
    """Devuelve cada trozo de la onda como sonido de Praat, con su segundo de inicio."""
    tamano = SEGUNDOS_POR_TROZO * TASA
    for inicio in range(0, len(onda), tamano):
        parte = onda[inicio : inicio + tamano]
        if len(parte) >= SEGUNDOS_MINIMOS_POR_TROZO * TASA:
            yield inicio / TASA, parselmouth.Sound(parte.astype(np.float64), TASA)


def medir_alturas(onda: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Altura de la voz en Hz cada 10 ms y el segundo de cada medida.

    Donde no hay voz (silencios, respiraciones o consonantes como la "s"), la altura es 0.
    """
    tiempos, alturas = [], []
    for inicio, sonido in trozos(onda):
        altura = sonido.to_pitch(
            time_step=PASO, pitch_floor=ALTURA_MINIMA, pitch_ceiling=ALTURA_MAXIMA
        )
        tiempos.append(inicio + altura.xs())
        alturas.append(altura.selected_array["frequency"])
    if not alturas:
        return np.zeros(0), np.zeros(0)
    return np.concatenate(tiempos), np.concatenate(alturas)


def a_semitonos(alturas: np.ndarray) -> np.ndarray:
    """Pasa las alturas con voz a semitonos respecto a la altura habitual de la persona.

    0 es su altura habitual (la mediana), +12 el doble y -12 la mitad. Así una voz grave y
    una aguda se comparan igual: solo cuenta cuánto se mueve cada una.
    """
    con_voz = alturas[alturas > 0]
    if len(con_voz) == 0:
        return np.zeros(0)
    return 12 * np.log2(con_voz / np.median(con_voz))


def rango_en_semitonos(semitonos: np.ndarray) -> float:
    """Cuánto sube y baja la voz: del tramo más grave al más agudo, en semitonos."""
    if len(semitonos) == 0:
        return 0.0
    grave, agudo = np.percentile(semitonos, [PERCENTIL_GRAVE, PERCENTIL_AGUDO])
    return round(float(agudo - grave), 1)


def contar_saltos(tiempos: np.ndarray, alturas: np.ndarray) -> int:
    """Saltos bruscos: dos medidas con voz casi seguidas que se separan más de SALTO_BRUSCO."""
    con_voz = alturas > 0
    tiempos, alturas = tiempos[con_voz], alturas[con_voz]
    cerca = np.diff(tiempos) <= HUECO_MAXIMO_DEL_SALTO + PASO / 2
    cambio = np.abs(12 * np.log2(alturas[1:] / alturas[:-1]))
    return int(np.count_nonzero(cerca & (cambio > SALTO_BRUSCO)))


def medir_volumen(onda: np.ndarray, tiempos: np.ndarray, alturas: np.ndarray):
    """Volumen promedio de la voz en dB y cuánto varía (sin contar los silencios)."""
    con_voz = tiempos[alturas > 0]
    if len(con_voz) == 0:
        return None, None
    # Suma acumulada de los cuadrados: da la energía de cada ventana sin recorrerla.
    acumulada = np.concatenate([[0.0], np.cumsum(onda.astype(np.float64) ** 2)])
    media = int(VENTANA_DE_VOLUMEN / 2 * TASA)
    centro = np.round(con_voz * TASA).astype(int)
    inicio = np.clip(centro - media, 0, len(onda))
    fin = np.clip(centro + media, 0, len(onda))
    energia = (acumulada[fin] - acumulada[inicio]) / np.maximum(fin - inicio, 1)
    decibelios = 10 * np.log10(np.maximum(energia, 1e-12))
    return round(float(np.mean(decibelios)), 1), round(float(np.std(decibelios)), 1)


def medir_temblor(onda: np.ndarray):
    """Jitter y shimmer en %: cuánto cambian la duración y la fuerza de cada vibración.

    Se miden por trozos y se promedian según cuántas vibraciones tiene cada uno.
    """
    jitters, shimmers, pesos = [], [], []
    for _, sonido in trozos(onda):
        vibraciones = call(sonido, "To PointProcess (periodic, cc)", ALTURA_MINIMA, ALTURA_MAXIMA)
        cuantas = call(vibraciones, "Get number of points")
        if cuantas < 3:
            continue
        rango = (0, 0, PERIODO_MINIMO, PERIODO_MAXIMO, FACTOR_DE_PERIODO)
        jitter = call(vibraciones, "Get jitter (local)", *rango)
        shimmer = call([sonido, vibraciones], "Get shimmer (local)", *rango, FACTOR_DE_AMPLITUD)
        if np.isfinite(jitter) and np.isfinite(shimmer):
            jitters.append(jitter)
            shimmers.append(shimmer)
            pesos.append(cuantas)
    if not pesos:
        return None, None
    jitter, shimmer = np.average(jitters, weights=pesos), np.average(shimmers, weights=pesos)
    return round(float(jitter) * 100, 2), round(float(shimmer) * 100, 2)


def medir(onda: np.ndarray) -> Medidas:
    """Todas las medidas de la voz de una grabación."""
    tiempos, alturas = medir_alturas(onda)
    con_voz = alturas[alturas > 0]
    segundos_con_voz = round(len(con_voz) * PASO, 1)
    minutos = segundos_con_voz / 60
    volumen, variacion_volumen = medir_volumen(onda, tiempos, alturas)
    jitter, shimmer = medir_temblor(onda)
    return Medidas(
        segundos_con_voz=segundos_con_voz,
        altura_habitual_hz=round(float(np.median(con_voz))) if len(con_voz) else None,
        rango_semitonos=rango_en_semitonos(a_semitonos(alturas)),
        saltos_por_minuto=round(contar_saltos(tiempos, alturas) / minutos, 1) if minutos else 0.0,
        volumen_db=volumen,
        variacion_volumen_db=variacion_volumen,
        jitter_por_ciento=jitter,
        shimmer_por_ciento=shimmer,
    )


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


def analizar_tono(onda: np.ndarray) -> ResultadoTono:
    """Mide la voz y devuelve su categoría, mensaje, consejos y puntaje."""
    medidas = medir(onda)
    categoria = clasificar(medidas)
    return ResultadoTono(
        categoria=categoria,
        mensaje=MENSAJES[categoria],
        medidas=medidas,
        consejos=elegir_consejos(medidas),
        puntaje=calcular_puntaje(medidas),
    )
