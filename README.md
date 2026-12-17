# Tablero del mercado argentino

Página con dólar, riesgo país, caución, bonos en dólares y en pesos, acciones, Wall Street, ETFs y cripto.

- `index.html`: la página. Lee los archivos de `data/`.
- `scripts/actualizar_datos.py`: descarga las cotizaciones y escribe `data/*.json`.
- `.github/workflows/actualizar.yml`: corre el script cada 15 minutos en días hábiles y guarda los datos nuevos.

Fuentes: DolarApi, ArgentinaDatos, Data912, CoinGecko y BYMA Data. Nada de esto es una recomendación de inversión.
