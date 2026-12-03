import pandas as pd
from pathlib import Path
import json

RUTA_ACTIVIDAD = Path(__file__).resolve().parents[1]

def leer_gz_csv(ruta: Path) -> pd.DataFrame:
    """
    Lee un archivo CSV comprimido en GZIP y lo devuelve como un DataFrame de pandas.
    """
    return pd.read_csv(ruta, compression="gzip")

def medir_riesgo_original(df):

    cuasi_identificadores = ["age", "sex", "bmi", "children", "region"]
    clases = df.groupby(cuasi_identificadores).size()

    k_original = int(clases.min())
    registros_unicos = int((clases == 1).sum())
    return k_original, registros_unicos

def generalizar(df_in: pd.DataFrame) -> pd.DataFrame:
    """
    Generaliza los cuasi-identificadores según las reglas especificadas.
    """
    df = df_in.copy()

    # Generalizar age
    df["age_group"] = pd.cut(
        df["age"], 
        bins=[18, 30, 40, 50, 65], 
        labels=["18-29", "30-39", "40-49", "50-64"],
        right=False
    )

    # Generalizar bmi
    df["bmi_group"] = pd.cut(
        df["bmi"], 
        bins=[0, 18.5, 25, 30, float("inf")], 
        labels=["bajo peso", "normal", "sobrepeso", "obesidad"],
        right=False
    )

    # Generalizar children
    df["children_group"] = pd.cut(
        df["children"], 
        bins=[0, 1, 3, float("inf")], 
        labels=["0", "1-2", "3+"],
        right=False
    )

    return df

def evaluar_esquema(df, cuasi_identificadores, k=5):

    grupos = df.groupby(cuasi_identificadores, observed=True)

    clases = grupos.size()

    # Tamaño de cada clase de equivalencia
    tamanos = grupos["smoker"].transform("size")

    # Registros publicables: aquellos que pertenecen a clases con al menos k registros
    registros_publicables = df[tamanos >= k].copy()

    # Clases publicables: aquellas con al menos k registros
    clases_publicables = registros_publicables.groupby(
        cuasi_identificadores, 
        observed=True
    )["smoker"].agg(["size", "nunique"])

    # Clases sin diversidad en el atributo sensible
    clases_sin_diversidad = clases_publicables[clases_publicables["nunique"] == 1]

    # Cocinar el reporte del esquema
    reporte_esquema = {
        "quasi_identifiers": cuasi_identificadores,
        "equivalence_classes": int(len(clases)),
        "k_before_suppression": int(tamanos.min()),
        "suppressed_records": int(len(df) - len(registros_publicables)),
        "published_records": int(len(registros_publicables)),
        "published_classes": int(len(clases_publicables)),
        "classes_without_smoker_diversity": int(len(clases_sin_diversidad)),
        "records_without_smoker_diversity": int(clases_sin_diversidad["size"].sum())
    }

    return registros_publicables, reporte_esquema

def pregunta_01():
    """
    Una aseguradora quiere publicar datos de sus afiliados para que un grupo
    de investigación estudie el costo de los seguros, sin que nadie pueda
    reconocer a una persona. El archivo `data/insurance.csv.gz` tiene una fila
    por afiliado con su edad (`age`), sexo (`sex`), índice de masa corporal
    (`bmi`), número de hijos (`children`), si fuma (`smoker`), región
    (`region`) y el costo de su seguro (`charges`).

    El archivo no tiene nombres ni documentos, pero eso no basta: la edad, el
    sexo, el índice de masa corporal, el número de hijos y la región son
    cuasi-identificadores, porque combinados pueden señalar a una persona.
    `smoker` es el atributo sensible que se quiere proteger.

    En este laboratorio usted va a medir el riesgo de reidentificación y a
    decidir qué publicar. Use estas definiciones:

    - Una clase de equivalencia es un grupo de registros con los mismos
      valores en todos los cuasi-identificadores. Un conjunto de datos cumple
      k-anonimato si toda clase tiene al menos k registros. Use k = 5.
    - `age_group`: `18-29`, `30-39`, `40-49` o `50-64`.
    - `bmi_group`: `bajo peso` (menos de 18.5), `normal` (desde 18.5 y menos
      de 25), `sobrepeso` (desde 25 y menos de 30) u `obesidad` (30 o más).
    - `children_group`: `0`, `1-2` o `3+`.

    Evalúe dos esquemas de generalización:

    - `with_children`: `age_group`, `sex`, `bmi_group`, `children_group` y
      `region`.
    - `without_children`: `age_group`, `sex`, `bmi_group` y `region`; el
      número de hijos no se publica.

    En cada esquema, suprima (no publique) los registros de las clases con
    menos de 5 registros. Luego, entre las clases publicadas, identifique las
    que no tienen diversidad en el atributo sensible, es decir, aquellas en
    las que todos los afiliados fuman o ninguno fuma: en esas clases, saber
    que alguien pertenece a ellas revela si fuma.

    Escriba `submission/privacy_report.json` con estas claves:

    - `original_k`: el menor tamaño de clase usando los cuasi-identificadores
      originales, sin generalizar.
    - `original_unique_records`: cuántos registros son los únicos de su clase
      con los cuasi-identificadores originales.
    - `schemes`: un diccionario con una entrada por esquema (`with_children` y
      `without_children`), cada una con las claves `quasi_identifiers` (la
      lista de columnas del esquema), `equivalence_classes` (clases antes de
      suprimir), `k_before_suppression`, `suppressed_records`,
      `published_records`, `published_classes`,
      `classes_without_smoker_diversity` y
      `records_without_smoker_diversity`.
    - `selected_scheme`: el esquema que suprime menos registros.
    - `mean_charges_original` y `mean_charges_published`: el costo promedio
      de todos los afiliados y el de los registros publicados con el esquema
      seleccionado.
    - `smoker_rate_original` y `smoker_rate_published`: la proporción de
      fumadores en ambos casos.

    Escriba también `submission/insurance_published.csv`, sin el índice de
    Pandas, con los registros publicados del esquema seleccionado, en el
    mismo orden del archivo original, y las columnas del esquema seguidas de
    `smoker` y `charges`.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "original_k": 1,
          "original_unique_records": 1330,
          "schemes": {
            "with_children": {
              "quasi_identifiers": ["age_group", "sex", ...],
              "equivalence_classes": 278,
              ...
            },
            ...
          },
          ...
        }
    """

    df = leer_gz_csv(RUTA_ACTIVIDAD / "data" / "insurance.csv.gz")

    k_original, registros_unicos = medir_riesgo_original(df)

    print(f"Medición del riesgo original: k = {k_original}, registros únicos = {registros_unicos}")

    df_generalizado = generalizar(df)

    # Esquemas
    esquemas = {
        "with_children": [
            "age_group",
            "sex",
            "bmi_group",
            "children_group",
            "region"
        ],
        "without_children": [
            "age_group",
            "sex",
            "bmi_group",
            "region"
        ]
    }

    reportes = {}
    registros_publicables_esquemas = {}

    # Evaluar cada esquema
    for nombre_esquema, cuasi_identificadores in esquemas.items():
        registros_publicables, reporte_esquema = evaluar_esquema(df_generalizado, cuasi_identificadores)

        reportes[nombre_esquema] = reporte_esquema
        registros_publicables_esquemas[nombre_esquema] = registros_publicables

    # Seleccionar el esquema que suprime menos registros
    esquema_seleccionado = min(reportes, key=lambda x: reportes[x]["suppressed_records"])

    # Seleccionar las columnas a publicar
    columnas_selectas = esquemas[esquema_seleccionado] + ["smoker", "charges"]

    df_publicado = registros_publicables_esquemas[esquema_seleccionado][columnas_selectas]

    # Reporte
    reporte_final = {
        "original_k": k_original,
        "original_unique_records": registros_unicos,
        "schemes": reportes,
        "selected_scheme": esquema_seleccionado,
        "mean_charges_original": float(df["charges"].mean()),
        "mean_charges_published": float(df_publicado["charges"].mean()),
        "smoker_rate_original": float((df["smoker"] == "yes").mean()),
        "smoker_rate_published": float((df_publicado["smoker"] == "yes").mean())
    }
    
    # Guardar el reporte en un archivo JSON
    with open(RUTA_ACTIVIDAD / "submission" / "privacy_report.json", "w") as archivo:
        json.dump(reporte_final, archivo, indent=4, ensure_ascii=False)

    # Guardar los registros publicados en un archivo CSV
    df_publicado.to_csv(RUTA_ACTIVIDAD / "submission" / "insurance_published.csv", index=False)

    # Retornar el reporte final
    return reporte_final

if __name__ == "__main__":
    pregunta_01()
