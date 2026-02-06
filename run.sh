#!/bin/sh

# Read config from Home Assistant add-on options.json
CONFIG_PATH=/data/options.json

# SUPERVISOR_TOKEN is automatically set by Home Assistant for add-ons with homeassistant_api: true
export HA_URL="http://supervisor/core"

export ENTITY_TEMPERATURE_INSIDE=$(jq -r '.temperature_inside' $CONFIG_PATH)
export ENTITY_HUMIDITY_INSIDE=$(jq -r '.humidity_inside' $CONFIG_PATH)
export ENTITY_TEMPERATURE_OUTSIDE=$(jq -r '.temperature_outside' $CONFIG_PATH)
export ENTITY_HUMIDITY_OUTSIDE=$(jq -r '.humidity_outside' $CONFIG_PATH)
export ENTITY_SOLAR=$(jq -r '.solar' $CONFIG_PATH)
export ENTITY_ELECTRICITY=$(jq -r '.electricity' $CONFIG_PATH)
export ENTITY_AIR_QUALITY=$(jq -r '.air_quality' $CONFIG_PATH)

echo "Starting Home Sensors Dashboard..."
echo "HA_URL: $HA_URL"
echo "SUPERVISOR_TOKEN present: $([ -n \"$SUPERVISOR_TOKEN\" ] && echo 'yes' || echo 'no')"
echo "Entities configured:"
echo "  - Air Quality: $ENTITY_AIR_QUALITY"
echo "  - Temperature Inside: $ENTITY_TEMPERATURE_INSIDE"
echo "  - Humidity Inside: $ENTITY_HUMIDITY_INSIDE"
echo "  - Temperature Outside: $ENTITY_TEMPERATURE_OUTSIDE"
echo "  - Humidity Outside: $ENTITY_HUMIDITY_OUTSIDE"
echo "  - Solar: $ENTITY_SOLAR"
echo "  - Electricity: $ENTITY_ELECTRICITY"

# Start the Flask app
cd /app
exec /app/venv/bin/python app.py
