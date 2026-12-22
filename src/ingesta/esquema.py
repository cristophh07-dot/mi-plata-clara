import pandas as pd

COLUMNAS = ["fecha", "descripcion", "valor", "tipo"]
TIPOS = {"ingreso", "gasto", "transferencia"}


def validar(df: pd.DataFrame) -> pd.DataFrame:
    """Devuelve la tabla estándar, o falla explicando qué está mal."""
    faltan = [c for c in COLUMNAS if c not in df.columns]
    if faltan:
        raise ValueError(f"Faltan columnas: {faltan}")

    df = df[COLUMNAS].copy()
    df["fecha"] = pd.to_datetime(df["fecha"])
    df["valor"] = pd.to_numeric(df["valor"])

    if df.isna().any().any():
        raise ValueError("Hay celdas vacías")
    if (df["valor"] <= 0).any():
        raise ValueError("El valor siempre es positivo; el signo lo da 'tipo'")
    raros = set(df["tipo"]) - TIPOS
    if raros:
        raise ValueError(f"Tipos desconocidos: {raros}")

    return df
