"""Clasificación con reglas: la línea base antes de usar un LLM."""

import csv
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

from clasificacion.categorias import CATEGORIAS, COMERCIOS, SIN_CLASIFICAR

REGLAS_PERSONALES = Path("data/reglas_personales.csv")

# Texto que no dice nada del comercio
RUIDO = re.compile(r"^compra en | con tarjeta debito$|^mercado pago ?\*|^dlo ?\*| \d{4}$")
ENTRE_CUENTAS = re.compile(r"^(enviaste a|recibiste de) ")
EMPRESA = re.compile(r"\b(sas|s\.a\.s|s\.a|sa|ltda|banco)\b")


def normalizar(descripcion: str) -> str:
    """'Compra en DLO*DiDi Food con tarjeta débito' -> 'didi food'"""
    texto = unicodedata.normalize("NFD", descripcion.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    anterior = None
    while texto != anterior:
        anterior = texto
        texto = RUIDO.sub("", texto).strip()
    return texto


def leer_reglas_personales(ruta: Path = REGLAS_PERSONALES) -> list[tuple[str, str]]:
    if not ruta.exists():
        return []
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        reglas = [(normalizar(f["texto"]), f["categoria"]) for f in csv.DictReader(archivo)]
    malas = {c for _, c in reglas} - set(CATEGORIAS)
    if malas:
        raise ValueError(f"Categorías que no existen en {ruta}: {malas}")
    return reglas


def clasificar(descripcion: str, tipo: str, personales=()) -> str:
    if tipo == "transferencia":
        return "Transferencia propia"

    texto = normalizar(descripcion)
    for patron, categoria in [*personales, *COMERCIOS]:
        if re.search(rf"\b{re.escape(patron)}\b", texto):
            return categoria

    # Ante la duda es una persona: así su nombre nunca llega al LLM
    if ENTRE_CUENTAS.match(texto) and not EMPRESA.search(texto):
        return "Personas"
    return SIN_CLASIFICAR


def clasificar_tabla(df: pd.DataFrame, personales=()) -> pd.DataFrame:
    categorias = [clasificar(d, t, personales) for d, t in zip(df["descripcion"], df["tipo"])]
    return df.assign(categoria=categorias)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Uso: python -m clasificacion.reglas data/movimientos_nu.csv")
    df = clasificar_tabla(pd.read_csv(sys.argv[1]), leer_reglas_personales())
    df.to_csv("data/clasificados.csv", index=False)

    resumen = df.groupby(["tipo", "categoria"])["valor"].agg(["count", "sum"])
    print(resumen.sort_values(["tipo", "sum"], ascending=[True, False]))

    faltan = df[df["categoria"] == SIN_CLASIFICAR]
    print(f"\nClasificados por reglas: {len(df) - len(faltan)} de {len(df)}")
    if len(faltan):
        print("Faltan:")
        print(faltan[["descripcion", "valor"]].to_string(index=False))
