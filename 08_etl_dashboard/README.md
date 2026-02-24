# ETL + Dashboard (Completo)

App funcional de pipeline ETL con visualizacion de resultados.

## Incluye

- Extract desde datos demo o CSV.
- Transformaciones:
  - normalizacion de columnas,
  - parseo de fechas y numericos,
  - limpieza de nulos,
  - remocion de duplicados,
  - remocion opcional de negativos,
  - columnas derivadas (`mes`, `trimestre`, `ticket_promedio`).
- Load a `cleaned_data.csv` + descarga directa.
- Dashboard con KPIs y graficas (mes, categoria, region, canal).

## Ejecutar

```bash
cd 08_etl_dashboard
pip install -r requirements.txt
streamlit run main.py
```

## CSV esperado

Columnas base esperadas:

- `fecha`
- `canal`
- `region`
- `categoria`
- `monto`
- `unidades`

Tambien se aceptan algunos alias comunes (`date`, `amount`, `quantity`, etc.).
