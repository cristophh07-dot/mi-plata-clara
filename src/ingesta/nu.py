"""Lector del extracto en PDF de la cuenta Nu (Colombia)."""

import re
import sys
from getpass import getpass
from pathlib import Path

import pandas as pd
import pdfplumber
from pdfplumber.utils.exceptions import PdfminerException

from ingesta.esquema import validar

MESES = ["ene", "feb", "mar", "abr", "may", "jun",
         "jul", "ago", "sep", "oct", "nov", "dic"]

VALOR = r"([+-])?\$([\d.]+,\d{2})"
MOVIMIENTO = re.compile(rf"^(\d{{2}}) ([a-z]{{3}}) (.+) {VALOR}$")
PERIODO = re.compile(r"\d{2} - (\d{2}) ([A-Z]{3}) (\d{4})")


def a_numero(texto: str) -> float:
    """'1.234.567,89' -> 1234567.89"""
    return float(texto.replace(".", "").replace(",", "."))


def buscar_total(texto: str, etiqueta: str) -> float:
    hallado = re.search(rf"{re.escape(etiqueta)} {VALOR}", texto)
    if not hallado:
        raise ValueError(f"No encontré '{etiqueta}' en el extracto")
    return a_numero(hallado[2])


def es_cuenta_propia(descripcion: str, titular: str) -> bool:
    """True si la plata va o viene de alguien con el mismo nombre del titular."""
    persona = re.sub(r"^(Enviaste a|Recibiste de) ", "", descripcion)
    if persona == descripcion:
        return False
    nombres = set(persona.lower().split())
    return len(nombres) >= 2 and nombres <= set(titular.lower().split())


def leer_texto(texto: str) -> pd.DataFrame:
    """Convierte el texto del extracto en la tabla estándar."""
    periodo = PERIODO.search(texto)
    titular = re.search(r"Llegó tu extracto de .+\n(.+)", texto)
    if not periodo or not titular:
        raise ValueError("Esto no parece un extracto de la cuenta Nu")
    ultimo_dia, mes_corte, anio = periodo.groups()

    filas = []
    for linea in texto.splitlines():
        hallado = MOVIMIENTO.match(linea.strip())
        if not hallado:
            continue
        dia, mes, descripcion, signo, valor = hallado.groups()
        if es_cuenta_propia(descripcion, titular[1]):
            tipo = "transferencia"
        else:
            tipo = "ingreso" if signo == "+" else "gasto"
        fecha = f"{anio}-{MESES.index(mes) + 1:02d}-{dia}"
        filas.append((fecha, descripcion, a_numero(valor), tipo, signo))

    # Control: lo leído debe sumar lo mismo que el resumen del extracto
    for signo, etiqueta in [("+", "Lo que entró a tu cuenta"),
                            ("-", "Lo que salió de tu cuenta")]:
        leido = round(sum(f[2] for f in filas if f[4] == signo), 2)
        esperado = buscar_total(texto, etiqueta)
        if leido != esperado:
            raise ValueError(f"{etiqueta}: leí {leido} y el extracto dice {esperado}")

    # Estos valores solo aparecen como total del mes
    corte = f"{anio}-{MESES.index(mes_corte.lower()) + 1:02d}-{ultimo_dia}"
    for etiqueta, tipo, signo in [("Rendimiento total de tu cuenta", "ingreso", "+"),
                                  ("Impuesto del 4x1000", "gasto", "-"),
                                  ("Costos por retiro", "gasto", "-")]:
        total = buscar_total(texto, etiqueta)
        if total > 0:
            filas.append((corte, etiqueta, total, tipo, signo))

    # Control: saldo inicial + movimientos = saldo final
    saldo = buscar_total(texto, "Tu dinero al inicio del mes")
    saldo += sum(f[2] if f[4] == "+" else -f[2] for f in filas)
    final = buscar_total(texto, "Tu dinero a final del mes")
    if round(saldo, 2) != final:
        raise ValueError(f"Saldo final: me da {saldo:.2f} y el extracto dice {final}")

    tabla = [f[:4] for f in filas]
    return validar(pd.DataFrame(tabla, columns=["fecha", "descripcion", "valor", "tipo"]))


def leer_pdf(ruta: str, contrasena: str = "") -> pd.DataFrame:
    with pdfplumber.open(ruta, password=contrasena) as pdf:
        texto = "\n".join(pagina.extract_text() for pagina in pdf.pages)
    return leer_texto(texto)


def unir(extractos: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Une varios extractos. Falla si el mismo mes viene dos veces."""
    meses = {}
    for nombre, df in extractos.items():
        mes = df["fecha"].max().strftime("%Y-%m")
        if mes in meses:
            raise ValueError(f"{nombre} y {meses[mes]} son del mismo mes ({mes})")
        meses[mes] = nombre
    return pd.concat(extractos.values()).sort_values("fecha", kind="stable", ignore_index=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Uso: python -m ingesta.nu data   (una carpeta o un solo PDF)")
    ruta = Path(sys.argv[1])
    archivos = sorted(ruta.glob("*.pdf")) if ruta.is_dir() else [ruta]
    if not archivos:
        sys.exit(f"No hay archivos PDF en {ruta}")

    contrasena = getpass("Contraseña de los PDF (no se ve al escribir): ")
    extractos = {}
    for archivo in archivos:
        try:
            extractos[archivo.name] = leer_pdf(archivo, contrasena)
        except PdfminerException:
            sys.exit(f"No pude abrir {archivo.name}. Revisa la contraseña.")
        except ValueError as error:
            sys.exit(f"{archivo.name}: {error}")
        print(f"{archivo.name}: {len(extractos[archivo.name])} movimientos")

    try:
        df = unir(extractos)
    except ValueError as error:
        sys.exit(str(error))
    df.to_csv("data/movimientos_nu.csv", index=False)
    print(f"{len(df)} movimientos guardados en data/movimientos_nu.csv")
    print(df.groupby("tipo")["valor"].agg(["count", "sum"]))
