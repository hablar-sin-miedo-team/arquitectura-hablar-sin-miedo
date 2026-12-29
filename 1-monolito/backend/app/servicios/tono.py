"""Tono y señales de nervios (HSM-36, F16).

Recibe la onda del audio que abre app/servicios/audio.py y la mide con Praat
(Parselmouth): la altura de la voz unas 100 veces por segundo, cuánto se mueve, si da
saltos bruscos, el volumen y el temblor.

Es lógica local: no llama a ninguna API.
Umbrales y fuentes: docs/investigacion/tono-y-nervios.md
"""

import numpy as np
import parselmouth

from app.servicios.audio import TASA

# --- Altura de la voz (Praat). ---
ALTURA_MINIMA = 75  # Hz: por debajo, ninguna voz humana al hablar
ALTURA_MAXIMA = 600  # Hz: por encima, ninguna voz humana al hablar
PASO = 0.01  # una medida cada 10 ms

# Praat no suelta el procesador mientras calcula. Por trozos de 10 s, el servidor atiende
# las demás peticiones entre uno y otro (con 5 minutos de una vez se frenaba casi 1 s).
SEGUNDOS_POR_TROZO = 10
# Un trozo final más corto que esto no tiene voz que medir.
SEGUNDOS_MINIMOS_POR_TROZO = 0.1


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
