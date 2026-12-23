import pytest

from ingesta.nu import a_numero, es_cuenta_propia, leer_texto, unir

# Extracto inventado con la misma forma del real
EXTRACTO = """Hola, Ana
Llegó tu extracto de Marzo
Ana María Pérez Gómez
Período
01 - 31 MAR 2026
Resumen de tus movimientos
Tu dinero al inicio del mes $100.000,00
Lo que entró a tu cuenta +$1.500.000,00
Lo que salió de tu cuenta -$258.000,50
Impuesto del 4x1000 $0,00
Costos por retiro $0,00
Rendimiento total de tu cuenta +$50,25
Tu dinero a final del mes $1.342.049,75
Movimientos
02 mar Recibiste de Empresa Demo SAS +$1.500.000,00
03 mar Compra en CAFETERIA con tarjeta débito -$4.000,00
03 mar Compra en CAFETERIA con tarjeta débito -$4.000,00
05 mar Enviaste a ANA PÉREZ -$200.000,00
09 mar Enviaste a Luis Pérez -$50.000,50
Rendimiento total de tu cuenta +$50,25
"""


def test_convierte_pesos_a_numero():
    assert a_numero("1.234.567,89") == 1234567.89


def test_lee_todos_los_movimientos():
    df = leer_texto(EXTRACTO)
    assert len(df) == 6  # 5 movimientos + rendimiento
    assert df["fecha"].iloc[0].strftime("%Y-%m-%d") == "2026-03-02"


def test_conserva_dos_compras_iguales_el_mismo_dia():
    df = leer_texto(EXTRACTO)
    assert df["descripcion"].str.contains("CAFETERIA").sum() == 2


def test_enviarse_plata_a_uno_mismo_es_transferencia():
    df = leer_texto(EXTRACTO).set_index("descripcion")
    assert df.loc["Enviaste a ANA PÉREZ", "tipo"] == "transferencia"
    assert df.loc["Enviaste a Luis Pérez", "tipo"] == "gasto"


def test_un_solo_nombre_no_basta():
    assert not es_cuenta_propia("Enviaste a Ana", "Ana María Pérez Gómez")


def test_falla_si_se_pierde_una_fila():
    incompleto = EXTRACTO.replace(
        "03 mar Compra en CAFETERIA con tarjeta débito -$4.000,00\n", "", 1)
    with pytest.raises(ValueError, match="Lo que salió"):
        leer_texto(incompleto)


def test_rechaza_otro_documento():
    with pytest.raises(ValueError, match="no parece"):
        leer_texto("Factura de servicios")


def test_une_dos_meses():
    marzo = leer_texto(EXTRACTO)
    mayo = leer_texto(EXTRACTO.replace("MAR 2026", "MAY 2026").replace(" mar ", " may "))
    assert len(unir({"marzo.pdf": marzo, "mayo.pdf": mayo})) == 12


def test_no_cuenta_dos_veces_el_mismo_mes():
    marzo = leer_texto(EXTRACTO)
    with pytest.raises(ValueError, match="mismo mes"):
        unir({"marzo.pdf": marzo, "marzo (1).pdf": marzo})
