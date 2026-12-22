from ingesta.sintetico import generar


def test_misma_semilla_mismos_datos():
    assert generar(semilla=7).equals(generar(semilla=7))


def test_otra_semilla_otros_datos():
    assert not generar(semilla=7).equals(generar(semilla=8))


def test_hay_una_nomina_por_mes():
    df = generar(meses=3)
    assert (df["tipo"] == "ingreso").sum() == 3
