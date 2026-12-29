# Tono y señales de nervios (HSM-36, F16)

Cómo medimos la voz en el servidor, con qué librerías y por qué.

## Cómo va el audio
1. El navegador graba en **webm con Opus** (Chrome, Firefox) o en **mp4** (Safari). Son formatos
   comprimidos: 5 minutos de voz ocupan unos 2,7 MB.
2. **PyAV** (`av`, con ffmpeg dentro) lo descomprime en la forma de la onda: 16 000 números por
   segundo entre -1 y 1, en un solo canal (`app/servicios/audio.py`).
3. **Praat** (con **Parselmouth**, su versión para Python) busca cada 10 ms cada cuánto se repite
   la onda: esa es la altura de la voz en Hz, entre 75 y 600 Hz. Donde no hay voz (silencios,
   respiraciones o consonantes como la "s") no da altura. También mide el temblor.
4. Con **numpy** se hacen las cuentas (`app/servicios/tono.py`):
   - **altura habitual:** la mediana de la persona;
   - **rango:** cuánto sube y baja la voz, en semitonos respecto a su altura habitual (del 10 %
     más grave al 10 % más agudo). Así se miden igual una voz grave y una aguda;
   - **saltos bruscos:** cambios de más de 4 semitonos en 10 ms, por minuto con voz;
   - **volumen:** promedio en dB (0 dB es el máximo del archivo) y cuánto varía;
   - **temblor:** jitter (cuánto cambia la duración de cada vibración) y shimmer (cuánto cambia
     su fuerza), en %.

## Por qué PyAV y Parselmouth, y no librosa
El ticket y el ADR-0006 decían Parselmouth y librosa. Medimos las dos opciones en Windows, con
Python 3.12 y un audio de voz de 5 minutos en webm:

| | PyAV + Parselmouth | librosa |
|---|---|---|
| Memoria de las librerías | 82 MB | 237 MB (trae numba, llvmlite, scipy y scikit-learn) |
| Altura de 5 minutos | 0,3 s | 7,1 s (`pyin`) |
| Primera vez después de arrancar | 0,3 s al importar | 84 s: numba compila su código |
| Temblor (jitter y shimmer) | Sí | No |
| Abre el webm del navegador | Sí, PyAV | No sin ffmpeg instalado, y Render no lo trae |

- El análisis completo de 5 minutos (abrir, altura, volumen y temblor) tarda **1,8 s**, con un pico
  de **216 MB** en el proceso. Render gratis tiene 512 MB.
- librosa no aporta nada que Praat no mida para este ticket, y no cabe con holgura en Render.
- Hace falta PyAV con cualquiera de las dos: ninguna abre el webm por sí sola.

## Por qué por trozos de 10 segundos
Praat no suelta el procesador mientras calcula. Con 5 minutos de una vez, el resto del servidor
se quedó esperando **877 ms**; por trozos de 10 s, el hueco más largo fue de **53 ms**. Se pierden
3 medidas en cada unión (30 ms cada 10 s), que no cambian el resultado.

## Límites conocidos
- Los umbrales habituales del temblor (jitter de 1,04 % y shimmer de 3,81 %, del programa MDVP)
  son para una **vocal sostenida**, no para alguien hablando. En una voz sintética de 5 minutos
  medimos jitter de 1,39 % y shimmer de 10,7 %: al hablar siempre salen más altos. Los umbrales
  del puntaje se ajustan con grabaciones reales (ver el ADR del puntaje del tono).
- El volumen depende del micrófono y del control automático de ganancia del navegador. Sirve para
  avisar de una voz muy baja o de cambios grandes, no para comparar personas.
- Praat a veces confunde la altura con el doble o la mitad. El rango usa el 10 % y el 90 % para que
  esos errores no cuenten.

## Fuentes
- Boersma, P. y Weenink, D. Praat: doing phonetics by computer. https://www.praat.org
- Jadoul, Y., Thompson, B. y de Boer, B. (2018). Introducing Parselmouth: A Python interface to
  Praat. Journal of Phonetics, 71, 1-15.
- PyAV: https://github.com/PyAV-Org/PyAV
