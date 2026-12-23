import pytest

from clasificacion.categorias import CATEGORIAS, COMERCIOS
from clasificacion.reglas import clasificar, clasificar_tabla, leer_reglas_personales, normalizar
from ingesta.sintetico import generar


@pytest.mark.parametrize("original, limpio", [
    ("RAPPI*COLOMBIA 1234", "rappi*colombia"),
    ("Compra en DLO *DiDi Food con tarjeta débito", "didi food"),
    ("Compra en MERCADO PAGO*MATTELSA con tarjeta débito", "mattelsa"),
])
def test_normalizar(original, limpio):
    assert normalizar(original) == limpio


@pytest.mark.parametrize("descripcion, categoria", [
    ("Compra en DiDi Food CO Payin con tarjeta débito", "Domicilios"),
    ("Compra en DiDi con tarjeta débito", "Transporte"),
    ("Enviaste a Wingo Aerorepublica S.A", "Viajes"),
    ("Enviaste a Luis Pérez", "Personas"),
    ("Enviaste a Comercial Demo SAS", "Sin clasificar"),
    ("Compra en TIENDA RARA con tarjeta débito", "Sin clasificar"),
])
def test_clasificar(descripcion, categoria):
    assert clasificar(descripcion, "gasto") == categoria


def test_transferencia_propia_no_es_gasto_con_categoria():
    assert clasificar("Enviaste a Rappi", "transferencia") == "Transferencia propia"


def test_la_regla_personal_gana(tmp_path):
    ruta = tmp_path / "reglas.csv"
    ruta.write_text("texto,categoria\nrappi,Mercado\n", encoding="utf-8")
    assert clasificar("RAPPI*COLOMBIA 1234", "gasto", leer_reglas_personales(ruta)) == "Mercado"


def test_regla_personal_con_categoria_inventada_falla(tmp_path):
    ruta = tmp_path / "reglas.csv"
    ruta.write_text("texto,categoria\nrappi,Comidita\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Comidita"):
        leer_reglas_personales(ruta)


def test_todas_las_categorias_existen():
    assert {c for _, c in COMERCIOS} <= set(CATEGORIAS)


def test_reglas_cubren_los_datos_sinteticos():
    df = clasificar_tabla(generar())
    assert (df["categoria"] != "Sin clasificar").all()
