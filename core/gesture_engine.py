import time

class GestureEngine:
    """
    State machine for tracking eye gestures over time.
    Handles continuous gaze holds, blinks, and cooldowns.
    """
    def __init__(self, config):
        self.config = config
        
        # State variables
        self.blink_timestamps = []
        self.is_blinking = False
        
        # Gaze tracking timestamps
        self.gaze_left_start = 0
        self.gaze_right_start = 0
        self.gaze_upleft_start = 0
        
        # Cooldown dictionary (Gesture Name -> Cooldown Expiration Time)
        self.cooldowns = {
            "TRIPLE_BLINK": 0,
            "LOOK_LEFT": 0,
            "LOOK_RIGHT": 0,
            "PANIC": 0
        }
        
    def _is_on_cooldown(self, gesture_name, current_time):
        return current_time < self.cooldowns.get(gesture_name, 0)
        
    def _set_cooldown(self, gesture_name, current_time, duration):
        self.cooldowns[gesture_name] = current_time + duration

    def process(self, ear, norm_x, norm_y):
        """
        Process the current frame's metrics and return the triggered gesture if any.
        Returns:
            String name of the triggered gesture, or None
        """
        current_time = time.time()
        triggered_gesture = None
        
        # 1. Blink Detection
        threshold = self.config.get("blink_threshold", 0.21)
        if ear < threshold:
            if not self.is_blinking:
                self.is_blinking = True
                self.blink_timestamps.append(current_time)
                
                # Remove blinks older than the time window (1.2 seconds for 3 blinks)
                time_window = self.config.get("triple_blink_window", 1.2)
                self.blink_timestamps = [t for t in self.blink_timestamps if current_time - t <= time_window]
                
                # Check for triple blink
                if len(self.blink_timestamps) >= 3:
                    if not self._is_on_cooldown("TRIPLE_BLINK", current_time):
                        triggered_gesture = "TRIPLE_BLINK"
                        self._set_cooldown("TRIPLE_BLINK", current_time, self.config.get("cooldown_seconds", 2.0))
                        self.blink_timestamps.clear() # Reset after trigger
        else:
            self.is_blinking = False

        if triggered_gesture:
            return triggered_gesture
            
        # 2. Gaze Detection (Panic Mode: Up-Left)
        # Iris X < 0.30 AND Iris Y < 0.30 sustained 1 second
        if norm_x < 0.30 and norm_y < 0.30:
            if self.gaze_upleft_start == 0:
                self.gaze_upleft_start = current_time
            elif current_time - self.gaze_upleft_start >= 1.0: # 1 second hold
                if not self._is_on_cooldown("PANIC", current_time):
                    triggered_gesture = "PANIC"
                    self._set_cooldown("PANIC", current_time, 4.0) # 4s cooldown
                self.gaze_upleft_start = 0 # Reset after trigger
        else:
            self.gaze_upleft_start = 0

        if triggered_gesture:
            return triggered_gesture

        # 3. Gaze Detection (Left / Right)
        gaze_hold_duration = self.config.get("gaze_hold_duration", 1.5)
        
        # Look Left
        if norm_x < self.config.get("gaze_left_threshold", 0.35):
            if self.gaze_left_start == 0:
                self.gaze_left_start = current_time
            elif current_time - self.gaze_left_start >= gaze_hold_duration:
                if not self._is_on_cooldown("LOOK_LEFT", current_time):
                    triggered_gesture = "LOOK_LEFT"
                    self._set_cooldown("LOOK_LEFT", current_time, 3.0) # 3s cooldown
                self.gaze_left_start = 0
        else:
            self.gaze_left_start = 0
            
        if triggered_gesture:
            return triggered_gesture

        # Look Right
        if norm_x > self.config.get("gaze_right_threshold", 0.65):
            if self.gaze_right_start == 0:
                self.gaze_right_start = current_time
            elif current_time - self.gaze_right_start >= gaze_hold_duration:
                if not self._is_on_cooldown("LOOK_RIGHT", current_time):
                    triggered_gesture = "LOOK_RIGHT"
                    self._set_cooldown("LOOK_RIGHT", current_time, 3.0)
                self.gaze_right_start = 0
        else:
            self.gaze_right_start = 0

        return triggered_gesture

if __name__ == "__main__":
    # Test GestureEngine
    mock_config = {
        "blink_threshold": 0.21,
        "triple_blink_window": 1.2,
        "gaze_hold_duration": 1.5,
        "cooldown_seconds": 2.0,
        "gaze_left_threshold": 0.35,
        "gaze_right_threshold": 0.65
    }
    
    engine = GestureEngine(mock_config)
    print("Testing Triple Blink...")
    # First blink
    assert engine.process(0.15, 0.5, 0.5) == None
    # Eye open
    assert engine.process(0.30, 0.5, 0.5) == None
    # Second blink (within 1.2s)
    assert engine.process(0.15, 0.5, 0.5) == None
    # Eye open
    assert engine.process(0.30, 0.5, 0.5) == None
    # Third blink (within 1.2s)
    assert engine.process(0.15, 0.5, 0.5) == "TRIPLE_BLINK"
    print("  Triple Blink OK")
    
    print("Testing Look Left Hold...")
    engine.gaze_left_start = time.time() - 1.6 # Mock holding for 1.6s
    assert engine.process(0.30, 0.20, 0.5) == "LOOK_LEFT"
    print("  Look Left Hold OK")
    
    print("Testing Look Right Hold...")
    engine.gaze_right_start = time.time() - 1.6 # Mock holding for 1.6s
    assert engine.process(0.30, 0.70, 0.5) == "LOOK_RIGHT"
    print("  Look Right Hold OK")
    
    print("Testing Panic Mode (Up-Left)...")
    engine.gaze_upleft_start = time.time() - 1.1 # Mock holding for 1.1s
    assert engine.process(0.30, 0.25, 0.25) == "PANIC"
    print("  Panic Mode OK")
    
    print("\nAll tests passed successfully!")
