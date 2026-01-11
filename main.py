import cv2
import mediapipe as mp
import time
import math
import spotify_controller as spotify
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

class HandDetector:
    def __init__(self, model_path='hand_landmarker.task'):
        
        base_options = python.BaseOptions(model_asset_path=model_path)
        
        
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.35
        )
        
        self.detector = vision.HandLandmarker.create_from_options(options)

    def detect(self, frame):
        
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)
        
        
        timestamp_ms = int(time.time() * 1000)
        
        result = self.detector.detect_for_video(mp_image, timestamp_ms)
        return result
    
    def get_distance(self, landmarks, finger_a, finger_b, frame_shape):
        h, w, _ = frame_shape
        x1, y1 = int(landmarks[finger_a].x * w), int(landmarks[finger_a].y * h)
        x2, y2 = int(landmarks[finger_b].x * w), int(landmarks[finger_b].y * h)
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        distance = math.hypot(x2 - x1, y2 - y1)
        return distance, [x1, y1, x2, y2, cx, cy]


if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    my_detector = HandDetector()
    is_pinched_index = False
    is_pinched_middle = False
    pinch_start_x = 0
    pinch_start_y = 0

    while cap.isOpened():
        success, frame = cap.read()
        if not success: break

        frame = cv2.flip(frame, 1)
        
       
        results = my_detector.detect(frame)

       
        if results.hand_landmarks:
            for landmarks in results.hand_landmarks:
                
                for landmark in landmarks:
                    
                    x = int(landmark.x * frame.shape[1])
                    y = int(landmark.y * frame.shape[0])
                    
                    cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)
                    
        if results.hand_landmarks:
            for landmarks in results.hand_landmarks:
               
                dist, info = my_detector.get_distance(landmarks, 4, 8, frame.shape)
                
                
                if dist < 60:
                    if not is_pinched_index:
                       
                        is_pinched_index = True
                        pinch_start_x = info[4] 
                        pinch_start_y = info[5] 
                        
                else:
                    if is_pinched_index:
                       
                        is_pinched_index = False
                        
                        end_x = info[4]
                        diff_x = end_x - pinch_start_x
                        
                        if diff_x < -35:
                            spotify.skip_song()
                           
                        elif diff_x > 50:
                            spotify.previous_song()
                        else:
                            spotify.play_pause()
            if results.hand_landmarks:
                for landmarks in results.hand_landmarks:
                    dist, info = my_detector.get_distance(landmarks, 4, 12, frame.shape)

                    if dist <= 60:
                        if not is_pinched_middle:
                            is_pinched_middle=True
                            pinch_start_x = info[4]
                            pinch_start_y = info[5]
                            print("Middle Pinch Started!")
                    else:
                        if is_pinched_middle:
                            is_pinched_middle = False
                            end_y=info[5]
                            diff_y = end_y - pinch_start_y

                            if diff_y < -50:
                                print("Volume Up!")
                                is_pinched = False
                            elif diff_y > 50:
                                print("Volume Down!")
                                is_pinched = False
                            else:
                                spotify.toggle_repeat()


        cv2.imshow("Modern Hand Tracker", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()