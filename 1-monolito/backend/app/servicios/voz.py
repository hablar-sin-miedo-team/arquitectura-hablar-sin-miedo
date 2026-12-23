"""Decide con qué voz se genera el audio corregido (HSM-15, F21)."""

SEGUNDOS_MINIMOS_MUESTRA = 6
SEGUNDOS_MAXIMOS_ESPERA = 30


def elegir_voz(
    tiene_cuenta: bool,
    acepto_clonar: bool,
    segundos_muestra: float,
    segundos_estimados: float,
    queda_cuota: bool,
) -> str | None:
    """Devuelve "clonada", "estandar" o None (no hay audio corregido).

    Reglas:
    1. El audio corregido es solo para quien tiene cuenta.
    2. Sin permiso para clonar, se usa la voz estándar.
    3. La voz clonada necesita una muestra suficiente, cuota de GPU y una espera
       que no pase del máximo. Si algo falla, se usa la voz estándar.
    """
    if not tiene_cuenta:
        return None
    if not acepto_clonar:
        return "estandar"
    if (
        segundos_muestra < SEGUNDOS_MINIMOS_MUESTRA
        or segundos_estimados > SEGUNDOS_MAXIMOS_ESPERA
        or not queda_cuota
    ):
        return "estandar"
    return "clonada"
