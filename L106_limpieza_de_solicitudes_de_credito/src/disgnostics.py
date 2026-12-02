from pathlib import Path

import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "solicitudes_de_credito.csv.gz"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "solicitudes_de_credito.csv"

def leer_csv(ruta: Path) -> pd.DataFrame:
    """
    Lee un archivo CSV y lo devuelve como un DataFrame de pandas.
    """
    return pd.read_csv(ruta, sep=";")


def main():
    df = leer_csv(OUTPUT_FILE)
    series = df["línea_credito"]

    #series = series.replace(r"\d", "d", regex=True)

    #series = series[series.str.match(r"\d{2}/\d{2}/\d{4}")]

    #series = series.drop_duplicates()
    series = series.sort_values(ascending=True)
    series = series.to_list()
    series = set(bool(pd.notna(x)) for x in series)
    #series = [type(dato).__name__ for dato in series]
    # series = sorted(series, key=lambda x: len(x))

    for value in series:
        print(repr(value))


if __name__ == "__main__":
    main()




