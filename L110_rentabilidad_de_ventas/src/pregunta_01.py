import pandas as pd
import numpy as np
from pathlib import Path

RUTA_ACTIVIDAD = Path(__file__).resolve().parents[1]

def leer_gz_csv(ruta: Path) -> pd.DataFrame:
    """
    Lee un archivo CSV comprimido en GZIP y lo devuelve como un DataFrame de pandas.
    """
    return pd.read_csv(ruta, compression="gzip", sep=";", decimal=",", encoding="utf-8-sig")


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.
 
    Use estas definiciones:
 
    - Margen (`profit_margin`): utilidad sobre ventas.
    - Línea con pérdida: una línea cuya utilidad es negativa.
    - `loss_line_rate`: la proporción de líneas con pérdida.
    - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
    - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.
 
    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:
 
    1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.
 
    2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.
 
    3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.
 
    La función también debe retornar las tres tablas, en el mismo orden.
 
    Ejemplo del formato de `discount_summary.csv`:
 
        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """

    datos = leer_gz_csv(RUTA_ACTIVIDAD / "data" / "superstore_orders.csv.gz")
 
    datos["loss_line"] = datos["Profit"] < 0
    datos["lost_profit"] = np.where(datos["Profit"] < 0, -datos["Profit"], 0)
 
    sales = datos["Sales"].sum()
    profit = datos["Profit"].sum()
 
    profitability_summary = pd.DataFrame([{
       "lines": len(datos),
       "orders": datos["Order ID"].nunique(),
       "sales": sales,
       "profit": profit,
       "profit_margin": profit / sales,
       "loss_lines": datos["loss_line"].sum(),
       "loss_line_rate": datos["loss_line"].mean(),
       "lost_profit": datos["lost_profit"].sum()
    }])
 
    # Descuentos
    descuentos = datos["Discount"]
 
    def clasificar_descuento(descuento):
       if descuento == 0:
          return "0%"
       elif 0 < descuento <= 0.05:
          return "1%-5%"
       elif 0.05 < descuento <= 0.10:
          return "6%-10%"
       else:
          return "más de 10%"
 
    datos["discount_band"] = descuentos.apply(clasificar_descuento)
 
    discount_summary = datos.groupby("discount_band", observed=False).agg(
       lines=("Profit", "size"),
       sales=("Sales", "sum"),
       profit=("Profit", "sum"),
       loss_line_rate=("loss_line", "mean"),
       lost_profit=("lost_profit", "sum"),
    ).reset_index()
 
    discount_summary["profit_margin"] = discount_summary["profit"] / discount_summary["sales"]
 
    discount_summary = discount_summary[[
       "discount_band",
       "lines",
       "sales",
       "profit",
       "profit_margin",
       "loss_line_rate",
       "lost_profit",
    ]]
 
    # Segmentos de prioridad
 
    priority_segments = datos.groupby(["Customer Segment", "Product Category"]).agg(
       lines=("Profit", "size"),
       sales=("Sales", "sum"),
       profit=("Profit", "sum"),
       lost_profit=("lost_profit", "sum"),
    ).reset_index()
 
    priority_segments["profit_margin"] = priority_segments["profit"] / priority_segments["sales"]

    priority_segments = priority_segments[priority_segments["lines"] >= 100].sort_values("lost_profit", ascending=False).head(5).reset_index(drop=True)
    # De fallar, borrar desde                                               ^ aquí y descomentar las líneas de abajo.
    #priority_segments = priority_segments.sort_values("lost_profit", ascending=False)
    
    #priority_segments = priority_segments.head(5)

    #priority_segments = priority_segments.reset_index(drop=True)

 
    priority_segments = priority_segments[[
       "Customer Segment",
       "Product Category",
       "lines",
       "sales",
       "profit",
       "profit_margin",
       "lost_profit",
    ]]
 
    profitability_summary.to_csv(
        RUTA_ACTIVIDAD / "submission" / "profitability_summary.csv",
        index=False
    )
 
    discount_summary.to_csv(
        RUTA_ACTIVIDAD / "submission" / "discount_summary.csv",
        index=False
    )
 
    priority_segments.to_csv(
        RUTA_ACTIVIDAD / "submission" / "priority_segments.csv",
        index=False
    )
 
    return profitability_summary, discount_summary, priority_segments

if __name__ == "__main__":
    pregunta_01()