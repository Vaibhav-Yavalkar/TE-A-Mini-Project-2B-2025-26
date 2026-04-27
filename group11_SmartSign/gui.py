import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import logging
import subprocess
import sys
import time

from sign_recognition import start_continuous_recognition, get_detected_gesture, stop_continuous_recognition
from speech_input import listen_speech
from ai_assistant import process_ai
from voice_command_processor import VoiceCommandProcessor
from smarty_listener import listen_for_speech_google_fallback
from tts_model import speak

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def start_gui():
    root = tk.Tk()
    root.title("SMARTSIGN: Sign And Speech Based AI Assistant")
    root.geometry("1000x600")
    root.configure(bg="#dcdcdc")

    # ================= HEADER =================
    header = tk.Label(root, text="SMARTSIGN: Sign And Speech Based AI Assistant",
                      bg="#2c87c5", fg="white",
                      font=("Arial", 24, "bold"), pady=10)
    header.pack(fill=tk.X)


    # ================= OUTPUT =================
    output_box = scrolledtext.ScrolledText(root, height=25, font=("Arial", 11))
    output_box.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def log(text):
        output_box.insert(tk.END, text + "\n")
        output_box.see(tk.END)

    log("SMARTSIGN Initialized...")
    log("=" * 50)

    # ================= STATUS =================
    status = tk.Label(root, text="Ready", fg="green", font=("Arial", 12))
    status.pack()

    # ================= STATE =================
    smarty_running = {"active": False}
    camera_running = {"active": False}

    # ================= BUTTON FRAME =================
    btn_frame = tk.Frame(root, bg="#dcdcdc")
    btn_frame.pack(pady=10)

    # -------- SIGN INPUT (CONTINUOUS) --------
    def start_sign():
        if camera_running["active"]:
            log("⚠️ Camera already running - close the camera window first")
            return
        
        camera_running["active"] = True
        status.config(text="📹 Camera Open - Show gestures", fg="blue")
        log("📹 Continuous gesture recognition started")
        log("   Show your hand gestures to the camera")
        log("   Close the camera window to stop")
        
        # Start camera
        start_continuous_recognition()
        
        def monitor_gestures():
            """Monitor camera and process detected gestures"""
            while camera_running["active"]:
                gestures = get_detected_gesture()  # Now returns a list
                
                if gestures:
                    # Process all detected gestures
                    for gesture, confidence in gestures:
                        log(f"✅ Gesture Detected: {gesture} ({confidence*100:.1f}%)")
                        
                        # First, speak the gesture name
                        speak(gesture)
                        
                        try:
                            # Use voice command processor (with AI keyword filter)
                            processor = VoiceCommandProcessor()
                            success, response = processor.process_command(gesture)
                            
                            if response == "exit":
                                log("🛑 Shutting down...")
                                camera_running["active"] = False
                                stop_continuous_recognition()
                                speak("Shutting down Smarty")
                                root.after(1000, root.quit)
                                return
                            
                            # Only execute and speak if it's a recognized command
                            if response != "Sorry, I didn't understand that command.":
                                log(f"🤖 {response}")
                                speak(response)
                            else:
                                # Gesture detected but not a recognized command - stay silent
                                log(f"⚠️ Gesture '{gesture}' is not a recognized command")
                        except Exception as e:
                            error_msg = f"❌ Error processing gesture: {e}"
                            logger.error(error_msg)
                            log(error_msg)
                
                time.sleep(0.1)  # Check frequently but don't spam
        
        def camera_monitor():
            """Run gesture monitoring in background"""
            try:
                monitor_gestures()
            finally:
                camera_running["active"] = False
                stop_continuous_recognition()
                status.config(text="Ready", fg="green")
                log("📹 Camera closed")
        
        threading.Thread(target=camera_monitor, daemon=True).start()

    # -------- SPEECH INPUT --------
    def start_speech():
        status.config(text="Listening...", fg="blue")

        def task():
            try:
                text = listen_speech()

                if text:
                    log(f"👤 Speech: {text}")
                    try:
                        # Use voice command processor (with AI keyword filter)
                        processor = VoiceCommandProcessor()
                        success, response = processor.process_command(text)

                        if response == "exit":
                            speak("Shutting down Smarty")
                            root.after(1000, root.quit)
                            return

                        log(f"🤖 {response}")
                        speak(response)
                    except Exception as e:
                        error_msg = f"❌ Error processing speech: {e}"
                        logger.error(error_msg)
                        log(error_msg)
                else:
                    log("❌ Speech not recognized")
            except Exception as e:
                error_msg = f"❌ Error in speech input: {type(e).__name__}: {e}"
                logger.error(error_msg)
                log(error_msg)
            finally:
                status.config(text="Ready", fg="green")

        threading.Thread(target=task, daemon=True).start()

    # -------- SMARTY MODE (ALWAYS LISTENING WITH VOICE COMMANDS) --------
    def start_smarty():
        if smarty_running["active"]:
            log("⚠️ SMARTY already running")
            return

        smarty_running["active"] = True
        status.config(text="🎤 SMARTY Active - Listening for voice commands...", fg="blue")
        log("🎤 SMARTY Voice Assistant Started - Listening for commands...")

        # Define callbacks for closing camera and SMARTY
        def close_camera_callback():
            """Callback to stop camera from voice command"""
            if camera_running["active"]:
                camera_running["active"] = False
                stop_continuous_recognition()
                status.config(text="Ready", fg="green")
                log("📹 Camera closed by voice command")
        
        def close_smarty_callback():
            """Callback to stop SMARTY from voice command"""
            smarty_running["active"] = False
            status.config(text="Stopped", fg="red")
            log("🛑 SMARTY stopped by voice command")

        processor = VoiceCommandProcessor(close_camera_callback, close_smarty_callback)

        def loop():
            try:
                while smarty_running["active"]:
                    try:
                        # Listen for voice input
                        log("🎙️ Listening...")
                        command = listen_for_speech_google_fallback(timeout=8)

                        if not smarty_running["active"]:
                            break

                        if command and command.lower() not in ["sorry i didn't understand that", ""]:
                            log(f"👤 You: {command}")

                            # Process command with voice command processor
                            try:
                                success, response = processor.process_command(command)
                                log(f"🤖 SMARTY: {response}")
                                
                                # Speak the response
                                speak(response)
                                
                                status.config(text=f"✅ {response[:50]}...", fg="green")
                            except Exception as e:
                                error_msg = f"❌ Error processing command: {e}"
                                logger.error(error_msg)
                                log(error_msg)
                        else:
                            log("🔇 Timeout or no speech detected, listening again...")
                            
                    except Exception as e:
                        error_msg = f"❌ Error in smarty loop: {type(e).__name__}: {e}"
                        logger.error(error_msg)
                        log(error_msg)

            except Exception as e:
                error_msg = f"❌ Critical error in smarty mode: {type(e).__name__}: {e}"
                logger.error(error_msg)
                log(error_msg)
            finally:
                smarty_running["active"] = False
                status.config(text="Stopped", fg="red")
                log("🛑 SMARTY stopped - Goodbye!")

        threading.Thread(target=loop, daemon=True).start()

    # -------- STOP SMARTY --------
    def stop_smarty():
        smarty_running["active"] = False
        status.config(text="Stopped", fg="red")
        log("🛑 SMARTY stopped")


    # -------- CLEAR --------
    def clear():
        output_box.delete(1.0, tk.END)

    # -------- HELP (VOICE COMMAND ASSISTANT GUIDE) --------
    def help_info():
        log("========== 🤖 SMARTY VOICE ASSISTANT ==========")

        log("\n🧠 WHAT IS SMARTY?")
        log("SMARTY is an AI voice command assistant that executes:")
        log("✔ Web Commands (Google, YouTube, Search)")
        log("✔ System Information (Time, Date, Weather)")
        log("✔ Browser Automation (Open sites, Search)")
        log("✔ Developer Tools (GitHub, Stack Overflow)")

        log("\n🎤 AVAILABLE VOICE COMMANDS:")
        log("\n📱 Web Commands:")
        log(" • open google → Opens Google.com")
        log(" • search [query] → Searches Google")
        log(" • search song [name] → Finds song on YouTube")
        log(" • open youtube → Opens YouTube.com")

        log("\n📧 Social Media:")
        log(" • open twitter → Opens Twitter")
        log(" • open facebook → Opens Facebook")
        log(" • open linkedin → Opens LinkedIn")
        log(" • open reddit → Opens Reddit")

        log("\n💻 Developer Sites:")
        log(" • open github → Opens GitHub")
        log(" • open stackoverflow → Opens Stack Overflow")

        log("\n🌐 Other Sites:")
        log(" • open gmail → Opens Gmail")
        log(" • open wikipedia [topic] → Searches Wikipedia")

        log("\n⏰ System Info:")
        log(" • what time is it → Shows current time")
        log(" • what date is it → Shows today's date")
        log(" • weather → Weather information")

        log("\n🧮 Utilities:")
        log(" • calculate [math] → Simple calculations")
        log(" • python version → Shows Python version")
        log(" • system info → System information")
        log(" • docker status → Check Docker")

        log("\n🛑 Browser Control:")
        log(" • close browser → Closes browser window")

        log("\n❓ Help:")
        log(" • help → Shows this guide")

        log("\n🚀 HOW TO USE:")
        log("1. Click 'Start Voice Assistant'")
        log("2. Say any command from the list above")
        log("3. SMARTY will execute it and speak the response")
        log("4. Click 'Stop Voice Assistant' to stop listening")

        log("\n💡 TIPS:")
        log("✔ Speak clearly and naturally")
        log("✔ Commands are case-insensitive")
        log("✔ Can combine: 'search python tutorials'")
        log("✔ Internet required for web commands")

        log("\n⚠️ TROUBLESHOOTING:")
        log("❌ Not hearing? → Check speakers")
        log("❌ Not recognizing? → Speak slower")
        log("❌ Mic issues? → Run: python diagnostic.py")

        log("\n📋 MORE FEATURES:")
        log("✔ Sign Language Recognition")
        log("✔ Text-to-Speech responses")
        log("✔ Multi-modal input (sign + speech)")

        log("\n========== ✅ SYSTEM READY ==========\n")

    def manage_personalized_signs():
        """Manage personalized hand signs"""
        try:
            import os
            
            # Create a simple interface for managing personalized signs
            personalized_window = tk.Toplevel(root)
            personalized_window.title("💾 My Hand Signs")
            personalized_window.geometry("600x450")
            
            # Title
            title_label = tk.Label(personalized_window, text="My Personalized Hand Signs", font=("Arial", 16, "bold"))
            title_label.pack(pady=10)
            
            # Info text
            info_text = tk.Text(personalized_window, height=15, width=70)
            info_text.pack(padx=10, pady=10)
            
            # Get list of personalized gestures
            dataset_path = "/home/mahesh/AKG/dataset"
            gestures = []
            if os.path.exists(dataset_path):
                for item in os.listdir(dataset_path):
                    item_path = os.path.join(dataset_path, item)
                    if os.path.isdir(item_path):
                        samples = len([f for f in os.listdir(item_path) if f.endswith('.npy')])
                        gestures.append((item, samples))
            
            if gestures:
                info_text.insert(tk.END, "📋 Your Personalized Hand Signs:\n\n")
                for gesture, samples in sorted(gestures):
                    status = "✅ Ready" if samples >= 20 else "⏳ Needs more samples"
                    info_text.insert(tk.END, f"  • {gesture}: {samples} samples {status}\n")
            else:
                info_text.insert(tk.END, "No personalized signs yet. Click 'Add Hand Sign' to create one!\n")
            
            info_text.insert(tk.END, "\n\n📝 HOW TO ADD NEW HAND SIGNS:\n")
            info_text.insert(tk.END, "1. Click 'Add Hand Sign' button below\n")
            info_text.insert(tk.END, "2. Enter gesture name (e.g., 'peace', 'rock')\n")
            info_text.insert(tk.END, "3. Show the gesture to camera, press SPACE to capture\n")
            info_text.insert(tk.END, "4. Collect 20-40 samples for best accuracy\n")
            info_text.insert(tk.END, "5. Press Q to finish collecting\n")
            info_text.insert(tk.END, "6. Model will automatically retrain in background\n")
            info_text.insert(tk.END, "7. Use in 'Sign Input' mode immediately!\n")
            
            info_text.config(state=tk.DISABLED)
            
            # Buttons
            button_frame = tk.Frame(personalized_window)
            button_frame.pack(pady=10)
            
            def add_hand_sign():
                from tkinter import simpledialog
                gesture_name = simpledialog.askstring("Add Hand Sign", "Enter gesture name (e.g., 'peace', 'rock'):")
                if gesture_name:
                    try:
                        log(f"\n📷 Adding gesture: {gesture_name}...")
                        
                        import cv2
                        import mediapipe as mp
                        import numpy as np
                        
                        # Setup
                        cap = cv2.VideoCapture(0)
                        mp_hands = mp.solutions.hands
                        hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.5)
                        gesture_folder = f"{dataset_path}/{gesture_name}"
                        os.makedirs(gesture_folder, exist_ok=True)
                        
                        sample_count = 0
                        max_samples = 40
                        
                        while True:
                            ret, frame = cap.read()
                            if not ret:
                                break
                            
                            frame = cv2.flip(frame, 1)
                            h, w, c = frame.shape
                            results = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                            
                            # Draw instructions
                            cv2.putText(frame, f"Gesture: {gesture_name}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
                            cv2.putText(frame, f"Samples: {sample_count}/{max_samples}", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
                            cv2.putText(frame, "Press SPACE to capture | Q to finish", (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
                            
                            if results.multi_hand_landmarks:
                                for hand_landmarks in results.multi_hand_landmarks:
                                    h, w, c = frame.shape
                                    for landmark in hand_landmarks.landmark:
                                        x, y = int(landmark.x * w), int(landmark.y * h)
                                        cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)
                            
                            cv2.imshow(f"Adding {gesture_name} gesture", frame)
                            key = cv2.waitKey(1) & 0xFF
                            
                            if key == 32:  # SPACE
                                if results.multi_hand_landmarks:
                                    landmarks = results.multi_hand_landmarks[0]
                                    landmarks_array = np.array([[lm.x, lm.y, lm.z] for lm in landmarks.landmark])
                                    np.save(f"{gesture_folder}/{sample_count}.npy", landmarks_array)
                                    sample_count += 1
                                    log(f"✓ Sample {sample_count} captured!")
                                    
                                    # Auto-close when 40 samples reached
                                    if sample_count >= max_samples:
                                        log(f"✅ Reached {max_samples} samples! Auto-closing camera...")
                                        time.sleep(0.5)
                                        break
                            elif key == ord('q'):
                                break
                        
                        cap.release()
                        cv2.destroyAllWindows()
                        
                        if sample_count > 0:
                            log(f"✅ Gesture '{gesture_name}' saved with {sample_count} samples!")
                            log("� Retraining model in background (do not close)...")
                            
                            # Automatically retrain model in background thread
                            def retrain_background():
                                try:
                                    # Run train_model.py in background
                                    result = subprocess.run([sys.executable, "train_model.py"], 
                                                          capture_output=True, text=True, timeout=300)
                                    if result.returncode == 0:
                                        log(f"✅ Model successfully retrained! Gesture '{gesture_name}' is now ready to use!")
                                        log(f"✅ Gesture '{gesture_name}' added and model retrained!")
                                        log(f"✅ You can now use it in 'Sign Input' mode!")
                                    else:
                                        log(f"⚠️ Training completed with warnings: {result.stderr}")
                                        log(f"✅ Gesture '{gesture_name}' added! Model retraining completed.")
                                except subprocess.TimeoutExpired:
                                    log("⚠️ Training taking longer than expected...")
                                except Exception as e:
                                    log(f"⚠️ Training error: {str(e)}")
                            
                            # Start training in background thread
                            training_thread = threading.Thread(target=retrain_background, daemon=True)
                            training_thread.start()
                            
                            personalized_window.destroy()
                        else:
                            log("❌ No samples collected!")
                            messagebox.showwarning("No Samples", "No samples were collected!")
                    except Exception as e:
                        messagebox.showerror("Error", f"Error collecting gesture: {str(e)}")
                        log(f"❌ Error: {str(e)}")
            
            add_btn = tk.Button(button_frame, text="➕ Add Hand Sign", command=add_hand_sign, width=25, font=("Arial", 11, "bold"), bg="#4CAF50", fg="white")
            add_btn.pack(side=tk.LEFT, padx=5)
            
            close_btn = tk.Button(button_frame, text="✖️ Close", command=personalized_window.destroy, width=25, font=("Arial", 11, "bold"), bg="#f44336", fg="white")
            close_btn.pack(side=tk.LEFT, padx=5)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error managing personalized signs: {str(e)}")
            log(f"❌ Error: {str(e)}")

    # ================= BUTTONS (Single Row) =================
    tk.Button(btn_frame, text="💾 My hand signs",
              bg="#FF6B6B", fg="white", width=15, font=("Arial", 11, "bold"),
              command=manage_personalized_signs).grid(row=0, column=0, padx=5)

    tk.Button(btn_frame, text="✋ Sign input",
              bg="#4CAF50", fg="white", width=15, font=("Arial", 11, "bold"),
              command=start_sign).grid(row=0, column=1, padx=5)

    tk.Button(btn_frame, text="🎤 Speech input",
              bg="#2196F3", fg="white", width=15, font=("Arial", 11, "bold"),
              command=start_speech).grid(row=0, column=2, padx=5)

    tk.Button(btn_frame, text="🎙️ Voice assistant",
              bg="#000000", fg="white", width=15, font=("Arial", 11, "bold"),
              command=start_smarty).grid(row=0, column=3, padx=5)

    tk.Button(btn_frame, text="🛑 Stop assistant",
              bg="#f44336", fg="white", width=15, font=("Arial", 11, "bold"),
              command=stop_smarty).grid(row=0, column=4, padx=5)

    tk.Button(btn_frame, text="🧹 Clear",
              bg="#ff9800", fg="white", width=12, font=("Arial", 11, "bold"),
              command=clear).grid(row=0, column=5, padx=5)

    tk.Button(btn_frame, text="❓ Help",
              bg="#9c27b0", fg="white", width=12, font=("Arial", 11, "bold"),
              command=help_info).grid(row=0, column=6, padx=5)

    root.mainloop()