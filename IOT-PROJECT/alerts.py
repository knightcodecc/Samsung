# ============================================================================
# alerts.py - Alert system with LED control
# Manages red and green LEDs for intrusion alerts and status indication
# ============================================================================

import RPi.GPIO as GPIO
import time
from config import RED_LED_PIN, GREEN_LED_PIN

# ============================================================================
# LED ALERT SYSTEM CLASS
# ============================================================================

class LEDAlert:
    """
    LED Alert System
    Provides visual indication of system status:
    - Green LED: Area is safe, no intrusion detected
    - Red LED: Intrusion detected, alert active
    """
    
    def __init__(self):
        """Initialize LED pins as output"""
        self.red_led_pin = RED_LED_PIN
        self.green_led_pin = GREEN_LED_PIN
        
        # Configure GPIO pins as output
        GPIO.setup(self.red_led_pin, GPIO.OUT)
        GPIO.setup(self.green_led_pin, GPIO.OUT)
        
        # Initialize both LEDs as OFF
        GPIO.output(self.red_led_pin, GPIO.LOW)
        GPIO.output(self.green_led_pin, GPIO.LOW)
        
        self.intrusion_active = False
        print(f"[ALERT] LED system initialized - Red LED: GPIO {self.red_led_pin}, Green LED: GPIO {self.green_led_pin}")
    
    def trigger_intrusion_alert(self):
        """
        Trigger intrusion alert
        - Turn ON red LED (HIGH)
        - Turn OFF green LED (LOW)
        """
        try:
            GPIO.output(self.red_led_pin, GPIO.HIGH)
            GPIO.output(self.green_led_pin, GPIO.LOW)
            self.intrusion_active = True
            print("[ALERT] INTRUSION ALERT TRIGGERED - Red LED ON, Green LED OFF")
        except Exception as e:
            print(f"[ERROR] Failed to trigger alert: {e}")
    
    def clear_alert(self):
        """
        Clear intrusion alert and indicate safe area
        - Turn OFF red LED (LOW)
        - Turn ON green LED (HIGH)
        """
        try:
            GPIO.output(self.red_led_pin, GPIO.LOW)
            GPIO.output(self.green_led_pin, GPIO.HIGH)
            self.intrusion_active = False
            print("[ALERT] Alert cleared - Red LED OFF, Green LED ON")
        except Exception as e:
            print(f"[ERROR] Failed to clear alert: {e}")
    
    def is_alert_active(self):
        """
        Get current alert status
        Returns True if intrusion alert is active
        """
        return self.intrusion_active
    
    def all_leds_off(self):
        """
        Turn off all LEDs (emergency shutdown)
        """
        try:
            GPIO.output(self.red_led_pin, GPIO.LOW)
            GPIO.output(self.green_led_pin, GPIO.LOW)
            print("[ALERT] All LEDs turned OFF")
        except Exception as e:
            print(f"[ERROR] Failed to turn off LEDs: {e}")
    
    def test_leds(self):
        """
        Test LED functionality
        Blinks both LEDs to verify they are working
        """
        try:
            print("[ALERT] Testing LEDs...")
            
            # Test red LED
            GPIO.output(self.red_led_pin, GPIO.HIGH)
            time.sleep(0.5)
            GPIO.output(self.red_led_pin, GPIO.LOW)
            time.sleep(0.2)
            
            # Test green LED
            GPIO.output(self.green_led_pin, GPIO.HIGH)
            time.sleep(0.5)
            GPIO.output(self.green_led_pin, GPIO.LOW)
            
            print("[ALERT] LED test completed successfully")
        except Exception as e:
            print(f"[ERROR] LED test failed: {e}")
    
    def cleanup(self):
        """
        Clean up LED resources
        Turn off all LEDs and release GPIO pins
        """
        try:
            self.all_leds_off()
            print("[ALERT] LED alert system cleaned up")
        except Exception as e:
            print(f"[ERROR] LED cleanup failed: {e}")

# ============================================================================
# ALERT MANAGER CLASS
# ============================================================================

class AlertManager:
    """
    Manages all alerts and notifications
    Coordinates LED alerts based on system status
    """
    
    def __init__(self):
        """Initialize alert system"""
        self.led_alert = LEDAlert()
        self.alert_timestamp = None
        print("[ALERT] Alert manager initialized")
    
    def check_intrusion(self, motion_detected, distance, threshold):
        """
        Check if intrusion condition is met
        Intrusion = PIR motion detected AND distance < threshold
        
        Args:
            motion_detected (bool): PIR sensor motion status
            distance (float): Distance measured by ultrasonic sensor (cm)
            threshold (float): Distance threshold for intrusion (cm)
        
        Returns:
            bool: True if intrusion condition met, False otherwise
        """
        # Valid distance reading (positive value)
        if distance > 0:
            is_intrusion = motion_detected and (distance < threshold)
            return is_intrusion
        
        # If invalid distance reading, only check motion
        return motion_detected
    
    def update_status(self, intrusion_detected):
        """
        Update alert system based on intrusion status
        Also logs intrusion event for cloud tracking
        
        Args:
            intrusion_detected (bool): Whether intrusion is currently detected
        """
        if intrusion_detected:
            if not self.led_alert.is_alert_active():
                self.led_alert.trigger_intrusion_alert()
                self.alert_timestamp = time.time()
                print(f"[ALERT] Intrusion event logged at {time.strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            if self.led_alert.is_alert_active():
                self.led_alert.clear_alert()
                if self.alert_timestamp:
                    duration = time.time() - self.alert_timestamp
                    print(f"[ALERT] Intrusion alert cleared after {duration:.1f} seconds")
                self.alert_timestamp = None
    
    def cleanup(self):
        """Clean up alert system resources"""
        self.led_alert.cleanup()
        print("[ALERT] Alert manager cleaned up")

# ============================================================================
# END OF ALERTS MODULE
# ============================================================================
