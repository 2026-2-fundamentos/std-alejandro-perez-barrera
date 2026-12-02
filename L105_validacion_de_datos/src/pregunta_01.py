import pandas as pd
from pathlib import Path
import json

RUTA_ACTIVIDAD = Path(__file__).resolve().parents[1]

def leer_gz_csv(ruta: Path) -> pd.DataFrame:
    """
    Lee un archivo CSV comprimido en GZIP y lo devuelve como un DataFrame de pandas.
    """
    return pd.read_csv(ruta, compression="gzip")

def supplier_id_repetido(df: pd.DataFrame) -> int:
    """
    Cuenta la cantidad de filas cuyo `supplier_id` aparece más de una vez.
    """
    return int(df['supplier_id'].duplicated(keep=False).sum())

def correo_invalido(df: pd.DataFrame) -> int:
    """
    Verifica si un correo electrónico es inválido y retorna el conteo de inálidos.
    """
    copia_df = df.copy()
    copia_df["contact_email"] = copia_df["contact_email"].str.strip()
    
    # Convertir a minúsculas
    copia_df["contact_email"] = copia_df["contact_email"].str.lower()

    # Quitar 'sin correo' y reemplazarlo por NaN
    copia_df["contact_email"] = copia_df["contact_email"].replace("sin correo", pd.NA)

    # Retornar nulos
    return int(copia_df["contact_email"].isnull().sum())

def valor_invalido(df: pd.DataFrame) -> int:
    """
    Contar cuantos valores de la columna `units` no son enteros positivos.
    """
    return int((df["units"] < 0).sum())


def main():
    """
    Antes de limpiar o analizar un conjunto de datos, un analista debe
    documentar qué problemas tiene. En este laboratorio usted no va a limpiar
    `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
    de sus problemas, tal como están en el archivo.

    Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
    encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
    inicio y al final (y cualquier marca BOM) y reemplace los espacios
    internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
    `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
    `units`, `unit_price` y `contact_email`.

    Escriba el reporte en `submission/data_quality_report.json` con estas
    claves:

    - `row_count`: cantidad de filas de datos.
    - `column_count`: cantidad de columnas.
    - `missing_required_columns`: lista ordenada de columnas requeridas que no
      están en el archivo.
    - `unexpected_columns`: lista ordenada de columnas del archivo que no son
      requeridas.
    - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
    - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
      aparece más de una vez (cuente todas esas filas, no solo las
      repetidas).
    - `missing_value_count_by_column`: diccionario con la cantidad de valores
      faltantes de cada columna. Considere faltantes las celdas vacías y las
      que contienen `N/A`.
    - `invalid_email_count`: cantidad de valores de `contact_email` que no
      tienen la forma `usuario@dominio.extension`.
    - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
      enteros positivos. Los valores faltantes no se cuentan aquí.
    - `country_values`: lista ordenada de los valores distintos de `country`,
      escritos exactamente como aparecen en el archivo.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "row_count": 103,
          "column_count": 11,
          "missing_required_columns": [],
          ...
          "country_values": [" Colombia ", "CO", ...]
        }
    """
    df = leer_gz_csv(RUTA_ACTIVIDAD / "data" / "ventas.csv.gz")

    # Normalizar los encabezados
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # Definir las columnas requeridas
    columnas_requeridas = {
        "supplier_id",
        "supplier",
        "country",
        "city",
        "purchase_date",
        "amount",
        "discount",
        "weight",
        "units",
        "unit_price",
        "contact_email"
    }

    # Calcular el reporte
    reporte = {
        "row_count": df.shape[0],
        "column_count": df.shape[1],
        "missing_required_columns": sorted(columnas_requeridas - set(df.columns)),
        "unexpected_columns": sorted(set(df.columns) - columnas_requeridas),
        "duplicate_row_count": int(df.duplicated().sum()),
        "duplicate_supplier_id_row_count": supplier_id_repetido(df),
        "missing_value_count_by_column": {
            col: int(df[col].isnull().sum() + (df[col] == "N/A").sum())
            for col in df.columns
        },
        "invalid_email_count": correo_invalido(df),
        "invalid_unit_count": valor_invalido(df),
        "country_values": sorted(df["country"].unique())
    }

    # Guardar el reporte en un archivo JSON
    reporte_path = RUTA_ACTIVIDAD / "submission" / "data_quality_report.json"
    reporte_path.parent.mkdir(parents=True, exist_ok=True)

    with open(reporte_path, "w") as f:
        
        json.dump(reporte, f, indent=4)

if __name__ == "__main__":
    main()