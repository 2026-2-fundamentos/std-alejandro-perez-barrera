import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns

RUTA_ACTIVIDAD = Path(__file__).resolve().parents[1]

def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

    - `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
    - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
    - `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
    - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
    - `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

    1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

    2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """

    datos = pd.read_csv(RUTA_ACTIVIDAD / "data" / "sales.csv.gz", compression="gzip")[["CustomerID", "OrderDate"]]

    datos["OrderDate"] = pd.to_datetime(datos["OrderDate"])
    datos["order_month"] = datos["OrderDate"].dt.to_period("M")

    datos["cohort_month"] = datos.groupby("CustomerID")["order_month"].transform("min")

    datos["period_index"] = (datos["order_month"].dt.year - datos["cohort_month"].dt.year) * 12 + (datos["order_month"].dt.month - datos["cohort_month"].dt.month)

    retention = datos.groupby(["cohort_month", "period_index"])["CustomerID"].nunique().reset_index(name="active_customers")

    cohort_sizes = retention.loc[retention["period_index"] == 0].set_index("cohort_month")["active_customers"]

    retention["cohort_size"] = retention["cohort_month"].map(cohort_sizes)

    retention["retention_rate"] = retention["active_customers"] / retention["cohort_size"]

    retention["cohort_month"] = retention["cohort_month"].astype(str)

    retention =  retention.sort_values(by=["cohort_month", "period_index"]).reset_index(drop=True)

    retention.to_csv(RUTA_ACTIVIDAD / "submission" / "cohort_retention.csv", index=False)


    matriz_retention = retention.pivot(index="cohort_month", columns="period_index", values="retention_rate")

    ult_mes = datos["order_month"].max()
    primer_mes = datos["cohort_month"].min()

    matriz_retention = matriz_retention.reindex(columns= range((ult_mes - primer_mes).n + 1))

    for cohorte in matriz_retention.index:
        max_periodo = (ult_mes - pd.Period(cohorte, freq="M")).n

        matriz_retention.loc[cohorte, :max_periodo] = (matriz_retention.loc[cohorte, :max_periodo].fillna(0))

    fig, ax = plt.subplots(figsize=(12, 8))
    sns.heatmap(
        matriz_retention,
        mask=matriz_retention.isna(),
        annot=True,
        fmt=".0%",
        cmap="YlGnBu",
        vmin=0,
        vmax=1,
        cbar_kws={"label": "Tasa de retención"},
        ax=ax
    )

    ax.set_title("Retención de clientes por cohorte y período")
    ax.set_xlabel("Meses desde la primera compra")
    ax.set_ylabel("Cohorte (mes de la primera compra)")

    fig.tight_layout()
    
    fig.savefig(str(RUTA_ACTIVIDAD / "submission" / "cohort_retention_heatmap.png"))

    return retention

if __name__ == "__main__":
    build_cohort_analysis()