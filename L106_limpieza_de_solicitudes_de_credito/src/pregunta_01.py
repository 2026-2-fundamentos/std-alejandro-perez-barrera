import pandas as pd
from pathlib import Path

RUTA_ACTIVIDAD = Path(__file__).resolve().parents[1]

def leer_gz_csv(ruta: Path) -> pd.DataFrame:
    """
    Lee un archivo CSV comprimido en GZIP y lo devuelve como un DataFrame de pandas.
    """
    return pd.read_csv(ruta, compression="gzip", sep=";")

def guardar_csv(df: pd.DataFrame, ruta: Path) -> None:
    """
    Guarda un DataFrame de pandas en un archivo CSV usando punto y coma como separador y sin índice.
    """
    df.to_csv(ruta, sep=";", index=False)

def limpiar_encabezado(df: pd.DataFrame) -> pd.DataFrame:
    """
    Colocar el nombre correcto para las columnas del DataFrame y borrar indice intempestivo.
    """

    df = df.drop(df.columns[0], axis=1)
    
    df.columns = ["sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "estrato",
        "comuna_ciudadano",
        "fecha_de_beneficio",
        "monto_del_credito",
        "línea_credito"]

    return df

def pasar_a_minusculas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Pasa a minúsculas los campos de texto del DataFrame.
    """
    columnas_texto = ["sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "línea_credito"]

    for columna in columnas_texto:
        df[columna] = df[columna].str.lower()

    return df

def normalizar_espacios(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normaliza los espacios en los campos de texto del DataFrame.
    """
    columnas_texto = ["sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "línea_credito"]

    for columna in columnas_texto:
        df[columna] = (
            df[columna]
            .str.lower()
            .str.replace("-", " ", regex=False)
            .str.replace("_", " ", regex=False)
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )

    return df

def hacer_estrato_entero(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convierte la columna 'estrato' a números enteros.
    """
    df["estrato"] = pd.to_numeric(df["estrato"], errors='coerce').astype('Int64')
    return df

def hacer_monto_entero(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convierte la columna 'monto_del_credito' a números enteros.
    """
    def quitar_pesos(valor):
        if isinstance(valor, str):
            return valor.replace("$", "").replace(",", "")
        return valor

    df["monto_del_credito"] = df["monto_del_credito"].apply(quitar_pesos)
    df["monto_del_credito"] = pd.to_numeric(df["monto_del_credito"], errors='coerce').astype('Int64')
    return df

def limpiar_fecha(df):

    def convert_yyyy_s_mm_s_dd_to_yyyy_mm_dd(series):
        # Convierte fechas en formato "YYYY/MM/DD" a "YYYY-MM-DD"
        series = series.str.replace(r"(\d{4})/(\d{2})/(\d{2})", r"\1-\2-\3", regex=True)
        return series

    def convert_mmddyyyy_to_yyyy_mm_dd(series):
        # Corrige solo fechas con el día primero, cuando el día es mayor que 12.
        def convert_date(match):
            g1, g2, g3 = match.groups()
            if int(g2) > 12:  # el dia aparece en la mitad
                return f"{g3}-{g1}-{g2}"
            return f"{g3}-{g2}-{g1}"

        return series.str.replace(r"(\d{2})/(\d{2})/(\d{4})", convert_date, regex=True)

    def convert_dd_mm_yyyy_to_yyyy_mm_dd_separated_with_dots(series):
        # Corrige fechas en formato "DD.MM.YYYY" a "YYYY-MM-DD"
        return series.str.replace(r"(\d{2})\.(\d{2})\.(\d{4})", r"\3-\2-\1", regex=True)

    def convert_dd_mm_yy_to_yyyy_mm_dd_separated_with_hyphens(series):
        # Corrige fechas en formato "DD-MM-YY" a "YYYY-MM-DD"
        return series.str.replace(
            r"^(\d{2})-(\d{2})-(\d{2})$", r"20\3-\2-\1", regex=True
        )

    def convert_d_mm_yyyy_to_yyyy_mm_dd_separated_with_slashes(series):
        # Corrige fechas en formato "D/MM/YYYY" a "YYYY-MM-DD", añadendo un cero delante del día
        return series.str.replace(r"^(\d{1})/(\d{2})/(\d{4})$", r"\3-\2-0\1", regex=True)

    df["fecha_de_beneficio"] = df["fecha_de_beneficio"].str.strip()
    df["fecha_de_beneficio"] = convert_yyyy_s_mm_s_dd_to_yyyy_mm_dd(df["fecha_de_beneficio"])
    df["fecha_de_beneficio"] = convert_mmddyyyy_to_yyyy_mm_dd(df["fecha_de_beneficio"])
    df["fecha_de_beneficio"] = convert_dd_mm_yyyy_to_yyyy_mm_dd_separated_with_dots(
        df["fecha_de_beneficio"]
    )
    df["fecha_de_beneficio"] = convert_dd_mm_yy_to_yyyy_mm_dd_separated_with_hyphens(
        df["fecha_de_beneficio"]
    )
    df["fecha_de_beneficio"] = convert_d_mm_yyyy_to_yyyy_mm_dd_separated_with_slashes(
        df["fecha_de_beneficio"]
    )
    return df

def quitar_incompletos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Elimina los registros incompletos del DataFrame, excepto aquellos con valores faltantes en 'comuna_ciudadano'.
    """
    df = df.dropna(subset=df.columns.difference(["comuna_ciudadano"]))
    return df

def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden. CHK
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles. CHK
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`. CHK
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse. CHK
    - No hay registros duplicados. CHK

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """

    df = leer_gz_csv(RUTA_ACTIVIDAD / "data" / "solicitudes_de_credito.csv.gz")
    df = limpiar_encabezado(df)
    df = pasar_a_minusculas(df)
    df = normalizar_espacios(df)
    df = hacer_estrato_entero(df)
    df = hacer_monto_entero(df)
    df = limpiar_fecha(df)
    df = quitar_incompletos(df)
    df = df.drop_duplicates()
    guardar_csv(df, RUTA_ACTIVIDAD / "submission" / "solicitudes_de_credito.csv")
    print(df.head())
    print(len(df))


if __name__ == "__main__":
    pregunta_01()