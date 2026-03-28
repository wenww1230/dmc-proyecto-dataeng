CREATE TABLE IF NOT EXISTS proyectodmc.products (
    id                          SERIAL PRIMARY KEY,
    codigo_producto             VARCHAR,
    producto             VARCHAR,
    cod_prod_proveedor    VARCHAR,
    factor_conversion        VARCHAR,
    codigo_linea_negocio       VARCHAR,
    linea_negocio            VARCHAR
);
