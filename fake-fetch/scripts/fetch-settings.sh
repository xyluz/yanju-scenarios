#!/bin/bash
set -e
curl -s "http://config/config.json" > /app/settings.json
