import pytest

from app.modulos.entrenamiento.servicios.voz import elegir_voz

IDEAL = dict(
    tiene_cuenta=True,
    acepto_clonar=True,
    segundos_muestra=10,
    segundos_estimados=20,
    queda_cuota=True,
)


@pytest.mark.parametrize(
    ("cambio", "esperado"),
    [
        ({}, "clonada"),
        ({"tiene_cuenta": False}, None),
        ({"acepto_clonar": False}, "estandar"),
        ({"segundos_muestra": 5.9}, "estandar"),
        ({"segundos_muestra": 6}, "clonada"),
        ({"segundos_estimados": 30}, "clonada"),
        ({"segundos_estimados": 30.1}, "estandar"),
        ({"queda_cuota": False}, "estandar"),
    ],
)
def test_elegir_voz(cambio, esperado):
    assert elegir_voz(**{**IDEAL, **cambio}) == esperado
