# lightweight MediaPipe-based wave detector (graceful fallback)
import threading
import queue
from pathlib import Path

class GestureListener:
    def __init__(self, out_queue: queue.Queue = None, device_id: int = 0):
        self.out_queue = out_queue
        self.device_id = device_id
        self._running = False
        try:
            import mediapipe as mp
            import cv2
            self.mp = mp
            self.cv2 = cv2
            self.available = True
        except Exception as e:
            print('MediaPipe not available; gesture detection disabled.', e)
            self.available = False

    def start(self):
        if not self.available:
            return
        if self._running:
            return
        self._running = True
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        hands = self.mp.solutions.hands.Hands(min_detection_confidence=0.6, min_tracking_confidence=0.5)
        cap = self.cv2.VideoCapture(self.device_id)
        history = []
        while self._running:
            ok, frame = cap.read()
            if not ok:
                continue
            image = self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2RGB)
            results = hands.process(image)
            if results.multi_hand_landmarks:
                for handLms in results.multi_hand_landmarks:
                    wrist = handLms.landmark[0]
                    x = wrist.x
                    history.append(x)
                    if len(history) > 30:
                        history.pop(0)
                    if len(history) >= 20:
                        diff = max(history) - min(history)
                        if diff > 0.25:
                            evt = {'type': 'wave', 'confidence': float(min(1.0, diff*3))}
                            if self.out_queue:
                                self.out_queue.put(evt)
                            history.clear()
            # small delay
            self.cv2.waitKey(20)
        cap.release()

    def stop(self):
        self._running = False
