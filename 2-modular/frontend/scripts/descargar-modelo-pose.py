"""Descarga y verifica el modelo de la prueba local HSM-11."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

REVISION = "0e2a3f195ae62a25bc038ee9665b8e4ac5b98793"
SHA256 = "84159992482a6011cea95f352180cdef6088808c11872a823e2f2a868a31d0b9"
URL = (
    "https://huggingface.co/unileon-robotics/YOLO11-ONNX/resolve/"
    f"{REVISION}/yolo11n-pose.onnx"
)
DESTINO = Path(__file__).resolve().parents[1] / "public" / "modelos" / "yolo11n-pose.onnx"


def main() -> None:
    if DESTINO.exists() and hashlib.sha256(DESTINO.read_bytes()).hexdigest() == SHA256:
        print("El modelo ya está verificado.")
        return
    with urlopen(URL, timeout=120) as respuesta:
        contenido = respuesta.read()
    if hashlib.sha256(contenido).hexdigest() != SHA256:
        raise ValueError("La suma SHA-256 del modelo no coincide.")
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_bytes(contenido)
    print(f"Modelo verificado en {DESTINO}")


if __name__ == "__main__":
    main()
