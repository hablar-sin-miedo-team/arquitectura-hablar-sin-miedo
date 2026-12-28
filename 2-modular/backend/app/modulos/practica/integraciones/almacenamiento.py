"""Dónde se guardan los audios de las grabaciones (HSM-32).

- Con SUPABASE_URL y SUPABASE_SECRET_KEY: en el bucket privado `audios` de Supabase Storage.
- Sin ellas (en tu equipo): en la carpeta 1-monolito/backend/.audios/, que git ignora.

El navegador nunca habla con Storage: solo el backend tiene la clave secreta.
"""

from pathlib import Path

import httpx2

from app.compartido import config

BUCKET = "audios"
CARPETA_LOCAL = Path(__file__).resolve().parents[4] / ".audios"


class AlmacenamientoNoDisponible(Exception):
    """No se pudo guardar o borrar el audio."""


def en_supabase() -> bool:
    return bool(config.SUPABASE_URL and config.SUPABASE_SECRET_KEY)


def guardar(
    ruta: str, contenido: bytes, tipo_contenido: str, cliente: httpx2.Client | None = None
) -> None:
    """Guarda el audio en la ruta indicada, por ejemplo grabaciones/{id}/audio.webm."""
    if not en_supabase():
        destino = CARPETA_LOCAL / ruta
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(contenido)
        return
    _llamar(
        "POST",
        _url(ruta),
        cliente,
        content=contenido,
        headers={"Content-Type": tipo_contenido, "x-upsert": "false"},
    )


def borrar(ruta: str, cliente: httpx2.Client | None = None) -> None:
    """Borra el audio. Si no existe, no pasa nada."""
    if not en_supabase():
        (CARPETA_LOCAL / ruta).unlink(missing_ok=True)
        return
    _llamar("DELETE", _url(), cliente, json={"prefixes": [ruta]})


def _url(ruta: str = "") -> str:
    base = f"{config.SUPABASE_URL.rstrip('/')}/storage/v1/object/{BUCKET}"
    return f"{base}/{ruta}" if ruta else base


def _llamar(
    metodo: str,
    url: str,
    cliente: httpx2.Client | None,
    headers: dict | None = None,
    **opciones,
) -> None:
    cabeceras = {
        "apikey": config.SUPABASE_SECRET_KEY,
        "Authorization": f"Bearer {config.SUPABASE_SECRET_KEY}",
        **(headers or {}),
    }
    cliente_propio = cliente is None
    cliente = cliente or httpx2.Client(timeout=30)
    try:
        respuesta = cliente.request(metodo, url, headers=cabeceras, **opciones)
        respuesta.raise_for_status()
    except httpx2.HTTPError:
        # El mensaje no lleva la URL ni la clave, para que no acaben en los logs.
        raise AlmacenamientoNoDisponible("Supabase Storage no respondió bien.") from None
    finally:
        if cliente_propio:
            cliente.close()
