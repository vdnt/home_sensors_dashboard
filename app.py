import os
from flask import Flask, jsonify, send_from_directory
import requests
from datetime import datetime, timedelta

app = Flask(__name__, static_folder='.', template_folder='.')

# Configuration from environment
# For HA add-ons, use supervisor API with auto-provided token
HA_URL = os.getenv('HA_URL', 'http://supervisor/core')
# SUPERVISOR_TOKEN is automatically provided by Home Assistant to add-ons
HA_TOKEN = os.getenv('SUPERVISOR_TOKEN') or os.getenv('HA_TOKEN')

# Entity IDs from environment
ENTITY_TEMPERATURE_INSIDE = os.getenv('ENTITY_TEMPERATURE_INSIDE', 'sensor.temperature_inside')
ENTITY_HUMIDITY_INSIDE = os.getenv('ENTITY_HUMIDITY_INSIDE', 'sensor.humidity_inside')
ENTITY_TEMPERATURE_OUTSIDE = os.getenv('ENTITY_TEMPERATURE_OUTSIDE', 'sensor.temperature_outside')
ENTITY_HUMIDITY_OUTSIDE = os.getenv('ENTITY_HUMIDITY_OUTSIDE', 'sensor.humidity_outside')
ENTITY_SOLAR = os.getenv('ENTITY_SOLAR', 'sensor.solar_power')
ENTITY_ELECTRICITY = os.getenv('ENTITY_ELECTRICITY', 'sensor.electricity_consumption')
ENTITY_AIR_QUALITY = os.getenv('ENTITY_AIR_QUALITY', 'sensor.air_quality_co2')


def get_ha_headers():
    return {
        'Authorization': f'Bearer {HA_TOKEN}',
        'Content-Type': 'application/json'
    }


def fetch_entity_state(entity_id):
    try:
        url = f'{HA_URL}/api/states/{entity_id}'
        app.logger.info(f'Fetching: {url}')
        response = requests.get(
            url,
            headers=get_ha_headers(),
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        app.logger.error(f'Error fetching {entity_id}: {e}')
        return None


def parse_sensor_data(state_data, default_unit=''):
    if not state_data:
        return {'value': '--', 'unit': default_unit, 'available': False}

    state = state_data.get('state', 'unknown')
    attributes = state_data.get('attributes', {})
    unit = attributes.get('unit_of_measurement', default_unit)
    friendly_name = attributes.get('friendly_name', '')

    if state in ('unavailable', 'unknown', None):
        return {'value': '--', 'unit': unit, 'available': False}

    try:
        value = float(state)
        if value >= 100:
            value = round(value, 0)
        elif value >= 10:
            value = round(value, 1)
        else:
            value = round(value, 2)
    except (ValueError, TypeError):
        value = state

    return {
        'value': value,
        'unit': unit,
        'available': True,
        'friendly_name': friendly_name,
        'last_updated': state_data.get('last_updated', '')
    }


@app.route('/')
def dashboard():
    return send_from_directory('.', 'index.html')


@app.route('/api/sensors')
def get_sensors():
    sensors = {
        'temperature_inside': parse_sensor_data(
            fetch_entity_state(ENTITY_TEMPERATURE_INSIDE), '°C'
        ),
        'humidity_inside': parse_sensor_data(
            fetch_entity_state(ENTITY_HUMIDITY_INSIDE), '%'
        ),
        'temperature_outside': parse_sensor_data(
            fetch_entity_state(ENTITY_TEMPERATURE_OUTSIDE), '°C'
        ),
        'humidity_outside': parse_sensor_data(
            fetch_entity_state(ENTITY_HUMIDITY_OUTSIDE), '%'
        ),
        'solar': parse_sensor_data(
            fetch_entity_state(ENTITY_SOLAR), 'kWh'
        ),
        'electricity': parse_sensor_data(
            fetch_entity_state(ENTITY_ELECTRICITY), 'kWh'
        ),
        'air_quality': parse_sensor_data(
            fetch_entity_state(ENTITY_AIR_QUALITY), 'ppm'
        )
    }

    return jsonify({
        'sensors': sensors,
        'timestamp': datetime.utcnow().isoformat(),
        'status': 'ok' if all(s['available'] for s in sensors.values()) else 'partial'
    })


@app.route('/api/health')
def health_check():
    try:
        response = requests.get(
            f'{HA_URL}/api/',
            headers=get_ha_headers(),
            timeout=5
        )
        ha_status = response.status_code == 200
    except requests.exceptions.RequestException:
        ha_status = False

    return jsonify({
        'status': 'healthy' if ha_status else 'degraded',
        'home_assistant': 'connected' if ha_status else 'disconnected',
        'timestamp': datetime.utcnow().isoformat()
    })


@app.route('/history')
def history_page():
    return send_from_directory('.', 'history.html')


@app.route('/info')
def info_page():
    return send_from_directory('.', 'info.html')


@app.route('/api/history')
def get_history():
    entity_map = {
        'temperature_inside': ENTITY_TEMPERATURE_INSIDE,
        'humidity_inside': ENTITY_HUMIDITY_INSIDE,
        'temperature_outside': ENTITY_TEMPERATURE_OUTSIDE,
        'humidity_outside': ENTITY_HUMIDITY_OUTSIDE,
        'solar': ENTITY_SOLAR,
        'electricity': ENTITY_ELECTRICITY,
        'air_quality': ENTITY_AIR_QUALITY
    }

    # Today from midnight
    end_time = datetime.utcnow()
    start_time = end_time.replace(hour=0, minute=0, second=0, microsecond=0)

    history_data = {}

    for sensor_type, entity_id in entity_map.items():
        try:
            response = requests.get(
                f'{HA_URL}/api/history/period/{start_time.isoformat()}Z',
                headers=get_ha_headers(),
                params={
                    'filter_entity_id': entity_id,
                    'end_time': f'{end_time.isoformat()}Z',
                    'minimal_response': 'true',
                    'significant_changes_only': 'true'
                },
                timeout=30
            )
            response.raise_for_status()
            data = response.json()

            if data and len(data) > 0:
                points = []
                for entry in data[0]:
                    state = entry.get('state', 'unknown')
                    last_changed = entry.get('last_changed', '')

                    if state in ('unavailable', 'unknown', None, ''):
                        continue

                    try:
                        value = float(state)
                        points.append({
                            'timestamp': last_changed,
                            'value': value
                        })
                    except (ValueError, TypeError):
                        continue

                history_data[sensor_type] = {
                    'points': points,
                    'available': len(points) > 0
                }
            else:
                history_data[sensor_type] = {'points': [], 'available': False}

        except requests.exceptions.RequestException as e:
            app.logger.error(f'Error fetching history for {entity_id}: {e}')
            history_data[sensor_type] = {'points': [], 'available': False}

    return jsonify({
        'history': history_data,
        'start_time': start_time.isoformat(),
        'end_time': end_time.isoformat(),
        'timestamp': datetime.utcnow().isoformat()
    })


if __name__ == '__main__':
    app.logger.setLevel('DEBUG')
    print(f"HA_URL: {HA_URL}")
    print(f"HA_TOKEN present: {bool(HA_TOKEN)}")
    print(f"HA_TOKEN (first 10 chars): {HA_TOKEN[:10] if HA_TOKEN else 'None'}...")
    app.run(host='0.0.0.0', port=8000)
