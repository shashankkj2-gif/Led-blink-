from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from datetime import datetime, timedelta
import json
import os
from threading import Thread
import time

app = Flask(__name__)
CORS(app)

# In-memory storage for device data
device_data = {
    'temperature': 0,
    'humidity': 0,
    'led_status': False,
    'buzzer_status': False,
    'device_connected': False,
    'last_update': datetime.now().isoformat(),
    'temperature_history': [],
    'alert_threshold_min': 15,
    'alert_threshold_max': 35
}

@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/api/device-status', methods=['GET'])
def get_device_status():
    return jsonify(device_data)

@app.route('/api/temperature', methods=['POST'])
def update_temperature():
    data = request.json
    device_data['temperature'] = data.get('temperature', 0)
    device_data['humidity'] = data.get('humidity', 0)
    device_data['device_connected'] = True
    device_data['last_update'] = datetime.now().isoformat()
    
    # Add to history
    device_data['temperature_history'].append({
        'timestamp': datetime.now().isoformat(),
        'temperature': device_data['temperature']
    })
    
    # Keep only last 24 hours of data
    if len(device_data['temperature_history']) > 1440:
        device_data['temperature_history'] = device_data['temperature_history'][-1440:]
    
    return jsonify({'status': 'success'})

@app.route('/api/led-control', methods=['POST'])
def control_led():
    data = request.json
    device_data['led_status'] = data.get('status', False)
    return jsonify({'status': 'success', 'led': device_data['led_status']})

@app.route('/api/buzzer-control', methods=['POST'])
def control_buzzer():
    data = request.json
    device_data['buzzer_status'] = data.get('status', False)
    return jsonify({'status': 'success', 'buzzer': device_data['buzzer_status']})

@app.route('/api/alert-settings', methods=['POST'])
def update_alert_settings():
    data = request.json
    device_data['alert_threshold_min'] = data.get('min_temp', 15)
    device_data['alert_threshold_max'] = data.get('max_temp', 35)
    return jsonify({'status': 'success'})

@app.route('/api/temperature-history', methods=['GET'])
def get_temperature_history():
    return jsonify(device_data['temperature_history'][-288:])  # Last 24 hours (5-min intervals)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)