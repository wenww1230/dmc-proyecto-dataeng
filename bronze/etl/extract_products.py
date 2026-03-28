import pandas as pd
from sqlalchemy import create_engine
from decouple import config

SOURCE_FILE = "malla verdadera cortada.csv.xls"
CHUNK_SIZE = 50000

DB_HOST = config("DB_HOST")
DB_PORT = config("DB_PORT", cast=int)
DB_NAME = config("DB_NAME")
DB_USER = config("DB_USER")
DB_PASS = config("DB_PASS")

COLUMNS = [
    "codigo_producto",
    "producto",
    "cod_prod_proveedor",
    "factor_conversion",
    "codigo_linea_negocio",
    "linea_negocio",
]

def countFileRows(filePath):
    with open(filePath, "r", encoding="utf-8") as f:
        return sum(1 for _ in f) - 1

def run():
    print("Conectando a la base de datos...")
    try:
        engine = create_engine(
            f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        )
        engine.connect()
        print("Conexión exitosa.\n")
    except Exception as e:
        print(f"[ERROR] No se pudo conectar a la base de datos: {e}")
        return

    print(f"Contando filas en: {SOURCE_FILE}")
    try:
        totalRows = countFileRows(SOURCE_FILE)
        print(f"Total de filas a procesar: {totalRows:,}\n")
    except FileNotFoundError:
        print(f"[ERROR] Archivo no encontrado: {SOURCE_FILE}")
        return

    rowsLoaded = 0

    try:
        chunks = pd.read_csv(SOURCE_FILE, sep="|", dtype=str, chunksize=CHUNK_SIZE, usecols=COLUMNS)
    except ValueError as e:
        print(f"[ERROR] Columna no encontrada en el archivo: {e}")
        return

    print(f"Iniciando carga (chunks de {CHUNK_SIZE:,} filas)...\n")

    for chunkIndex, chunk in enumerate(chunks, start=1):
        try:
            chunk.to_sql("products", con=engine, schema="proyectodmc", if_exists="append", index=False)
            rowsLoaded += len(chunk)
            pct = round((rowsLoaded / totalRows) * 100, 1)
            print(f"  [{pct:5.1f}%] Chunk {chunkIndex} — {rowsLoaded:,} / {totalRows:,} filas cargadas")
        except Exception as e:
            print(f"\n  [ERROR] Chunk {chunkIndex} falló en fila ~{rowsLoaded:,}: {e}")
            raise

    print(f"\n[100%] Carga completada: {rowsLoaded:,} filas insertadas en proyectodmc.products")

run()
