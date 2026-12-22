import pandas as pd
import pytest

from ingesta.esquema import validar


def tabla(**cambios):
    fila = {
        "fecha": "2026-12-01",
        "descripcion": "RAPPI*COLOMBIA 1234",
        "valor": 32900,
        "tipo": "gasto",
    }
    return pd.DataFrame([fila | cambios])


def test_acepta_un_movimiento_correcto():
    assert len(validar(tabla())) == 1


def test_rechaza_valor_negativo():
    with pytest.raises(ValueError, match="positivo"):
        validar(tabla(valor=-32900))


def test_rechaza_tipo_desconocido():
    with pytest.raises(ValueError, match="desconocidos"):
        validar(tabla(tipo="compra"))
