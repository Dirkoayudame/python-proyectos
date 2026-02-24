# Kanban Tipo Trello (Completo)

Tablero funcional en `Streamlit` con persistencia en `SQLite`.

## Incluye

- Columnas `To Do`, `Doing`, `Done`.
- Crear, editar y borrar tarjetas.
- Movimiento rapido entre columnas (`<-` y `->`).
- Filtros por responsable y prioridad.
- PIN admin para tareas de mantenimiento.

## Ejecutar

```bash
cd 06_kanban_trello
pip install -r requirements.txt
streamlit run main.py
```

## Base de datos

Se crea automaticamente `kanban.db` dentro de la carpeta del proyecto.

## Admin

- PIN por defecto: `1234`
- Variable opcional:

```bash
export KANBAN_ADMIN_PIN="tu-pin"
```
