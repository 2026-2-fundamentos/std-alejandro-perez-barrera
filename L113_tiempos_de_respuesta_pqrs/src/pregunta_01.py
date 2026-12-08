import pandas as pd
from pathlib import Path
import numpy as np

RUTA_ACTIVIDAD = Path(__file__).resolve().parents[1]

def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una entidad pública recibe peticiones, quejas, reclamos y sugerencias
    (PQRS) por dos canales, la página web y las cartas, y la ley le da 15 días
    hábiles para responder cada una. Su tarea es medir si la entidad cumple
    ese plazo.

    Los archivos `data/historical_requests_web.csv.gz` y
    `data/historical_requests_letter.csv.gz` tienen una fila por solicitud
    recibida entre 2016 y 2021 por cada canal, con su identificador
    (`record_id`), la fecha de entrada (`in_date`), el día de la semana de
    entrada (`day_name`) y la fecha de respuesta (`out_date`). Si `out_date`
    está vacía, la solicitud todavía no ha sido respondida.

    Tenga en cuenta lo siguiente:

    - Algunas solicitudes aparecen repetidas: elimine las filas idénticas
      dentro de cada canal, para contar cada solicitud una sola vez. Las
      filas sin `record_id` son solicitudes válidas.
    - Llame `letter` al canal de las cartas y `web` al de la página web.
    - Los días hábiles de respuesta son los días de lunes a viernes
      posteriores a la fecha de entrada, hasta la fecha de respuesta
      incluida. Por ejemplo, una solicitud que entra un viernes y se responde
      el lunes siguiente tardó 1 día hábil. No considere los festivos.
    - Los días calendario de respuesta son la diferencia entre la fecha de
      respuesta y la de entrada.
    - Una solicitud cumple el plazo si fue respondida en 15 días hábiles o
      menos. Una solicitud pendiente no ha cumplido el plazo.
    - `on_time_rate` es la proporción de solicitudes que cumplen el plazo,
      sobre el total de solicitudes, incluidas las pendientes.
    - Las medianas de días se calculan solamente con las solicitudes
      respondidas.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `channel_summary.csv`, con una fila por canal, en orden alfabético:
       `channel`, `requests`, `answered`, `pending`,
       `median_business_days` y `on_time_rate`.

    2. `yearly_summary.csv`, con una fila por año de entrada y canal,
       ordenada por año y luego por canal: `year`, `channel`, `requests`,
       `pending` y `on_time_rate`.

    3. `entry_day_summary.csv`, con una fila por día de entrada, de lunes a
       domingo, con los dos canales juntos: `day_name`, `requests`,
       `median_calendar_days` y `median_business_days`.

    Observe en el tercer archivo cómo cambia la lectura del tiempo de
    respuesta según se cuenten días calendario o días hábiles.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `channel_summary.csv`:

        channel,requests,answered,pending,median_business_days,on_time_rate
        letter,28138,...
        ...
    """

    datos = []

    for canal in ["letter", "web"]:

        ruta = RUTA_ACTIVIDAD / "data" / f"historical_requests_{canal}.csv.gz"

        df = pd.read_csv(ruta, compression="gzip")

        # Eliminar filas duplicadas
        df = df.drop_duplicates()

        df["channel"] = canal

        datos.append(df)

    # Concatenar los DataFrames de ambos canales
    df_total = pd.concat(datos, ignore_index=True)

    # Convertir las columnas de fecha a tipo datetime
    for col in ["in_date", "out_date"]:
        df_total[col] = pd.to_datetime(df_total[col], errors="coerce", format="%Y-%m-%d")

    # Año de entrada
    df_total["year"] = df_total["in_date"].dt.year

    # Solicitudes respondidas
    df_total["answered"] = df_total["out_date"].notna()
    # Solicitudes pendientes
    df_total["pending"] = ~df_total["answered"]

    contestadas = df_total["answered"]

    # Calcular días calendario
    df_total["calendar_days"] = (df_total["out_date"] - df_total["in_date"]).dt.days

    # Días hábiles
    un_dia = np.timedelta64(1, "D")

    inicio = df_total.loc[contestadas, "in_date"].to_numpy(dtype="datetime64[D]")
    fin = df_total.loc[contestadas, "out_date"].to_numpy(dtype="datetime64[D]")

    df_total.loc[contestadas, "business_days"] = (
        np.busday_count(inicio + un_dia, fin + un_dia)
    )

    # Cumple el plazo
    df_total["on_time"] = contestadas & (df_total["business_days"] <= 15)

    # Resumen por canal
    channel_summary = (
        df_total.groupby("channel", as_index=False)
        .agg(
            requests=("channel", "size"),
            answered=("answered", "sum"),
            pending=("pending", "sum"),
            median_business_days=("business_days", "median"),
            on_time_rate=("on_time", "mean"),
        )
        .reset_index(drop=True)
        .sort_values("channel")
    )

    # Resumen por año y canal
    yearly_summary = (
        df_total.groupby(["year", "channel"], as_index=False)
        .agg(
            requests=("channel", "size"),
            pending=("pending", "sum"),
            on_time_rate=("on_time", "mean"),
        )
        .reset_index(drop=True)
        .sort_values(["year", "channel"])
    )

    # Resumen por día de entrada
    dias_semana = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
    ]

    entry_day_summary = (
        df_total.groupby("day_name")
        .agg(
            requests=("channel", "size"),
            median_calendar_days=("calendar_days", "median"),
            median_business_days=("business_days", "median"),
        )
        .reindex(dias_semana)
        .rename_axis("day_name")
        .reset_index()
    )

    entry_day_summary["requests"] = entry_day_summary["requests"].fillna(0).astype(int)

    # Guardar los archivos CSV
    ruta_submission = RUTA_ACTIVIDAD / "submission"

    channel_summary.to_csv(ruta_submission / "channel_summary.csv", index=False)
    yearly_summary.to_csv(ruta_submission / "yearly_summary.csv", index=False)
    entry_day_summary.to_csv(ruta_submission / "entry_day_summary.csv", index=False)

    return channel_summary, yearly_summary, entry_day_summary

if __name__ == "__main__":
    pregunta_01()