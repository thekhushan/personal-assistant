import pygame
import asyncio
import edge_tts
import os
import random
import uuid
from dotenv import dotenv_values

# --- Environment & Constants ---
env_vars = dotenv_values(".env")
AssistantVoice = env_vars.get("AssistanceVoice", "en-US-EricNeural")
CHAT_LOG_DIR = "Data"
os.makedirs(CHAT_LOG_DIR, exist_ok=True)

# --- TTS Functionality ---
async def TextToAudioFile(text, filename) -> None:
    communicate = edge_tts.Communicate(text, AssistantVoice, pitch='+5Hz', rate='+13%')
    await communicate.save(filename)

def TTS(text, func=lambda *_: True):
    unique_filename = f"speech_{uuid.uuid4().hex}.mp3"
    file_path = os.path.join(CHAT_LOG_DIR, unique_filename)

    try:
        asyncio.run(TextToAudioFile(text, file_path))

        pygame.mixer.init()
        pygame.mixer.music.load(file_path)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            if func() is False:
                break
            pygame.time.Clock().tick(10)

    except Exception as e:
        print(f"[Error - TTS] {e}")

    finally:
        try:
            func(False)
            pygame.mixer.music.stop()
            pygame.mixer.quit()
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            print(f"[Error - Cleanup] {e}")

def TextToSpeech(text, func=lambda *_: True):
    sentences = str(text).split(".")
    responses = ["I hope that helps.", "Let me know if you need more.", "That's all for now."]

    if len(sentences) > 4 and len(text) >= 250:
        short_text = ".".join(sentences[0:2]) + ". " + random.choice(responses)
        TTS(short_text, func)
    else:
        TTS(text, func)

# --- Main Loop ---
if __name__ == "__main__":
    while True:
        user_input = input("Type something for the assistant to speak (or 'exit' to quit): ")
        if user_input.lower() == "exit":
            break
        TextToSpeech(user_input)
