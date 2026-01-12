import tkinter as tk
import threading
import queue
import sys
import time

# --- Add Backend folder to sys.path ---
backend_path = r"Your Backend Folder path"
if backend_path not in sys.path:
    sys.path.append(backend_path)

# Import necessary modules
from GUI import AIBotGUI
import SpeechtoText
from Model import FirstLayerDMM
import TexttoSpeech
import RealtimeSearchEngine
import Chatbot
import Automation

# Queue to pass recognized speech to GUI
result_queue = queue.Queue()

# Event-driven speech recognition function
def run_speech_recognition():
    while True:
        if gui_app.mic_state:
            try:
                print("[Mic ON] Waiting for input...")
                text = SpeechtoText.SpeechRecognition()
                if text and gui_app.mic_state:  # Double-check mic is still on
                    result_queue.put(text)
                time.sleep(0.2)  # Reduced sleep time for quicker response
            except Exception as e:
                print("Speech recognition error:", e)
        else:
            print("[Mic OFF] Not listening.")
            time.sleep(0.5)

# Function to handle Text-to-Speech (TTS) in a separate thread
def speak_ai_response(ai_response):
    try:
        print(f"[Speaking AI Response]: {ai_response}")
        # Make sure the entire response is passed to TTS, and handle it properly
        TexttoSpeech.TextToSpeech(ai_response)  # Ensure this is non-blocking
    except Exception as e:
        print(f"[Error in TTS]: {e}")

# Function to process results from speech recognition
def process_results():
    try:
        while not result_queue.empty():
            text = result_queue.get_nowait()

            if not gui_app.chat_frame:
                gui_app.show_chat()

            gui_app.chat_log.insert(tk.END, f"User: {text}\n")
            gui_app.chat_log.see(tk.END)

            # Get AI response using FirstLayerDMM (asynchronously to avoid lag)
            def get_ai_response():
                ai_response = FirstLayerDMM(text)
                first_word = ai_response[0].split()[0]

                if first_word.lower() == 'realtime':
                    ai_response = RealtimeSearchEngine.RealtimeSearchEngine(' '.join(ai_response[0].split()[1:]))
                elif first_word.lower() == 'general':
                    ai_response = Chatbot.ChatBot(' '.join(ai_response[0].split()[1:]))
                elif first_word.lower() in ['open', 'play', 'content', 'google search', 'youtube search', 'system']:
                    command = ' '.join(ai_response[0].split()[1:])
                    if first_word.lower() == 'open':
                        Automation.OpenApp(command)
                    elif first_word.lower() == 'play':
                        Automation.playonyt(command)
                    elif first_word.lower() == 'content':
                        Automation.Content(command)
                    elif first_word.lower() == 'google search':
                        Automation.GoogleSearch(command)
                    elif first_word.lower() == 'youtube search':
                        Automation.YoutubeSearch(command)
                    elif first_word.lower() == 'system':
                        Automation.System(command)

                print(f"[AI Response]: {ai_response}")

                # Run TTS in a separate thread to avoid blocking the main thread
                threading.Thread(target=speak_ai_response, args=(ai_response,), daemon=True).start()

                gui_app.chat_log.insert(tk.END, f"AI: {ai_response}\n")
                gui_app.chat_log.see(tk.END)

            # Run AI response asynchronously to avoid blocking UI
            threading.Thread(target=get_ai_response, daemon=True).start()

    except Exception as e:
        print("Error processing results:", e)

    # Update the UI periodically (every 50ms)
    root.after(50, process_results)

# Setup GUI
root = tk.Tk()
gui_app = AIBotGUI(root)

# Start background thread for speech recognition
speech_thread = threading.Thread(target=run_speech_recognition, daemon=True)
speech_thread.start()

# Start checking for recognition results
root.after(50, process_results)  # Reduced interval for quicker UI updates

# Start GUI main loop
root.mainloop()
