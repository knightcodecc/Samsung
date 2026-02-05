# ============================================================================
# flask_app.py - Flask Web Server and Dashboard
# Provides REST API and web dashboard for remote monitoring
# ============================================================================

from flask import Flask, render_template, jsonify
from datetime import datetime
import json
from config import (
    FLASK_HOST, FLASK_PORT, FLASK_DEBUG, FLASK_THREADED,
    DASHBOARD_REFRESH_INTERVAL
)

# ============================================================================
# GLOBAL VARIABLES (Set by main.py)
# ============================================================================

# These will be set by main.py before starting Flask
thingspeak_logger = None
sensor_manager = None
alert_manager = None
display_manager = None

# ============================================================================
# FLASK APPLICATION SETUP
# ============================================================================

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# ============================================================================
# FLASK ROUTES
# ============================================================================

@app.route('/')
def dashboard():
    """
    Dashboard home page
    Renders HTML template with embedded auto-refresh JavaScript
    """
    return render_template('index.html', refresh_interval=DASHBOARD_REFRESH_INTERVAL)


@app.route('/api/data')
def get_data():
    """
    REST API endpoint for sensor data
    Returns latest sensor readings in JSON format for PIR, Ultrasonic, and DHT sensors

    Response:
    {
        "timestamp": "2026-01-29T10:15:30",
        "pir_motion": false,          # true = Motion detected, false = No motion
        "distance": 45.67,            # Distance in cm (-1 if invalid)
        "temperature": 25.3,          # Temperature in °C (null if unavailable)
        "humidity": 65.2,             # Humidity in % (null if unavailable)
        "intrusion_detected": false   # true = Intrusion detected, false = Safe
    }
    """
    try:
        if sensor_manager is None:
            return jsonify({
                'error': 'System not initialized',
                'timestamp': datetime.now().isoformat()
            }), 503

        # Read current sensor data (PIR, Ultrasonic, DHT only)
        motion, distance, temperature, humidity = sensor_manager.read_sensors()

        # Check intrusion status (motion detected AND distance below threshold)
        intrusion_detected = False
        if motion and distance >= 0 and distance <= 50:  # 50cm threshold
            intrusion_detected = True

        # Prepare response data
        data = {
            'timestamp': datetime.now().isoformat(),
            'pir_motion': bool(motion),
            'distance': round(distance, 2) if distance >= 0 else -1,
            'temperature': round(temperature, 1) if temperature is not None else None,
            'humidity': round(humidity, 1) if humidity is not None else None,
            'intrusion_detected': intrusion_detected
        }

        return jsonify(data), 200

    except Exception as e:
        print(f"[FLASK] Error in /api/data: {e}")
        return jsonify({
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500


@app.route('/api/status')
def get_status():
    """
    System status endpoint
    Returns overall system health and connectivity
    
    Response:
    {
        "system_running": true,
        "sensors_initialized": true,
        "alerts_initialized": true,
        "display_initialized": true,
        "timestamp": "2026-01-29T10:15:30"
    }
    """
    try:
        status = {
            'system_running': sensor_manager is not None,
            'sensors_initialized': sensor_manager is not None,
            'alerts_initialized': alert_manager is not None,
            'display_initialized': display_manager is not None,
            'timestamp': datetime.now().isoformat()
        }
        return jsonify(status), 200
    
    except Exception as e:
        print(f"[FLASK] Error in /api/status: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/config')
def get_config():
    """
    System configuration endpoint
    Returns relevant config parameters for frontend
    
    Response:
    {
        "distance_threshold": 50,
        "refresh_interval": 5,
        "timestamp": "2026-01-29T10:15:30"
    }
    """
    try:
        config = {
            'distance_threshold': DISTANCE_THRESHOLD,
            'refresh_interval': DASHBOARD_REFRESH_INTERVAL,
            'timestamp': datetime.now().isoformat()
        }
        return jsonify(config), 200
    
    except Exception as e:
        print(f"[FLASK] Error in /api/config: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/history')
def get_history():
    """
    History data endpoint (placeholder for future expansion)
    Currently returns empty, but can be extended to fetch full history from ThingSpeak
    """
    try:
        history = {
            'data': [],
            'message': 'History endpoint - for future expansion to fetch ThingSpeak feed',
            'timestamp': datetime.now().isoformat()
        }
        return jsonify(history), 200
    
    except Exception as e:
        print(f"[FLASK] Error in /api/history: {e}")
        return jsonify({'error': str(e)}), 500


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found', 'status': 404}), 404


@app.errorhandler(500)
def server_error(e):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error', 'status': 500}), 500

# ============================================================================
# INITIALIZATION FUNCTION
# ============================================================================

def initialize_flask_app(sensor_mgr, alert_mgr, display_mgr):
    """
    Initialize Flask app with system components
    Must be called before starting Flask server

    Args:
        sensor_mgr: SensorManager instance
        alert_mgr: AlertManager instance
        display_mgr: DisplayManager instance
    """
    global sensor_manager, alert_manager, display_manager

    sensor_manager = sensor_mgr
    alert_manager = alert_mgr
    display_manager = display_mgr

    print("[FLASK] Application initialized with system components")


def start_flask_server():
    """
    Start Flask web server
    Runs on configured host and port
    
    Flask will be accessible at:
    - Local: http://localhost:5000
    - Network: http://<raspberry-pi-ip>:5000
    """
    print(f"[FLASK] Starting web server on {FLASK_HOST}:{FLASK_PORT}")
    print(f"[FLASK] Dashboard: http://localhost:{FLASK_PORT}")
    print(f"[FLASK] API: http://localhost:{FLASK_PORT}/api/data")
    
    app.run(
        host=FLASK_HOST,
        port=FLASK_PORT,
        debug=FLASK_DEBUG,
        threaded=FLASK_THREADED,
        use_reloader=False  # Disable reloader in production
    )


# ============================================================================
# END OF FLASK MODULE
# ============================================================================

# ============================================================================
# STANDALONE TESTING (for development/debugging)
# ============================================================================

if __name__ == '__main__':
    print("[FLASK] Running in standalone mode for testing")
    print("[WARNING] Sensor data will be simulated - not connected to real sensors")

    # Import required modules for standalone testing
    from sensors import SensorManager
    from alerts import AlertManager
    from display import DisplayManager

    # Initialize mock managers for testing
    try:
        sensor_manager = SensorManager()
        alert_manager = AlertManager()
        display_manager = DisplayManager()
        thingspeak_logger = None  # No ThingSpeak in simplified version

        print("[FLASK] Mock managers initialized for testing")
        start_flask_server()

    except Exception as e:
        print(f"[ERROR] Failed to initialize Flask app: {e}")
        print("[FLASK] Starting with minimal functionality...")

        # Start with None managers (API will return mock data)
        sensor_manager = None
        alert_manager = None
        display_manager = None
        thingspeak_logger = None

        start_flask_server()
