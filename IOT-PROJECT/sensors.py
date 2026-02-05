# ============================================================================
# sensors.py - Sensor interface for PIR, Ultrasonic, and DHT sensors
# Handles motion detection, distance measurement, and environmental sensing
# ============================================================================

import RPi.GPIO as GPIO
import time

# Optional DHT import (may not be available on all systems)
try:
    import board
    import adafruit_dht
    DHT_AVAILABLE = True
except ImportError:
    print("Warning: Adafruit-DHT library not available. DHT sensor will be disabled.")
    DHT_AVAILABLE = False
    adafruit_dht = None
    board = None

# Optional SPI imports for sound sensor (removed in simplified version)
try:
    import spidev
    SPI_AVAILABLE = True
except ImportError:
    SPI_AVAILABLE = False
    spidev = None

from config import (
    PIR_PIN, ULTRASONIC_TRIG, ULTRASONIC_ECHO,
    PIR_DEBOUNCE_DELAY, ULTRASONIC_MEASUREMENT_DELAY,
    SPEED_OF_SOUND, ECHO_TIMEOUT, DHT_PIN, DHT_TYPE
)

# ============================================================================
# PIR SENSOR CLASS
# ============================================================================

class PIRSensor:
    """
    PIR (Passive Infrared) Motion Sensor Interface
    Detects human presence in the restricted area
    """
    
    def __init__(self):
        """Initialize PIR sensor on configured GPIO pin"""
        self.pin = PIR_PIN
        self.motion_detected = False
        self.last_detection_time = 0
        
        # Configure GPIO pin for input
        GPIO.setup(self.pin, GPIO.IN)
        print(f"[SENSOR] PIR sensor initialized on GPIO {self.pin}")
    
    def read(self):
        """
        Read PIR sensor status
        Returns True if motion detected, False otherwise
        """
        try:
            # Read GPIO pin state (HIGH = motion detected, LOW = no motion)
            state = GPIO.input(self.pin)
            
            # Debounce: avoid false positives from noise
            if state and (time.time() - self.last_detection_time) > PIR_DEBOUNCE_DELAY:
                self.motion_detected = True
                self.last_detection_time = time.time()
            elif not state:
                self.motion_detected = False
            
            return self.motion_detected
        
        except Exception as e:
            print(f"[ERROR] PIR sensor read failed: {e}")
            return False
    
    def cleanup(self):
        """Clean up PIR sensor resources"""
        print("[SENSOR] PIR sensor cleaned up")


# ============================================================================
# ULTRASONIC SENSOR CLASS
# ============================================================================

class UltrasonicSensor:
    """
    Ultrasonic Distance Sensor (HC-SR04) Interface
    Measures distance to objects in the restricted area
    Calculation: Distance = (time * speed_of_sound) / 2
    """
    
    def __init__(self):
        """Initialize ultrasonic sensor on configured GPIO pins"""
        self.trig_pin = ULTRASONIC_TRIG
        self.echo_pin = ULTRASONIC_ECHO
        self.distance = 0.0
        
        # Configure GPIO pins
        GPIO.setup(self.trig_pin, GPIO.OUT)
        GPIO.setup(self.echo_pin, GPIO.IN)
        
        # Initialize trigger pin to LOW
        GPIO.output(self.trig_pin, GPIO.LOW)
        time.sleep(0.1)  # Allow sensor to settle
        
        print(f"[SENSOR] Ultrasonic sensor initialized on TRIG={self.trig_pin}, ECHO={self.echo_pin}")
    
    def read_distance(self):
        """
        Measure distance using ultrasonic sensor
        Returns distance in centimeters
        
        Steps:
        1. Send 10-microsecond pulse on trigger pin
        2. Wait for echo signal on echo pin
        3. Calculate distance from echo pulse duration
        """
        try:
            # Step 1: Send trigger pulse (10 microseconds)
            GPIO.output(self.trig_pin, GPIO.HIGH)
            time.sleep(0.00001)  # 10 microseconds
            GPIO.output(self.trig_pin, GPIO.LOW)
            
            # Step 2: Wait for echo signal to start (rising edge)
            pulse_start_time = time.time()
            while GPIO.input(self.echo_pin) == GPIO.LOW:
                pulse_start_time = time.time()
                # Timeout protection
                if (time.time() - pulse_start_time) > ECHO_TIMEOUT:
                    return -1
            
            # Step 3: Wait for echo signal to end (falling edge)
            pulse_end_time = time.time()
            while GPIO.input(self.echo_pin) == GPIO.HIGH:
                pulse_end_time = time.time()
                # Timeout protection
                if (pulse_end_time - pulse_start_time) > ECHO_TIMEOUT:
                    return -1
            
            # Step 4: Calculate distance
            pulse_duration = pulse_end_time - pulse_start_time
            distance = (pulse_duration * SPEED_OF_SOUND) / 2
            
            self.distance = distance
            return distance
        
        except Exception as e:
            print(f"[ERROR] Ultrasonic sensor read failed: {e}")
            return -1
    
    def get_distance(self):
        """
        Get current distance reading
        Returns distance in centimeters (-1 if error)
        """
        return self.distance
    
    def cleanup(self):
        """Clean up ultrasonic sensor resources"""
        GPIO.output(self.trig_pin, GPIO.LOW)
        print("[SENSOR] Ultrasonic sensor cleaned up")


# ============================================================================
# DHT TEMPERATURE & HUMIDITY SENSOR CLASS
# ============================================================================

class DHTSensor:
    """
    DHT Temperature & Humidity Sensor Interface
    Measures ambient temperature and humidity
    """

    def __init__(self):
        """Initialize DHT sensor"""
        self.pin = DHT_PIN
        self.dht = None
        self.temperature = 0.0
        self.humidity = 0.0

        if not DHT_AVAILABLE:
            print("[WARNING] DHT sensor disabled - Adafruit-DHT library not available")
            return

        try:
            # Map GPIO pin to board pin
            pin_map = {
                4: board.D4,
                5: board.D5,
                6: board.D6,
                12: board.D12,
                13: board.D13,
                16: board.D16,
                17: board.D17,
                18: board.D18,
                19: board.D19,
                20: board.D20,
                21: board.D21,
                22: board.D22,
                23: board.D23,
                24: board.D24,
                25: board.D25,
                26: board.D26,
                27: board.D27
            }

            board_pin = pin_map.get(self.pin)
            if board_pin is None:
                raise ValueError(f"Unsupported GPIO pin {self.pin} for DHT sensor")

            # Initialize DHT sensor (DHT11 or DHT22)
            if DHT_TYPE == 11:
                self.dht = adafruit_dht.DHT11(board_pin, use_pulseio=False)
            elif DHT_TYPE == 22:
                self.dht = adafruit_dht.DHT22(board_pin, use_pulseio=False)
            else:
                raise ValueError(f"Unsupported DHT type {DHT_TYPE}")

            print(f"[SENSOR] DHT{DHT_TYPE} sensor initialized on GPIO {self.pin}")

        except Exception as e:
            print(f"[ERROR] Failed to initialize DHT sensor: {e}")
            self.dht = None
    
    def read(self):
        """
        Read temperature and humidity from DHT sensor
        Returns: (temperature_celsius, humidity_percent)
        """
        if not DHT_AVAILABLE:
            return None, None

        if self.dht is None:
            print("[WARNING] DHT sensor not initialized")
            return None, None

        try:
            # Read sensor data
            temperature = self.dht.temperature
            humidity = self.dht.humidity

            if temperature is not None and humidity is not None:
                self.temperature = temperature
                self.humidity = humidity
                return temperature, humidity
            else:
                print("[WARNING] DHT sensor read returned None values")
                return None, None

        except RuntimeError as e:
            # DHT sensors can be finicky, this is normal
            print(f"[WARNING] DHT sensor read error (will retry): {e}")
            return None, None
        except Exception as e:
            print(f"[ERROR] DHT sensor read failed: {e}")
            return None, None
    
    def get_temperature(self):
        """Get current temperature reading in Celsius"""
        return self.temperature
    
    def get_humidity(self):
        """Get current humidity reading in percentage"""
        return self.humidity
    
    def cleanup(self):
        """Clean up DHT sensor resources"""
        if self.dht:
            try:
                self.dht.exit()
            except:
                pass  # Ignore cleanup errors
        print("[SENSOR] DHT sensor cleaned up")


# ============================================================================
# ANALOG SOUND SENSOR CLASS
# ============================================================================

class SoundSensor:
    """
    Analog Sound Sensor Interface using MCP3008 ADC
    Measures sound level from analog microphone
    """
    
    def __init__(self):
        """Initialize sound sensor with MCP3008 ADC"""
        self.channel = SOUND_SENSOR_CHANNEL
        self.sound_level = 0
        
        # Initialize SPI
        self.spi = spidev.SpiDev()
        self.spi.open(0, 0)  # Bus 0, Device 0
        self.spi.max_speed_hz = 1350000  # 1.35 MHz
        
        print(f"[SENSOR] Sound sensor initialized on MCP3008 channel {self.channel}")
    
    def read_adc(self, channel):
        """
        Read analog value from MCP3008 ADC channel
        Returns: 10-bit ADC value (0-1023)
        """
        try:
            # MCP3008 protocol: start bit, single-ended, channel
            adc = self.spi.xfer2([1, (8 + channel) << 4, 0])
            data = ((adc[1] & 3) << 8) + adc[2]
            return data
        except Exception as e:
            print(f"[ERROR] ADC read failed: {e}")
            return 0
    
    def read(self):
        """
        Read sound level from analog sensor
        Returns: sound level (0-1023)
        """
        try:
            # Read ADC value
            adc_value = self.read_adc(self.channel)
            self.sound_level = adc_value
            return adc_value
            
        except Exception as e:
            print(f"[ERROR] Sound sensor read failed: {e}")
            return 0
    
    def get_sound_level(self):
        """Get current sound level reading"""
        return self.sound_level
    
    def cleanup(self):
        """Clean up sound sensor resources"""
        self.spi.close()
        print("[SENSOR] Sound sensor cleaned up")


# ============================================================================
# SENSOR MANAGER CLASS
# ============================================================================

class SensorManager:
    """
    Manages all sensors (PIR, Ultrasonic, DHT, Sound)
    Provides unified interface for sensor reading and cleanup
    """
    
    def __init__(self):
        """Initialize all sensors"""
        self.pir_sensor = PIRSensor()
        self.ultrasonic_sensor = UltrasonicSensor()
        self.dht_sensor = DHTSensor()
        # Removed sound sensor as requested
        print("[SENSOR] Sensor manager initialized (PIR, Ultrasonic, DHT only)")
    
    def read_sensors(self):
        """
        Read all sensors and return current status
        Returns: (motion_detected, distance_in_cm, temperature, humidity)
        """
        motion = self.pir_sensor.read()
        distance = self.ultrasonic_sensor.read_distance()
        temperature, humidity = self.dht_sensor.read()
        time.sleep(ULTRASONIC_MEASUREMENT_DELAY)
        return motion, distance, temperature, humidity
    
    def cleanup(self):
        """Clean up all sensor resources"""
        self.pir_sensor.cleanup()
        self.ultrasonic_sensor.cleanup()
        self.dht_sensor.cleanup()
        # Removed sound sensor cleanup
        print("[SENSOR] All sensors cleaned up (PIR, Ultrasonic, DHT only)")

# ============================================================================
# END OF SENSORS MODULE
# ============================================================================
