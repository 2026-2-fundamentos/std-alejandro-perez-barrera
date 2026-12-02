import pandas as pd
from pathlib import Path

RUTA_ACTIVIDAD = Path(__file__).resolve().parents[1]

def leer_gz_csv(ruta: Path) -> pd.DataFrame:
    """
    Lee un archivo CSV comprimido en GZIP y lo devuelve como un DataFrame de pandas.
    """
    return pd.read_csv(ruta, compression="gzip")

df = leer_gz_csv(RUTA_ACTIVIDAD / "data" / "ventas.csv.gz")

duplicates = df[df.duplicated(subset=['supplier'], keep=False)]
print(duplicates)