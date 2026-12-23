import pandas as pd
import pytest
from openpyxl import load_workbook

from clasificacion.evaluacion import crear_plantilla, evaluar, leer_etiquetas

DATOS = pd.DataFrame([
    ("2026-06-01", "RAPPI 1234", 30000, "gasto", "Domicilios"),
    ("2026-06-02", "RAPPI 5678", 20000, "gasto", "Domicilios"),
    ("2026-06-03", "UBER", 9000, "gasto", "Transporte"),
    ("2026-06-04", "TIENDA RARA", 50000, "gasto", "Sin clasificar"),
    ("2026-06-05", "Enviaste a Luis Pérez", 10000, "gasto", "Personas"),
], columns=["fecha", "descripcion", "valor", "tipo", "categoria"])


def llenar(ruta, etiquetas):
    libro = load_workbook(ruta)
    for fila in libro["Etiquetas"].iter_rows(min_row=2):
        fila[4].value = etiquetas.get(fila[0].value)
    libro.save(ruta)


def test_plantilla_agrupa_comercios_y_deja_fuera_personas(tmp_path):
    ruta = tmp_path / "e.xlsx"
    assert crear_plantilla(DATOS, ruta) == 3
    textos = [c.value for c in load_workbook(ruta)["Etiquetas"]["A"]]
    assert not any("luis" in t for t in textos)


def test_volver_a_crearla_conserva_lo_etiquetado(tmp_path):
    ruta = tmp_path / "e.xlsx"
    crear_plantilla(DATOS, ruta)
    llenar(ruta, {"rappi": "Mercado"})
    crear_plantilla(DATOS, ruta)
    assert leer_etiquetas(ruta) == {("rappi", "gasto"): "Mercado"}


def test_evaluar_distingue_acierto_error_y_sin_clasificar():
    etiquetas = {("rappi", "gasto"): "Mercado", ("uber", "gasto"): "Transporte",
                 ("tienda rara", "gasto"): "Ropa"}
    cuenta = evaluar(DATOS, etiquetas)["resultado"].value_counts().to_dict()
    assert cuenta == {"error": 2, "acierto": 1, "sin clasificar": 1}


def test_etiqueta_inventada_falla(tmp_path):
    ruta = tmp_path / "e.xlsx"
    crear_plantilla(DATOS, ruta)
    llenar(ruta, {"uber": "Carritos"})
    with pytest.raises(ValueError, match="Carritos"):
        leer_etiquetas(ruta)
