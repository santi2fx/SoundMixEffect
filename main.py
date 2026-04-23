# main.py - แก้ไขส่วน import mediapipe
import os
import json
import threading
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.core.audio import SoundLoader
from kivy.clock import Clock
from kivy.logger import Logger
from kivy.core.window import Window

# สำหรับ Audio Playback (simpleaudio + pydub)
try:
    from pydub import AudioSegment
    import simpleaudio as sa
    SIMPLEAUDIO_AVAILABLE = True
except ImportError:
    SIMPLEAUDIO_AVAILABLE = False
    print("Warning: pydub/simpleaudio not installed")

# ตั้งค่าหน้าต่าง
Window.size = (400, 600)

# สำหรับ Hotkey
try:
    from pynput import keyboard
    from pynput.keyboard import Key, KeyCode, Listener
    PYNPUT_AVAILABLE = True
except ImportError:
    PYNPUT_AVAILABLE = False
    print("Warning: pynput not installed")

# สำหรับ Speech Recognition
try:
    import speech_recognition as sr
    SPEECH_AVAILABLE = True
except ImportError:
    SPEECH_AVAILABLE = False
    print("Warning: SpeechRecognition not installed")

# สำหรับ Gesture Recognition - แก้ไขตรงนี้
try:
    import cv2
    import mediapipe as mp
    # วิธีใหม่สำหรับ mediapipe เวอร์ชันล่าสุด
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision
    # หรือใช้วิธีนี้
    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils
    GESTURE_AVAILABLE = True
    print("MediaPipe imported successfully")
except ImportError as e:
    GESTURE_AVAILABLE = False
    print(f"Warning: OpenCV/MediaPipe not installed: {e}")
except AttributeError as e:
    # ถ้าเกิด AttributeError ให้ลองวิธีอื่น
    try:
        import mediapipe as mp
        # สำหรับ mediapipe เวอร์ชันเก่า
        mp_hands = mp.solutions.hands
        mp_drawing = mp.solutions.drawing_utils
        GESTURE_AVAILABLE = True
        print("MediaPipe (old version) imported")
    except:
        GESTURE_AVAILABLE = False
        print(f"Warning: MediaPipe import failed: {e}")

# ========== ข้อมูลเสียงครบ 10 เสียง ==========
SOUNDS = [
    {"id": 1, "name": "ปรบมือ", "file": "sounds/driken5482-applause-cheer-236786 (1).mp3", "thai": "ปรบมือ", "english": "clap", "gesture": 1, "default_hotkey": "ctrl+1"},
    {"id": 2, "name": "เชียร์", "file": "sounds/driken5482-applause-cheer-236786 (2).mp3", "thai": "เชียร์", "english": "cheer", "gesture": 2, "default_hotkey": "ctrl+2"},
    {"id": 3, "name": "หัวเราะ", "file": "sounds/ribhavagrawal-laughing-crowd-sound-effect-type-03-294200.mp3", "thai": "หัวเราะ", "english": "laugh", "gesture": 3, "default_hotkey": "ctrl+3"},
    {"id": 4, "name": "นกหวีด", "file": "sounds/freesound_community-calling-whistle-41861.mp3", "thai": "นกหวีด", "english": "whistle", "gesture": 4, "default_hotkey": "ctrl+4"},
    {"id": 5, "name": "บู้", "file": "sounds/freesound_community-very-loud-scary-static-103536.mp3", "thai": "บู้", "english": "boo", "gesture": 5, "default_hotkey": "ctrl+5"},
    {"id": 6, "name": "ตบโต๊ะ", "file": "sounds/alex_jauk-smack-sound-192020.mp3", "thai": "ตบโต๊ะ", "english": "table hit", "gesture": 6, "default_hotkey": "ctrl+6"},
    {"id": 7, "name": "อื้อ", "file": "sounds/dragon-studio-wow-423653.mp3", "thai": "อื้อ", "english": "ooo", "gesture": 7, "default_hotkey": "ctrl+7"},
    {"id": 8, "name": "ปรบมือช้า", "file": "sounds/vvqne-applause-383901.mp3", "thai": "ปรบมือช้า", "english": "slow clap", "gesture": 8, "default_hotkey": "ctrl+8"},
    {"id": 9, "name": "ระฆัง", "file": "sounds/dragon-studio-scary-bells-359875.mp3", "thai": "ระฆัง", "english": "bell", "gesture": 9, "default_hotkey": "ctrl+9"},
    {"id": 10, "name": "ดนตรี", "file": "sounds/ioberg-relaxing-guitar-loop-v5-245859.mp3", "thai": "ดนตรี", "english": "music", "gesture": 10, "default_hotkey": "ctrl+0"},
]

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hotkey_config.json")

# ========== Sound Manager ==========
class SoundManager:
    def __init__(self):
        self.current_sound = None
        self.sounds_cache = {}
        self.simpleaudio_playback = None
        
    def play(self, sound_id):
        for sound in SOUNDS:
            if sound["id"] == sound_id:
                if os.path.exists(sound["file"]):
                    if SIMPLEAUDIO_AVAILABLE:
                        try:
                            audio = AudioSegment.from_file(sound["file"])
                            self.simpleaudio_playback = sa.play_buffer(
                                audio.raw_data,
                                num_channels=audio.channels,
                                bytes_per_sample=audio.sample_width,
                                sample_rate=audio.frame_rate
                            )
                            Logger.info(f"Playing: {sound['name']}")
                            return True
                        except Exception as e:
                            Logger.error(f"simpleaudio error: {e}")
                    
                    try:
                        if sound_id not in self.sounds_cache:
                            self.sounds_cache[sound_id] = SoundLoader.load(sound["file"])
                        if self.sounds_cache[sound_id]:
                            self.sounds_cache[sound_id].play()
                            Logger.info(f"Playing: {sound['name']}")
                            return True
                    except Exception as e:
                        Logger.error(f"SoundLoader error: {e}")
                    
                    Logger.error(f"Cannot load sound: {sound['file']}")
                    return False
                else:
                    Logger.warning(f"Sound file not found: {sound['file']}")
                    return False
        return False
    
    def stop(self):
        if self.simpleaudio_playback:
            self.simpleaudio_playback.stop()
        for sound in self.sounds_cache.values():
            if sound:
                sound.stop()

# ========== Hotkey Manager ==========
class HotkeyManager:
    def __init__(self, callback):
        self.callback = callback
        self.hotkeys = {}
        self.listener = None
        self.current_listening_id = None
        self.load_config()
        
    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    for sid, hotkey_str in config.items():
                        self.hotkeys[int(sid)] = hotkey_str
            except Exception as e:
                Logger.error(f"Error loading config: {e}")
        
        for sound in SOUNDS:
            if sound["id"] not in self.hotkeys:
                self.hotkeys[sound["id"]] = sound["default_hotkey"]
    
    def save_config(self):
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump({str(k): v for k, v in self.hotkeys.items()}, f, indent=2, ensure_ascii=False)
        except Exception as e:
            Logger.error(f"Error saving config: {e}")
    
    def start_listening(self):
        if not PYNPUT_AVAILABLE:
            Logger.error("Hotkey not available")
            return
        if self.listener:
            self.stop_listening()
        
        try:
            self.listener = Listener(on_press=self.on_press)
            self.listener.start()
            Logger.info("Hotkey listener started")
        except Exception as e:
            Logger.error(f"Failed to start hotkey listener: {e}")
    
    def stop_listening(self):
        if self.listener:
            self.listener.stop()
            self.listener = None
    
    def on_press(self, key):
        try:
            hotkey_str = self._key_to_string(key)
            for sound_id, hotkey in self.hotkeys.items():
                if hotkey.lower() == hotkey_str.lower():
                    Clock.schedule_once(lambda dt, sid=sound_id: self.callback(sid), 0)
                    break
        except Exception as e:
            Logger.error(f"Hotkey error: {e}")
    
    def _key_to_string(self, key):
        if isinstance(key, KeyCode):
            if key.char:
                return key.char
            else:
                return str(key).replace("KeyCode.", "")
        elif isinstance(key, Key):
            name_map = {
                Key.ctrl_l: "ctrl",
                Key.ctrl_r: "ctrl",
                Key.alt_l: "alt",
                Key.alt_r: "alt",
                Key.shift: "shift",
            }
            return name_map.get(key, key.name)
        return str(key)
    
    def set_hotkey_for_sound(self, sound_id, callback):
        self.current_listening_id = sound_id
        keys_pressed = []
        timeout_event = [None]
        
        def save_hotkey():
            if keys_pressed:
                hotkey_str = '+'.join(keys_pressed)
                self.hotkeys[sound_id] = hotkey_str
                self.save_config()
                Clock.schedule_once(lambda dt, hs=hotkey_str: callback(hs), 0)
        
        def on_press_for_set(key):
            try:
                key_str = self._key_to_string(key)
                if key_str and key_str not in keys_pressed:
                    keys_pressed.append(key_str)
                
                if timeout_event[0]:
                    timeout_event[0].cancel()
                
                timeout_event[0] = threading.Timer(0.5, save_hotkey)
                timeout_event[0].start()
            except:
                pass
        
        def on_release_for_set(key):
            try:
                if not keys_pressed:
                    return
                save_hotkey()
                if timeout_event[0]:
                    timeout_event[0].cancel()
                return False
            except:
                return False
        
        temp_listener = Listener(on_press=on_press_for_set, on_release=on_release_for_set)
        temp_listener.start()

# ========== Speech Manager ==========
class SpeechManager:
    def __init__(self, callback):
        self.callback = callback
        self.recognizer = None
        self.microphone = None
        self.is_listening = False
        self.listen_thread = None
        
        if SPEECH_AVAILABLE:
            try:
                self.recognizer = sr.Recognizer()
                self.microphone = sr.Microphone()
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source)
                Logger.info("Speech recognition initialized")
            except Exception as e:
                Logger.error(f"Speech initialization error: {e}")
                self.microphone = None
    
    def start_listening(self):
        if not SPEECH_AVAILABLE or not self.microphone:
            Logger.error("Speech recognition not available")
            return
        if self.is_listening:
            return
        
        self.is_listening = True
        self.listen_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.listen_thread.start()
        Logger.info("Speech listening started")
    
    def _listen_loop(self):
        while self.is_listening:
            try:
                with self.microphone as source:
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=3)
                
                try:
                    text = self.recognizer.recognize_google(audio, language="th-TH").lower()
                    print(f"Recognized: {text}")
                    
                    for sound in SOUNDS:
                        if sound["thai"].lower() in text or sound["english"].lower() in text:
                            Clock.schedule_once(lambda dt, sid=sound["id"]: self.callback(sid), 0)
                            break
                except sr.UnknownValueError:
                    pass
                except sr.RequestError as e:
                    Logger.error(f"Speech recognition error: {e}")
                except Exception as e:
                    Logger.error(f"Speech error: {e}")
                    
            except sr.WaitTimeoutError:
                pass
            except Exception as e:
                Logger.error(f"Listen loop error: {e}")
    
    def stop_listening(self):
        self.is_listening = False
        Logger.info("Speech listening stopped")

# ========== Gesture Manager (ปรับปรุง) ==========
class GestureManager:
    def __init__(self, callback):
        self.callback = callback
        self.hands = None
        self.cap = None
        self.is_running = False
        self.last_play_time = {}
        self.cooldown = 0.5
        self.gesture_thread = None
        
        if GESTURE_AVAILABLE:
            try:
                # ลองหลายวิธีในการสร้าง hands object
                if hasattr(mp, 'solutions'):
                    self.hands = mp.solutions.hands.Hands(
                        static_image_mode=False,
                        max_num_hands=1,
                        min_detection_confidence=0.7,
                        min_tracking_confidence=0.5
                    )
                    self.use_old_api = True
                    print("Using old MediaPipe API")
                else:
                    # สำหรับเวอร์ชันใหม่
                    self.use_old_api = False
                    print("Using new MediaPipe API - gesture might need adjustment")
            except Exception as e:
                print(f"MediaPipe initialization error: {e}")
                self.hands = None
    
    def start(self):
        if not GESTURE_AVAILABLE or self.hands is None:
            Logger.error("Gesture recognition not available")
            return
        if self.is_running:
            return
        
        self.is_running = True
        self.gesture_thread = threading.Thread(target=self._detect_loop, daemon=True)
        self.gesture_thread.start()
        Logger.info("Gesture detection started")
    
    def _detect_loop(self):
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                Logger.error("Cannot open camera")
                self.is_running = False
                return
            
            import time
            while self.is_running:
                success, frame = self.cap.read()
                if not success:
                    continue
                
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                if self.use_old_api and self.hands:
                    result = self.hands.process(frame_rgb)
                    
                    if result.multi_hand_landmarks:
                        for hand_landmarks in result.multi_hand_landmarks:
                            finger_count = self._count_fingers_simple(hand_landmarks)
                            
                            current_time = time.time()
                            for sound in SOUNDS:
                                if sound["gesture"] == finger_count and finger_count > 0:
                                    last_time = self.last_play_time.get(sound["id"], 0)
                                    if current_time - last_time > self.cooldown:
                                        Clock.schedule_once(lambda dt, sid=sound["id"]: self.callback(sid), 0)
                                        self.last_play_time[sound["id"]] = current_time
                                    break
                            
                            # วาด landmarks
                            if 'mp_drawing' in globals():
                                mp_drawing.draw_landmarks(frame, hand_landmarks, mp.solutions.hands.HAND_CONNECTIONS)
                
                # แสดงภาพ
                cv2.imshow('Gesture Control (Press ESC to close)', frame)
                if cv2.waitKey(1) & 0xFF == 27:  # ESC key
                    break
                    
        except Exception as e:
            Logger.error(f"Gesture detection error: {e}")
        finally:
            if self.cap:
                self.cap.release()
            cv2.destroyAllWindows()
    
    def _count_fingers_simple(self, hand_landmarks):
        """นับจำนวนนิ้วแบบง่าย"""
        # จุดปลายนิ้ว
        finger_tips = [4, 8, 12, 16, 20]  # นิ้วโป้ง, ชี้, กลาง, นาง, ก้อย
        finger_pips = [3, 6, 10, 14, 18]  # ข้อนิ้วกลาง
        
        count = 0
        # นิ้วโป้ง (ตรวจแนวนอน)
        if hand_landmarks.landmark[finger_tips[0]].x > hand_landmarks.landmark[finger_pips[0]].x:
            count += 1
        
        # นิ้วอื่นๆ (ตรวจแนวตั้ง)
        for i in range(1, 5):
            if hand_landmarks.landmark[finger_tips[i]].y < hand_landmarks.landmark[finger_pips[i]].y:
                count += 1
        
        return count
    
    def stop(self):
        self.is_running = False
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        Logger.info("Gesture detection stopped")

# ========== Kivy UI ==========
class SoundMixEffectApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.sound_manager = SoundManager()
        self.hotkey_manager = None
        self.speech_manager = None
        self.gesture_manager = None
        
    def build(self):
        self.title = "Sound Mix Effect"
        
        root = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # หัวข้อ
        title_label = Label(
            text="[b]Sound Mix Effect[/b]",
            markup=True,
            size_hint_y=0.08,
            font_size='24sp'
        )
        root.add_widget(title_label)
        
        # ปุ่มควบคุมโหมด
        mode_layout = BoxLayout(size_hint_y=0.12, spacing=10)
        
        self.btn_speech = Button(
            text="🎤 Voice Control Off",
            background_color=(0.2, 0.8, 0.2, 1)
        )
        self.btn_speech.bind(on_press=self.toggle_speech)
        mode_layout.add_widget(self.btn_speech)
        
        self.btn_gesture = Button(
            text="✋ Gesture Control Off",
            background_color=(0.6, 0.2, 0.8, 1)
        )
        self.btn_gesture.bind(on_press=self.toggle_gesture)
        mode_layout.add_widget(self.btn_gesture)
        
        root.add_widget(mode_layout)
        
        # รายการเสียง
        scroll = ScrollView(size_hint_y=0.7)
        self.sound_layout = GridLayout(cols=1, spacing=5, size_hint_y=None)
        self.sound_layout.bind(minimum_height=self.sound_layout.setter('height'))
        
        self.hotkey_labels = {}
        for sound in SOUNDS:
            row = BoxLayout(size_hint_y=None, height=30, spacing=10)
            
            play_btn = Button(
                text=f"🔊 {sound['english']}",
                size_hint_x=0.35,
                background_color=(0.3, 0.5, 0.8, 1)
            )
            play_btn.bind(on_press=lambda btn, sid=sound['id']: self.play_sound(sid))
            row.add_widget(play_btn)
            
            hotkey_label = Label(
                text=f"[b]Hotkey:[/b] {self.get_hotkey_text(sound['id'])}",
                markup=True,
                size_hint_x=0.4
            )
            row.add_widget(hotkey_label)
            self.hotkey_labels[sound['id']] = hotkey_label
            
            set_btn = Button(
                text="⚙ Configure",
                size_hint_x=0.25,
                background_color=(0.8, 0.6, 0.2, 1)
            )
            set_btn.bind(on_press=lambda btn, sid=sound['id']: self.start_hotkey_setup(sid))
            row.add_widget(set_btn)
            
            self.sound_layout.add_widget(row)
        
        scroll.add_widget(self.sound_layout)
        root.add_widget(scroll)
        
        # Status bar
        self.status_label = Label(
            text="✅ Ready",
            size_hint_y=0.05,
            font_size='14sp',
            color=(0.3, 0.7, 0.3, 1)
        )
        root.add_widget(self.status_label)
        
        Clock.schedule_once(self.init_managers, 0)
        
        return root
    
    def init_managers(self, dt):
        self.hotkey_manager = HotkeyManager(self.play_sound)
        self.hotkey_manager.start_listening()
        
        self.speech_manager = SpeechManager(self.play_sound)
        self.gesture_manager = GestureManager(self.play_sound)
        
        self.update_status("✅ Ready | Press buttons to play sounds")
    
    def get_hotkey_text(self, sound_id):
        if self.hotkey_manager:
            return self.hotkey_manager.hotkeys.get(sound_id, "None")
        return "None"
    
    def play_sound(self, sound_id):
        self.sound_manager.play(sound_id)
        sound_name = SOUNDS[sound_id-1]['english']
        self.update_status(f"🔊 Playing: {sound_name}")
        Clock.schedule_once(lambda dt: self.clear_status(), 2)
    
    def clear_status(self):
        self.update_status("✅ Ready")
    
    def update_status(self, text):
        self.status_label.text = text
    
    def start_hotkey_setup(self, sound_id):
        sound_name = SOUNDS[sound_id-1]['english']
        self.update_status(f"⏳ Press key for: {sound_name}")
        
        def on_hotkey_set(hotkey_str):
            self.update_status(f"✅ Hotkey set successfully: {hotkey_str}")
            if sound_id in self.hotkey_labels:
                self.hotkey_labels[sound_id].text = f"[b]Hotkey:[/b] {hotkey_str}"
        
        self.hotkey_manager.set_hotkey_for_sound(sound_id, on_hotkey_set)
    
    def toggle_speech(self, instance):
        if self.speech_manager.is_listening:
            self.speech_manager.stop_listening()
            self.btn_speech.text = "🎤 เปิด Voice Control"
            self.btn_speech.background_color = (0.2, 0.8, 0.2, 1)
            self.update_status("🎤 ปิด Voice Control แล้ว")
        else:
            self.speech_manager.start_listening()
            self.btn_speech.text = "🎤 Voice Control On"
            self.btn_speech.background_color = (0.8, 0.2, 0.2, 1)
            self.update_status("🎤 Voice Control Activated - Speak commands")
    
    def toggle_gesture(self, instance):
        if self.gesture_manager.is_running:
            self.gesture_manager.stop()
            self.btn_gesture.text = "✋ Gesture Control Off"
            self.btn_gesture.background_color = (0.6, 0.2, 0.8, 1)
            self.update_status("✋ Gesture Control Deactivated")
        else:
            self.gesture_manager.start()
            self.btn_gesture.text = "✋ Gesture Control On"
            self.btn_gesture.background_color = (0.8, 0.2, 0.2, 1)
            self.update_status("✋ Gesture Control Activated - Show 1-10 fingers")
    
    def on_stop(self):
        if self.hotkey_manager:
            self.hotkey_manager.stop_listening()
            self.hotkey_manager.save_config()
        if self.speech_manager:
            self.speech_manager.stop_listening()
        if self.gesture_manager:
            self.gesture_manager.stop()

if __name__ == "__main__":
    SoundMixEffectApp().run()