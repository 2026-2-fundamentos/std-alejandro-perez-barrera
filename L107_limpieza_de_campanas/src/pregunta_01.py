import pandas as pd
from pathlib import Path

RUTA_ACTIVIDAD = Path(__file__).resolve().parents[1]

TRADUCCION_MESES = {
    "jan": "01", "feb": "02", "mar": "03", "apr": "04",
    "may": "05", "jun": "06", "jul": "07", "aug": "08",
    "sep": "09", "oct": "10", "nov": "11", "dec": "12"
}

def leer_gz_csv(ruta: Path) -> pd.DataFrame:
    """
    Lee un archivo CSV comprimido en GZIP y lo devuelve como un DataFrame de pandas.
    """
    return pd.read_csv(ruta, compression="gzip")

def guardar_csv(df: pd.DataFrame, ruta: Path) -> None:
    """
    Guarda un DataFrame de pandas como un archivo CSV sin comprimir, sin el índice.
    """
    df.to_csv(ruta, index=False)

def limpiar_client(df: pd.DataFrame) -> pd.DataFrame:
    """
    Limpia y transforma el DataFrame de clientes según las especificaciones.
    """

    df['client_id'] = df['client_id'].astype(int)
    df['age'] = df['age'].astype(int)

    # Quitar puntos y reemplazar guiones por guiones bajos en la columna 'job'
    df["job"] = df["job"].str.replace(".", "", regex=False).str.replace("-", "_", regex=False)


    # Reemplazar puntos por '_' y cambiar 'unknown' por NaN en la columna 'education'
    df["education"] = df["education"].replace("unknown", pd.NA).str.replace(".", "_", regex=False)

    # En credit_default y mortgage, escribir 1 si el valor es 'yes' y 0 en cualquier otro caso
    df["credit_default"] = df["credit_default"].apply(lambda x: 1 if x == "yes" else 0)
    df["mortgage"] = df["mortgage"].apply(lambda x: 1 if x == "yes" else 0)

    return df

def limpiar_campaign(df: pd.DataFrame) -> pd.DataFrame:

    df['client_id'] = df['client_id'].astype(int)
    df['number_contacts'] = df['number_contacts'].astype(int)
    df['contact_duration'] = df['contact_duration'].astype(int)
    df['previous_campaign_contacts'] = df['previous_campaign_contacts'].astype(int)

    df['previous_outcome'] = df['previous_outcome'].apply(lambda x: 1 if x == "success" else 0)

    df['campaign_outcome'] = df['campaign_outcome'].apply(lambda x: 1 if x == "yes" else 0)

    return df

def construir_last_contact_date(df: pd.DataFrame) -> pd.DataFrame:
    """
    Construye la columna 'last_contact_date' a partir de las columnas 'month' y 'day',
    usando el año 2022 y el formato AAAA-MM-DD.
    """

    df['month'] = df['month'].str.strip().str.lower().map(TRADUCCION_MESES)

    df['last_contact_date'] = pd.to_datetime(
        df['day'].astype(str) + '-' + df['month'] + '-2022', format='%d-%m-%Y'
    ).dt.strftime('%Y-%m-%d')

    return df

def limpiar_economics(df: pd.DataFrame) -> pd.DataFrame:
    df['client_id'] = df['client_id'].astype(int)
    df['cons_price_idx'] = df['cons_price_idx'].astype(float)
    df['euribor_three_months'] = df['euribor_three_months'].astype(float)

    return df


def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Los datos de una campaña de mercadeo bancario llegaron repartidos en diez
    archivos comprimidos, `data/bank-marketing-campaing-*.csv.gz`, con
    información mezclada del cliente, de la campaña y del contexto económico.
    Su tarea es leerlos directamente desde los archivos comprimidos, sin
    descomprimirlos a mano, y separarlos en tres tablas limpias.

    Guarde cada tabla como un CSV sin comprimir en `submission/`, sin el índice
    de Pandas y con las columnas en el orden indicado:

    1. `client.csv`: `client_id`, `age`, `job`, `marital`, `education`,
       `credit_default` y `mortgage`.
       - En `job`, elimine los puntos y cambie los guiones por guiones bajos. CHK
       - En `education`, cambie los puntos por guiones bajos y deje el valor
         `unknown` como faltante. CHK
       - En `credit_default` y `mortgage`, escriba 1 si el valor es `yes` y 0
         en cualquier otro caso.

    2. `campaign.csv`: `client_id`, `number_contacts`, `contact_duration`,
       `previous_campaign_contacts`, `previous_outcome`, `campaign_outcome` y
       `last_contact_date`.
       - En `previous_outcome`, escriba 1 si el valor es `success` y 0 en
         cualquier otro caso. CHK
       - En `campaign_outcome`, escriba 1 si el valor es `yes` y 0 en
         cualquier otro caso. CHK
       - Construya `last_contact_date` a partir de las columnas `month` y
         `day`, usando el año 2022 y el formato `AAAA-MM-DD`. CHK

    3. `economics.csv`: `client_id`, `cons_price_idx` y
       `euribor_three_months`.

    La función también debe retornar las tres tablas, en el orden `client`,
    `campaign` y `economics`.

    Ejemplo del formato de `campaign.csv`:

        client_id,number_contacts,contact_duration,...,last_contact_date
        0,1,261,...,2022-05-13
        ...
    """

    # Para client.csv
    columnas_client = [
        "client_id", "age", "job", "marital", "education", "credit_default",
        "mortgage"
    ]
    df_client = pd.concat(
        [leer_gz_csv(RUTA_ACTIVIDAD / f"data/bank-marketing-campaing-{i}.csv.gz") for i in range(0, 10)],
        ignore_index=True
    )
    df_client = df_client[columnas_client]

    df_client = limpiar_client(df_client)

    guardar_csv(df_client, RUTA_ACTIVIDAD / "submission/client.csv")


    # Para campaign.csv
    columnas_campaign = [
        "client_id", "number_contacts", "contact_duration",
        "previous_campaign_contacts", "previous_outcome", "campaign_outcome",
        "last_contact_date"
    ]

    df_campaign = pd.concat(
        [leer_gz_csv(RUTA_ACTIVIDAD / f"data/bank-marketing-campaing-{i}.csv.gz") for i in range(0, 10)],
        ignore_index=True
    )

    df_campaign = limpiar_campaign(df_campaign)

    df_campaign = construir_last_contact_date(df_campaign)

    df_campaign = df_campaign[columnas_campaign]

    guardar_csv(df_campaign, RUTA_ACTIVIDAD / "submission/campaign.csv")


    # Para economics.csv
    columnas_economics = ["client_id", "cons_price_idx", "euribor_three_months"]

    df_economics = pd.concat(
        [leer_gz_csv(RUTA_ACTIVIDAD / f"data/bank-marketing-campaing-{i}.csv.gz") for i in range(0, 10)],
        ignore_index=True
    )

    df_economics = limpiar_economics(df_economics)

    df_economics = df_economics[columnas_economics]

    guardar_csv(df_economics, RUTA_ACTIVIDAD / "submission/economics.csv")


    return df_client, df_campaign, df_economics

if __name__ == "__main__":
    clean_campaign_data()
