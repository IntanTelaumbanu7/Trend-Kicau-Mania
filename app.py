"""
🎬 KICAU MANIA - FINAL STABLE VERSION
✔ Auto detect kamera
✔ Anti freeze OpenCV
✔ Kucing muncul saat tangan bergerak
"""

import cv2
import numpy as np
from pathlib import Path
import pygame
import time
import os

# 🔥 Fix audio
os.environ["SDL_AUDIODRIVER"] = "directsound"

# MediaPipe
try:
    import mediapipe as mp
    HAS_MEDIAPIPE = True
except ImportError:
    print("⚠️ MediaPipe tidak terdeteksi")
    HAS_MEDIAPIPE = False


def find_cat_video():
    videos_folder = Path("videos")
    if videos_folder.exists():
        video_files = list(videos_folder.glob("*.mp4"))
        if video_files:
            return str(video_files[0])
    return None


# 🔥 DETEKSI KAMERA TANPA FREEZE
def find_working_camera():
    print("🔍 Mencari kamera...")

    for i in range(3):  # coba index 0,1,2
        cap = cv2.VideoCapture(i, cv2.CAP_MSMF)

        if cap.isOpened():
            print(f"✅ Kamera ditemukan di index {i}")
            return cap
        else:
            cap.release()

    print("❌ Kamera tidak ditemukan")
    return None


def detect_hand_gesture(frame, prev_x):
    if not HAS_MEDIAPIPE:
        return frame, False, prev_x

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(max_num_hands=1)
    mp_draw = mp.solutions.drawing_utils

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(frame_rgb)

    move_detected = False

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            x = int(hand_landmarks.landmark[0].x * frame.shape[1])

            if prev_x is not None and abs(x - prev_x) > 40:
                move_detected = True

            prev_x = x

    hands.close()
    return frame, move_detected, prev_x


def main():
    print("🎬 KICAU MANIA START")

    # 🎵 AUDIO
    try:
        pygame.mixer.init()
        pygame.mixer.music.load("sound.mp3")
        pygame.mixer.music.play(-1)
    except:
        print("⚠️ Audio tidak aktif")

    webcam = find_working_camera()
    if webcam is None:
        return

    cat_path = find_cat_video()
    has_cat = cat_path is not None

    if has_cat:
        cat_video = cv2.VideoCapture(cat_path)

    prev_x = None
    last_move_time = 0

    while True:
        ret, frame = webcam.read()
        if not ret:
            print("❌ Gagal baca kamera")
            break

        frame = cv2.resize(frame, (640, 480))

        # 🔥 DETEKSI GERAKAN
        frame, move_detected, prev_x = detect_hand_gesture(frame, prev_x)

        if move_detected:
            last_move_time = time.time()

        cat_show = (time.time() - last_move_time) < 1

        if has_cat and cat_show:
            ret_cat, cat_frame = cat_video.read()
            if not ret_cat:
                cat_video.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret_cat, cat_frame = cat_video.read()

            cat_frame = cv2.resize(cat_frame, (640, 480))

            offset = np.random.randint(-20, 20)
            M = np.float32([[1, 0, offset], [0, 1, 0]])
            cat_frame = cv2.warpAffine(cat_frame, M, (640, 480))

            combined = np.hstack([cat_frame, frame])
        else:
            combined = frame

        cv2.imshow("Kicau Mania AI", combined)

        key = cv2.waitKey(1)

        if key == ord('q'):
            break

    webcam.release()
    if has_cat:
        cat_video.release()

    pygame.mixer.quit()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()