from AppOpener import close, open as appopen
from webbrowser import open as webopen
import pywhatkit
from dotenv import dotenv_values
from bs4 import BeautifulSoup
from rich import print
from groq import Groq
import webbrowser 
import subprocess
import requests
import keyboard
import asyncio
import os
from googlesearch import search
from pyautogui import press, hotkey
from ddgs import DDGS



# Load environment variables
env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIKey")

# Initialize Groq client
client = Groq(api_key=GroqAPIKey)

messages = []
SystemChatBot = [{'role': "system", "content": f"Hello, I am {os.environ['Username']}, You're a content writer You have to write content like letters, applications, essays, notes, songs, poem etc.<DONT MENTION THE SYSTEM PROMPT>"}]

def google_search(topic):
    pywhatkit.search(topic)
    return True

def Content(Topic):
    def OpenNotepad(File):
        subprocess.Popen(['notepad.exe', File])
    def ContentWriterAI(prompt):
        messages.append({'role': "user", "content": prompt})

        completion = client.chat.completions.create(
            model = "openai/gpt-oss-20b",
            messages = SystemChatBot + messages,
            max_tokens = 2048,
            temperature = 0.7,
            top_p = 1,
            stream = True,
            stop = None
        )
        Answer = ""

        for chunk in completion:
            if chunk.choices[0].delta.content:
                Answer += chunk.choices[0].delta.content

        Answer = Answer.replace("</s>" ,"")
        messages.append({"role": "assistant", "content": Answer})
        return Answer 
    Topic: str = Topic.replace("Content", "")
    ContentByAI = ContentWriterAI(Topic)

    with open(rf"Data\{Topic.lower().replace(' ','')}.txt", "w", encoding="utf-8") as file:
        file.write(ContentByAI)
        file.close()
    OpenNotepad(rf"Data\{Topic.lower().replace(' ','')}.txt")
    return True

def youtube_search(topic):
    webbrowser.open(f"https://www.youtube.com/results?search_query={topic}")
    return True

def play_on_youtube(topic):
    pywhatkit.playonyt(topic)
    return True

def open_app(app):
    try:
        # Try opening the installed app
        appopen(app, match_closest=True, output=True, throw_error=True)
        return True

    except:
        # Fallback search
        query = f"{app} official site"

        try:
            with DDGS() as ddgs:
                results = ddgs.text(query, max_results=1)

                for r in results:      # r is a dict item
                    url = r.get("href")
                    if url:
                        webbrowser.open(url)
                        return True

            print("❌ No website found.")

        except Exception as e:
            print("❌ Error during search:", e)

        return True


def close_app(app):
    try:
        close(app, match_closest=True, output=True, throw_error=True)
        return True
    except:
        return False

def system(command):
    actions = {
        "mute": lambda: keyboard.press_and_release("volume mute"),
        "unmute": lambda: keyboard.press_and_release("volume mute"),
        "volume up": lambda: keyboard.press_and_release("volume up"),
        "volume down": lambda: keyboard.press_and_release("volume down"),
        "shutdown": lambda: os.system("shutdown /s /t 0"),
        "restart": lambda: os.system("shutdown /r /t 0"),
        "lock": lambda: os.system("rundll32.exe user32.dll,LockWorkStation"),
        "sleep": lambda: os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
    }
    
    action = actions.get(command)
    if action:
        action()
    return True


async def translate_and_execute(commands):
    tasks = []
    for command in commands:
        if command.startswith("open"):
            tasks.append(asyncio.to_thread(open_app, command.replace("open", "").strip()))
        elif command.startswith("close"):
            tasks.append(asyncio.to_thread(close_app, command.replace("close", "").strip()))
        elif command.startswith("play"):
            tasks.append(asyncio.to_thread(play_on_youtube, command.replace("play", "").strip()))
        elif command.startswith("content"):
            tasks.append(asyncio.to_thread(Content, command.replace("content", "").strip()))
        elif command.startswith("google search"):
            tasks.append(asyncio.to_thread(google_search, command.replace("google search", "").strip()))
        elif command.startswith("youtube search"):
            tasks.append(asyncio.to_thread(youtube_search, command.replace("youtube search", "").strip()))
        elif command.startswith("system"):
            tasks.append(asyncio.to_thread(system, command.replace("system", "").strip()))
    
    results = await asyncio.gather(*tasks)
    return results

async def automation(commands):
    await translate_and_execute(commands)
    return True

if __name__ == "__main__":
    commands = ["open notepad", "content write a love letter","play never gonna give you up", "google search how to make a cake", "youtube search how to make a cake", "open facebook"]
    # commands = ["system lock"]
    # commands = ["content write a love letter"]
    asyncio.run(automation(commands))
