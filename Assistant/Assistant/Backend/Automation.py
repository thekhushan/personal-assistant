from AppOpener import close
from webbrowser import open as webopen
from pywhatkit import search, playonyt
from dotenv import dotenv_values
from bs4 import BeautifulSoup
from rich import print
from groq import Groq
import webbrowser
import subprocess
import shutil
import requests
import keyboard
import asyncio
import os
import psutil  # Added psutil import



classes = ["zCubwf", "hgKElc", "LTKOO sY7ric", "gsrt vk_bk FzvWSb YwPhnf", "pclqee", "tw-Data-text-small tw-ta",
           "IZ6rdc", "O5uR6d LTKOO", "vlzY6d", "webanswers-webanswers_table__webanswers-table", "dDoNo ikb48b gsrt",
           "sXLaOe", "LWkfKe", "VQF4g", "qv3Wpe", "kno-rdesc", "SPZz6b"]

useragent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4696.75 Safari/537.36'

Professional_responses = [
    "Your satisfaction is my top priority; feel free to reach out if there's anything else I can help with.",
    "I'm at your service for any additional questions or support you may need—don't hesitate to ask."
]

messages = []

SystemChatBot = [{"role": "system", "content": f"Hello, I am {Username}, You're a content writer. You have to write content like a letter."}]

# List of popular websites to open
popular_websites = {
    "youtube": "https://www.youtube.com",
    "instagram": "https://www.instagram.com",
    "facebook": "https://www.facebook.com",
    "twitter": "https://www.twitter.com",
    "google": "https://www.google.com"
}

def GoogleSearch(Topic):
    search(Topic)
    return True


def Content(Topic):
    def OpenNotepad(File):
        default_text_editor = 'notepad.exe'
        subprocess.Popen([default_text_editor, File])

    def ContentWriter(prompt):
        messages.append({"role": "user", "content": f"{prompt}"})

        completion = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=SystemChatBot + messages,
            max_tokens=2048,
            temperature=0.7,
            top_p=1,
            stream=True,
            stop=None
        )

        Answer = ""
        for chunk in completion:
            if chunk.choices[0].delta.content:
                Answer += chunk.choices[0].delta.content

        Answer = Answer.replace("</s>", "")
        messages.append({"role": "assistant", "content": Answer})
        return Answer

    Topic: str = Topic.replace("Content", "")
    ContentByAI = ContentWriter(Topic)

    os.makedirs("Data", exist_ok=True)
    with open(rf"Data\{Topic.lower().replace(' ', '')}.txt", "w", encoding="utf-8") as file:
        file.write(ContentByAI)
        file.close()

    OpenNotepad(rf"Data\{Topic.lower().replace(' ', '')}.txt")
    return True


def YoutubeSearch(Topic):
    Url4Search = f"https://www.youtube.com/results?search_query={Topic}"
    webbrowser.open(Url4Search)
    return True


def PlayYoutube(query):
    playonyt(query)
    return True


def OpenApp(app_name):
    # Try to find the full path of the app using shutil.which() which searches the PATH
    app_path = shutil.which(app_name)

    # If the app is found in PATH, use subprocess to open it
    if app_path:
        try:
            subprocess.Popen([app_path])
            print(f"Successfully opened {app_name}")
            return True
        except Exception as e:
            print(f"Error opening {app_name}: {e}")
            return False
    else:
        # If app is not found in PATH, check for specific well-known paths for some common applications
        known_paths = {
            'notepad': r'C:\Windows\System32\notepad.exe',
            'calculator': r'C:\Windows\System32\calc.exe',
            # Add more paths as necessary for other apps
            'chrome': r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            'firefox': r'C:\Program Files\Mozilla Firefox\firefox.exe'
        }

        # Check if app is in known paths
        if app_name.lower() in known_paths:
            try:
                subprocess.Popen([known_paths[app_name.lower()]])
                print(f"Successfully opened {app_name} from known path")
                return True
            except Exception as e:
                print(f"Error opening {app_name}: {e}")
                return False
        else:
            # If app is not found, search for it on Google
            print(f"App '{app_name}' not found in PATH or known locations. Searching on Google...")
            webbrowser.open(f"https://www.google.com/search?q={app_name}")
            return False


def CloseApp(app):
    if "chrome" in app:
        pass
    else:
        try:
            close(app, match_closest=True, output=True, throw_error=True)
            return True
        except:
            print(f"Error closing {app} using AppOpener.")
            return CloseAppUsingPsutil(app)  # Fallback to psutil method


def CloseAppUsingPsutil(app_name):
    # Iterate through all running processes
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            if app_name.lower() in proc.info['name'].lower():
                proc.terminate()
                print(f"Successfully terminated {app_name}")
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    print(f"Could not find process for {app_name}")
    return False


def System(command):
    def mute():
        keyboard.press_and_release("volume mute")

    def unmute():
        keyboard.press_and_release("volume mute")

    def volume_up():
        keyboard.press_and_release("volume up")

    def volume_down():
        keyboard.press_and_release("volume down")

    if command == "mute":
        mute()
    elif command == "unmute":
        unmute()
    elif command == "volume up":
        volume_up()
    elif command == "volume down":
        volume_down()
    return True


async def TranslateAndExecute(commands: list[str]):
    funcs = []
    for command in commands:
        if command.startswith("open"):
            website_name = command.removeprefix("open ").lower()

            # Check if the command matches any popular website
            if website_name in popular_websites:
                print(f"Opening {website_name}...")
                webbrowser.open(popular_websites[website_name])
                continue  # Skip further execution for this command
            else:
                fun = asyncio.to_thread(OpenApp, website_name)
                funcs.append(fun)

        elif command.startswith("close "):
            fun = asyncio.to_thread(CloseApp, command.removeprefix("close "))
            funcs.append(fun)

        elif command.startswith("play "):
            fun = asyncio.to_thread(PlayYoutube, command.removeprefix("play "))
            funcs.append(fun)

        elif command.startswith("content "):
            fun = asyncio.to_thread(Content, command.removeprefix("content "))
            funcs.append(fun)

        elif command.startswith("google search "):
            fun = asyncio.to_thread(GoogleSearch, command.removeprefix("google search "))
            funcs.append(fun)

        elif command.startswith("youtube search "):
            fun = asyncio.to_thread(YoutubeSearch, command.removeprefix("youtube search "))
            funcs.append(fun)

        elif command.startswith("system "):
            fun = asyncio.to_thread(System, command.removeprefix("system "))
            funcs.append(fun)

        else:
            print(f"No Function Found for {command}")

    results = await asyncio.gather(*funcs)

    for result in results:
        if isinstance(result, str):
            yield result
        else:
            yield result


async def Automation(commands: list[str]):
    async for result in TranslateAndExecute(commands):
        pass
    return True
OpenApp('setting')