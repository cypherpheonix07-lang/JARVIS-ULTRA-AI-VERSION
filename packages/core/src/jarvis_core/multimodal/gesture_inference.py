"""
gesture_inference.py
Hand gesture recognition using MediaPipe (wrapper).
"""

import cv2
import time
import numpy as np
from typing import Optional, Callable, Dict

try:
    import mediapipe as mp
except ImportError:
    mp = None

class GestureSystem:
    def __init__(self, on_gesture_cb: Optional[Callable[[Dict], None]] = None):
        self.on_gesture_cb = on_gesture_cb
        self.running = False
        self.mp_hands = None
        self.hands = None

        if mp:
            self.mp_hands = mp.solutions.hands
            self.hands = self.mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=1,
                min_detection_confidence=0.7,
                min_tracking_confidence=0.5
            )

    def start(self):
        if not mp:
            print("MediaPipe not installed. Gesture recognition disabled.")
            return

        self.running = True
        cap = cv2.VideoCapture(0)
        
        while self.running and cap.isOpened():
            success, image = cap.read()
            if not success:
                continue

            # Flip the image horizontally for a later selfie-view display
            # and convert the BGR image to RGB.
            image = cv2.cvtColor(cv2.flip(image, 1), cv2.COLOR_BGR2RGB)
            image.flags.writeable = False
            results = self.hands.process(image)

            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # Simple gesture logic based on fingers up
                    gesture = self._classify_gesture(hand_landmarks)
                    if gesture and self.on_gesture_cb:
                        self.on_gesture_cb({"type": "gesture", "name": gesture, "timestamp": time.time()})

            if cv2.waitKey(5) & 0xFF == 27:
                break
        
        cap.release()

    def stop(self):
        self.running = False

    def _classify_gesture(self, landmarks) -> Optional[str]:
        """Classify gesture based on hand landmarks."""
        # Landmarks: [0] Wrist, [4] Thumb Tip, [8] Index Tip, [12] Middle Tip, [16] Ring Tip, [20] Pinky Tip
        # Knoll/MCPs: [2], [5], [9], [13], [17]
        
        l = landmarks.landmark
        
        # Helper: is finger extended? (Tip y < MCP y)
        index_up = l[8].y < l[6].y
        middle_up = l[12].y < l[10].y
        ring_up = l[16].y < l[14].y
        pinky_up = l[20].y < l[18].y
        # Thumb is tricky (horizontal movement)
        thumb_up = l[4].y < l[3].y and l[4].y < l[2].y
        
        # Victory: Index and Middle up, others down
        if index_up and middle_up and not ring_up and not pinky_up:
            return "victory"
        
        # Thumb Up: Only thumb up
        if thumb_up and not index_up and not middle_up and not ring_up and not pinky_up:
            return "thumb_up"
        
        # Palm: All fingers up
        if index_up and middle_up and ring_up and pinky_up:
            return "palm"
        
        # Point: Only index up
        if index_up and not middle_up and not ring_up and not pinky_up:
            return "point"
            
        return None

if __name__ == "__main__":
    def print_gesture(g): print("GESTURE:", g)
    gs = GestureSystem(on_gesture_cb=print_gesture)
    try:
        gs.start()
    except KeyboardInterrupt:
        gs.stop()
