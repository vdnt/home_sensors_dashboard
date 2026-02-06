# Home Sensors Dashboard

Minimal Home Assistant add-on that serves a web dashboard for live and same-day historical home sensor data.

<img width="1470" height="919" alt="Screenshot 2026-02-06 at 14 49 47" src="https://github.com/user-attachments/assets/ecd742e0-d2a9-4784-8561-1d8295f05e09" /><img width="1470" height="919" alt="Screenshot 2026-02-06 at 14 50 04" src="https://github.com/user-attachments/assets/08dd5772-6a67-4df2-85de-f10849126cd4" />



## What this project does

This service runs a Flask app on port `8000` and reads sensor states from the Home Assistant API.

- Live dashboard (`/`): shows current values for:
  - indoor temperature and humidity
  - outdoor temperature and humidity
  - solar energy
  - electricity consumption
  - air quality (CO2) with Good/Warning/Critical status
- History page (`/history`): renders same-day charts using Home Assistant history data from midnight UTC until now
- Info page (`/info`): static page describing hardware/data sources
- Health endpoint (`/api/health`): reports Home Assistant connectivity status

Frontend pages poll backend APIs:

- `/api/sensors` for current values (every 30 seconds)
- `/api/history` for today history series

## Tech stack

- Backend: Python + Flask + Requests
- Frontend: static HTML/CSS/vanilla JS
- Packaging: Home Assistant add-on style (`config.yaml`, `run.sh`, `Dockerfile`)

## Configuration

The app uses these environment variables:

- `HA_URL` (default: `http://supervisor/core`)
- `SUPERVISOR_TOKEN` (preferred in Home Assistant add-on) or `HA_TOKEN`
- `ENTITY_TEMPERATURE_INSIDE`
- `ENTITY_HUMIDITY_INSIDE`
- `ENTITY_TEMPERATURE_OUTSIDE`
- `ENTITY_HUMIDITY_OUTSIDE`
- `ENTITY_SOLAR`
- `ENTITY_ELECTRICITY`
- `ENTITY_AIR_QUALITY`

In Home Assistant add-on mode, `run.sh` reads sensor entity IDs from `/data/options.json` (configured through add-on options).

## Deploy

### Option 1: Home Assistant add-on (recommended)

1. Copy this project folder into your Home Assistant add-ons directory (for example under `addons/home_sensors_dashboard`).
2. In Home Assistant, open **Settings -> Add-ons -> Add-on Store**.
3. Reload local add-ons, then open **Home Sensors Dashboard**.
4. Configure add-on options (entity IDs) to match your system.
5. Start the add-on.
6. Open it through Ingress (enabled in `config.yaml`) or directly on port `8000`.

Default add-on options (from `config.yaml`):

```yaml
temperature_inside: "sensor.temperature_inside"
humidity_inside: "sensor.humidity_inside"
temperature_outside: "sensor.temperature_outside"
humidity_outside: "sensor.humidity_outside"
solar: "sensor.solar_power"
electricity: "sensor.electricity_consumption"
air_quality: "sensor.air_quality_co2"
```

### Option 2: Run directly (without add-on)

1. Install Python 3.
2. Create a virtual environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Export connection settings:

```bash
export HA_URL="http://homeassistant.local:8123"
export HA_TOKEN="<long-lived-access-token>"
export ENTITY_TEMPERATURE_INSIDE="sensor.temperature_inside"
export ENTITY_HUMIDITY_INSIDE="sensor.humidity_inside"
export ENTITY_TEMPERATURE_OUTSIDE="sensor.temperature_outside"
export ENTITY_HUMIDITY_OUTSIDE="sensor.humidity_outside"
export ENTITY_SOLAR="sensor.solar_power"
export ENTITY_ELECTRICITY="sensor.electricity_consumption"
export ENTITY_AIR_QUALITY="sensor.air_quality_co2"
```

4. Start:

```bash
python app.py
```

5. Open `http://localhost:8000`.

## API summary

- `GET /api/sensors`: current values + availability + app status
- `GET /api/history`: today history points for each configured entity
- `GET /api/health`: Home Assistant connectivity check

## Notes

- The Docker setup is oriented to Home Assistant add-on execution.
- The app expects a valid Home Assistant token; otherwise API calls will fail and UI shows unavailable/disconnected states.

## License

This project is licensed under the GNU General Public License v3.0 (`GPL-3.0`).
See `/Users/vaidotas/Development/home_sensors_dashboard/LICENSE`.
