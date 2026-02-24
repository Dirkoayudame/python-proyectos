# Sistema de Reservas (Completo)

Aplicacion funcional de agenda con `Streamlit` + `SQLite`.

## Incluye

- Reserva de citas por fecha y horario.
- Validacion de disponibilidad en tiempo real.
- Cancelacion de reservas.
- Configuracion admin (fin de semana y dias maximos).
- Bloqueo manual de horarios.
- Gestion de estados: `Confirmada`, `Atendida`, `Cancelada`.

## Ejecutar

```bash
cd 07_sistema_reservas
pip install -r requirements.txt
streamlit run main.py
```

## Base de datos

Se crea automaticamente `reservas.db` dentro del proyecto.

## Admin

- PIN por defecto: `1234`
- Variable opcional:

```bash
export RESERVAS_ADMIN_PIN="tu-pin"
```
