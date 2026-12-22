import random

import pandas as pd

from ingesta.esquema import validar

# Pasan una vez al mes: (día, descripción, valor, tipo)
FIJOS = [
    (1, "NOMINA EMPRESA DEMO SAS", 2_800_000, "ingreso"),
    (2, "TRANSFERENCIA A CAJITA AHORRO", 200_000, "transferencia"),
    (3, "PAGO ARRIENDO", 950_000, "gasto"),
    (8, "NETFLIX.COM", 29_900, "gasto"),
    (12, "SPOTIFY COLOMBIA", 18_900, "gasto"),
    (15, "EPM SERVICIOS PUBLICOS", 145_000, "gasto"),
]

# Pasan varias veces: (descripción, veces al mes, valor mínimo, valor máximo)
VARIABLES = [
    ("RAPPI*COLOMBIA", 6, 18_000, 65_000),
    ("D1 MEDELLIN", 5, 12_000, 90_000),
    ("EXITO", 2, 60_000, 220_000),
    ("UBER *TRIP", 7, 7_000, 28_000),
    ("METRO DE MEDELLIN", 4, 10_000, 30_000),
    ("TOSTAO CAFE Y PAN", 10, 3_500, 12_000),
    ("DROGUERIA CRUZ VERDE", 1, 15_000, 80_000),
]


def generar(inicio="2026-06", meses=6, semilla=42) -> pd.DataFrame:
    azar = random.Random(semilla)
    filas = []

    for mes in pd.period_range(inicio, periods=meses, freq="M"):
        for dia, descripcion, valor, tipo in FIJOS:
            filas.append((f"{mes}-{dia:02d}", descripcion, valor, tipo))

        for nombre, veces, minimo, maximo in VARIABLES:
            for _ in range(max(1, veces + azar.randint(-2, 2))):
                dia = azar.randint(1, mes.days_in_month)
                descripcion = f"{nombre} {azar.randint(1000, 9999)}"
                valor = azar.randrange(minimo, maximo, 100)
                filas.append((f"{mes}-{dia:02d}", descripcion, valor, "gasto"))

    df = pd.DataFrame(filas, columns=["fecha", "descripcion", "valor", "tipo"])
    return validar(df).sort_values("fecha", ignore_index=True)


if __name__ == "__main__":
    df = generar()
    df.to_csv("ejemplos/movimientos_sinteticos.csv", index=False)
    print(f"{len(df)} movimientos guardados")
    print(df.groupby("tipo")["valor"].sum())
