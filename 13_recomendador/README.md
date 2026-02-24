# Recomendador (Completo)

Motor de recomendacion por similitud de contenido (`tags`).

## Incluye

- Fuente demo o carga CSV.
- Calculo de similitud por Jaccard entre tags.
- Ranking Top-N con score combinado (similitud + rating).
- Tabla final de recomendaciones.

## CSV esperado

Columnas minimas:

- `titulo`
- `tags`

Opcionales:

- `rating`
- `nivel`

## Ejecutar

```bash
cd 13_recomendador
pip install -r requirements.txt
streamlit run main.py
```
