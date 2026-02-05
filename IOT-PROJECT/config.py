# ============================================================================
# config.py - Configuration file for Intrusion Detection System
# Raspberry Pi 4 GPIO pins and thresholds
# ============================================================================

# ============================================================================
# GPIO PIN DEFINITIONS (BCM numbering)
# ============================================================================

# PIR Motion Sensor
PIR_PIN = 17

# Ultrasonic Sensor (HC-SR04)
ULTRASONIC_TRIG = 27  # Trigger pin
ULTRASONIC_ECHO = 22  # Echo pin

# DHT Temperature & Humidity Sensor
DHT_PIN = 21           # GPIO pin for DHT11/DHT22 (working on GPIO 21)
DHT_TYPE = 11         # 11 for DHT11, 22 for DHT22

# Analog Sound Sensor (via MCP3008 ADC)
SOUND_SENSOR_CHANNEL = 0  # MCP3008 channel (0-7)
MCP3008_CLK = 18      # SPI Clock
MCP3008_MISO = 23     # SPI MISO
MCP3008_MOSI = 24     # SPI MOSI
MCP3008_CS = 25       # SPI Chip Select

# LED Pins
RED_LED_PIN = 5      # Red LED for intrusion alert
GREEN_LED_PIN = 6    # Green LED for normal/safe status

# ============================================================================
# SYSTEM PARAMETERS
# ============================================================================

# Distance threshold for intrusion detection (in centimeters)
# If object detected within this range, trigger alert
DISTANCE_THRESHOLD = 50  # cm

# PIR sensor debounce delay (seconds)
# Allows PIR to settle and avoid false readings
PIR_DEBOUNCE_DELAY = 2.0

# Ultrasonic sensor measurement delay (seconds)
# Delay between consecutive distance measurements
ULTRASONIC_MEASUREMENT_DELAY = 0.5

# Main loop refresh rate (seconds)
# Time between each monitoring cycle
MAIN_LOOP_DELAY = 0.5

# ============================================================================
# FLASK WEB SERVER CONFIGURATION
# ============================================================================

# Flask server settings
FLASK_HOST = "0.0.0.0"        # Listen on all interfaces (accessible from network)
FLASK_PORT = 5000              # Web server port
FLASK_DEBUG = False             # Disable debug mode for production
FLASK_THREADED = True           # Enable threaded mode for concurrent requests

# Dashboard auto-refresh interval (seconds) - client-side JavaScript
DASHBOARD_REFRESH_INTERVAL = 5  # 5-10 seconds recommended

# ============================================================================
# SPEED OF SOUND AND DISTANCE CALCULATION
# ============================================================================

# Speed of sound in air at 20°C (cm/microsecond)
# Used in ultrasonic distance calculation: distance = (time * speed) / 2
SPEED_OF_SOUND = 34300  # cm/s (speed of sound)

# Ultrasonic sensor timeout (seconds)
# Maximum time to wait for echo signal
ECHO_TIMEOUT = 1.0

# ============================================================================
# DISPLAY MESSAGES
# ============================================================================

INTRUSION_MESSAGE = "INTRUSION DETECTED!"
SAFE_MESSAGE = "AREA SAFE"
SYSTEM_STARTUP = "SYSTEM INITIALIZED"
SYSTEM_SHUTDOWN = "SYSTEM SHUTDOWN"

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

# Enable/disable logging to file
ENABLE_FILE_LOGGING = True
LOG_FILE = "/home/pi/IOT-PROJECT/logs/system.log"

# Log level: DEBUG, INFO, WARNING, ERROR
LOG_LEVEL = "INFO"

# ============================================================================
# FLASK WEB SERVER CONFIGURATION
# ============================================================================

# Flask server host (0.0.0.0 for all interfaces, localhost for local only)
FLASK_HOST = '0.0.0.0'

# Flask server port
FLASK_PORT = 5000

# Flask debug mode (set to False in production)
FLASK_DEBUG = False

# Flask threaded mode (allows multiple requests)
FLASK_THREADED = True

# Dashboard auto-refresh interval (seconds)
DASHBOARD_REFRESH_INTERVAL = 5
