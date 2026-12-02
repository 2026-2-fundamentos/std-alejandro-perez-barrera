import pandas as pd
from pathlib import Path

RUTA_ACTIVIDAD = Path(__file__).resolve().parents[1]/"data"

def raspar_textos(ruta: Path) -> pd.DataFrame:
    """
    Función que recorre los directorios y archivos de texto para crear un
    DataFrame con las frases y sus sentimientos.

    Args:
        ruta (Path): Ruta del directorio que contiene las carpetas de
        sentimientos.

    Returns:
        pd.DataFrame: DataFrame con dos columnas: 'phrase' y 'target'.
    """
    data = []
    # Por cada carpeta de sentimiento (negative, neutral, positive)
    for sentimiento in sorted(ruta.iterdir()):
        # Si es un directorio, recorrer los archivos de texto
        if sentimiento.is_dir():
            # Por cada archivo de texto en la carpeta de sentimiento
            for archivo in sorted(sentimiento.iterdir()):
                # Si el archivo tiene extensión .txt, leer su contenido
                if archivo.suffix == '.txt':
                    with open(archivo, 'r', encoding='utf-8') as f:
                        # Leer la frase y eliminar espacios en blanco al inicio y al final
                        frase = f.read().strip()
                        # Agregar la frase y el sentimiento al DataFrame
                        data.append({'phrase': frase, 'target': sentimiento.name})
    return pd.DataFrame(data)

def pregunta_01():
    """
    Las frases de este laboratorio no están en una tabla, sino en miles de
    archivos de texto organizados en carpetas. Dentro de `data/` hay dos
    carpetas, `train/` y `test/`, y cada una contiene las carpetas
    `negative/`, `neutral/` y `positive/`. Cada archivo `.txt` contiene una
    frase, y la carpeta donde se encuentra indica su sentimiento.

    Su tarea es construir un dataset para cada división y guardarlo en:

    - `submission/train_dataset.csv`
    - `submission/test_dataset.csv`

    Cada archivo debe tener dos columnas: `phrase`, con el texto de la frase,
    y `target`, con el nombre de la carpeta de sentimiento (`negative`,
    `neutral` o `positive`). Recorra las carpetas y los archivos en orden
    alfabético, de modo que el resultado sea siempre el mismo. No guarde el
    índice de Pandas en el CSV.

    Ejemplo del formato de cada archivo:

        phrase,target
        "The real estate company posted a net loss ...",negative
        ...
        "Cardona slowed her vehicle , turned around ...",neutral
        ...
    """

    # Crear el directorio de salida si no existe
    salida = Path(__file__).resolve().parents[1]/"submission"
    salida.mkdir(exist_ok=True)

    # Procesar los conjuntos de datos de train y test
    for division in ['train', 'test']:
        ruta_division = RUTA_ACTIVIDAD / division
        df = raspar_textos(ruta_division)
        df.to_csv(salida / f"{division}_dataset.csv", index=False)

if __name__ == "__main__":
    pregunta_01()