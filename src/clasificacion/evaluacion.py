"""Etiquetar comercios a mano y medir cuánto acierta la clasificación."""

import argparse
from pathlib import Path

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font
from openpyxl.worksheet.datavalidation import DataValidation

from clasificacion.categorias import CATEGORIAS, SIN_CLASIFICAR
from clasificacion.reglas import normalizar

CLASIFICADOS = Path("data/clasificados.csv")
ETIQUETAS = Path("data/etiquetas.xlsx")

# No se etiquetan: dependen del nombre de la persona, no del comercio
FUERA = ["Personas", "Transferencia propia"]


def por_evaluar(df: pd.DataFrame) -> pd.DataFrame:
    df = df[~df["categoria"].isin(FUERA)]
    return df.assign(comercio=df["descripcion"].map(normalizar))


def leer_etiquetas(ruta: Path) -> dict[tuple[str, str], str]:
    """Devuelve {(comercio, tipo): categoría} solo con las filas ya llenas."""
    filas = load_workbook(ruta)["Etiquetas"].iter_rows(min_row=2, values_only=True)
    etiquetas = {(f[0], f[1]): f[4] for f in filas if f[0] and f[4]}
    malas = set(etiquetas.values()) - set(CATEGORIAS)
    if malas:
        raise ValueError(f"Categorías que no existen: {malas}")
    return etiquetas


def crear_plantilla(df: pd.DataFrame, ruta: Path) -> int:
    """Un renglón por comercio. Si el archivo ya existe, conserva lo etiquetado."""
    previas = leer_etiquetas(ruta) if ruta.exists() else {}
    comercios = (por_evaluar(df).groupby(["comercio", "tipo"])["valor"]
                 .agg(["count", "sum"]).sort_values("sum", ascending=False))

    libro = Workbook()
    hoja = libro.active
    hoja.title = "Etiquetas"
    hoja.append(["comercio", "tipo", "veces", "total", "categoria correcta"])
    for (comercio, tipo), fila in comercios.iterrows():
        hoja.append([comercio, tipo, int(fila["count"]), float(fila["sum"]),
                     previas.get((comercio, tipo))])

    lista = libro.create_sheet("Categorias")
    opciones = [c for c in CATEGORIAS if c != SIN_CLASIFICAR]
    for categoria in opciones:
        lista.append([categoria])
    menu = DataValidation(type="list", formula1=f"Categorias!$A$1:$A${len(opciones)}")
    hoja.add_data_validation(menu)
    menu.add(f"E2:E{len(comercios) + 1}")

    for celda in hoja[1]:
        celda.font = Font(bold=True)
    for columna, ancho in zip("ABCDE", [42, 12, 8, 16, 26]):
        hoja.column_dimensions[columna].width = ancho
    for celda in hoja["D"][1:]:
        celda.number_format = "#,##0"
    hoja.freeze_panes = "A2"
    libro.save(ruta)
    return len(comercios)


def evaluar(df: pd.DataFrame, etiquetas: dict[tuple[str, str], str]) -> pd.DataFrame:
    """Agrega la categoría correcta y el resultado de cada movimiento etiquetado."""
    df = por_evaluar(df)
    df["correcta"] = [etiquetas.get(par) for par in zip(df["comercio"], df["tipo"])]
    df = df[df["correcta"].notna()].copy()
    df["resultado"] = "error"
    df.loc[df["categoria"] == df["correcta"], "resultado"] = "acierto"
    df.loc[df["categoria"] == SIN_CLASIFICAR, "resultado"] = "sin clasificar"
    return df


def main() -> None:
    opciones = argparse.ArgumentParser(prog="python -m clasificacion.evaluacion")
    opciones.add_argument("accion", choices=["etiquetar", "medir"])
    opciones.add_argument("--sin", metavar="AAAA-MM", help="mes que no se tiene en cuenta")
    args = opciones.parse_args()
    df = pd.read_csv(CLASIFICADOS)

    if args.accion == "etiquetar":
        try:
            print(f"{crear_plantilla(df, ETIQUETAS)} comercios en {ETIQUETAS}")
        except PermissionError:
            raise SystemExit("Cierra etiquetas.xlsx en Excel y vuelve a intentar.")
        return

    if args.sin:
        df = df[~df["fecha"].str.startswith(args.sin)]
    total = len(por_evaluar(df))
    medido = evaluar(df, leer_etiquetas(ETIQUETAS))
    if medido.empty:
        raise SystemExit("Todavía no hay comercios etiquetados.")
    print(f"Movimientos con etiqueta: {len(medido)} de {total}\n")

    resumen = medido.groupby("resultado")["valor"].agg(movimientos="count", plata="sum")
    print((resumen / resumen.sum() * 100).round(1).astype(str) + " %")
    errores = medido[medido["resultado"] == "error"]
    if len(errores):
        print("\nErrores:")
        print(errores.groupby(["comercio", "categoria", "correcta"]).size().to_string())


if __name__ == "__main__":
    main()
