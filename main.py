from Backend.Model import FirstLayerDMM
from Backend.RealtimeSearchEngine import RealtimeSearchEngine
from Backend.Automation import automation
from Backend.SpeechToText import SpeechRecognition
from Backend.Chatbot import Chatbot
from Backend.TextToSpeech import TTS
from dotenv import dotenv_values
from asyncio import run
from time import sleep
import json
import os
import asyncio
from random import randint
from PIL import Image
import requests
import threading
from io import BytesIO

# Image generation code
API_URL = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0"

# Load Hugging Face token from .env (do NOT keep tokens hard-coded in source)
env_tokens = dotenv_values('.env')
HF_TOKEN = env_tokens.get('HuggingFaceAPIKey') or os.environ.get('HuggingFaceAPIKey')

if HF_TOKEN:
    headers = {"Authorization": f"Bearer {HF_TOKEN}", "Accept": "image/jpeg"}
else:
    # Keep header without Authorization to make the problem obvious if used without a token
    headers = {"Accept": "image/jpeg"}
    print("[WARNING] HuggingFaceAPIKey not found in .env or environment. Add HuggingFaceAPIKey to .env to enable image generation.")

def open_images(prompt):
    folder_path = r"Data"
    prompt = prompt.replace(" ", "_")

    files = [f"{prompt}{i}.jpg" for i in range(1, 5)]

    for jpg_file in files:
        image_path = os.path.join(folder_path, jpg_file)
        try:
            img = Image.open(image_path)
            print(f"Opening image: {image_path}")
            img.show()
            sleep(1)
        except Exception as e:
            print(f"Could not open image: {image_path}. Error: {e}")


async def query(payload):
    response = await asyncio.to_thread(
        requests.post,
        API_URL,
        headers=headers,
        json=payload
    )
    return response.content

async def generate_images(prompt: str):
    os.makedirs("Data", exist_ok=True)
    tasks = []

    for _ in range(4):
        seed = randint(1, 999999)
        payload = {
            "inputs": f"{prompt}, ultra detailed, 4k, seed={seed}",
            "parameters": {},
            "options": {"use_cache": False}
        }
        tasks.append(asyncio.create_task(query(payload)))

    image_bytes_list = await asyncio.gather(*tasks)

    for i, img_bytes in enumerate(image_bytes_list):
        filename = f"Data/{prompt.replace(' ', '_')}{i+1}.jpg"

        # Validate bytes
        try:
            Image.open(BytesIO(img_bytes))
        except:
            print(f"❌ NON-image data for image {i+1}:")
            print(img_bytes[:200])
            continue

        with open(filename, "wb") as f:
            f.write(img_bytes)

        print(f"✅ Saved: {filename}")

def GenerateImages(prompt: str):
    if not HF_TOKEN:
        print("❌ Cannot generate images: HuggingFaceAPIKey is missing. Please add your Hugging Face token to `.env` as `HuggingFaceAPIKey = <token>` and try again.")
        return

    asyncio.run(generate_images(prompt))
    open_images(prompt)

# Main code continues...
env_vars = dotenv_values(".env")
Username = env_vars.get("Username")
Assistantname = env_vars['Assistantname']
subprocesses = []
Functions = ["open", "close", "play", "system", "content", "google search", "youtube search"]

def ReadChatLogJson():
    with open(r'Data\ChatLog.json', 'r', encoding='utf-8') as file:
        chatlog_data = json.load(file)
    return chatlog_data

def ChatLogIntegration():
    json_data = ReadChatLogJson()
    formatted_chatlog = ""
    for entry in json_data:
        if entry["role"] == "user":
            formatted_chatlog += f":User  {entry['content']}\n"
        elif entry["role"] == "assistant":
            formatted_chatlog += f"Assistant: {entry['content']}\n"
    return formatted_chatlog.replace("User ", Username + " ").replace("Assistant", Assistantname + " ")

def MainExecution():
    TaskExecution = False
    ImageExecution = False
    ImageGenerationQuery = ""

    Query = SpeechRecognition()
    Decision = FirstLayerDMM(Query)

    print(f"Decision: {Decision}\n")

    G = any([i for i in Decision if i.startswith("general")]) 
    R = any([i for i in Decision if i.startswith("realtime")])

    Merged_query = " and ".join(
        [" ".join(i.split()[1:]) for i in Decision if i.startswith('general') or i.startswith('realtime')]
    )

    for queries in Decision:
        if "generate " in queries:
            ImageGenerationQuery = str(queries)
            ImageExecution = True
    
    for queries in Decision:
        if not TaskExecution:
            if any(queries.startswith(func) for func in Functions):
                run(automation(list(Decision)))
                TaskExecution = True

    if ImageExecution:
        # Directly call the GenerateImages function instead of subprocess
        print("Generating Images...")
        GenerateImages(prompt=ImageGenerationQuery.replace("generate ", "").strip())

    if G and R or R:
        Answer = RealtimeSearchEngine(Merged_query)
        TTS(Answer)
        return True
    else:
        for Queries in Decision:
            if "general" in Queries:
                QueryFinal = Query.replace("general ", "")
                Answer = Chatbot(QueryFinal)
                TTS(Answer)
                return True
            elif "realtime" in Queries:
                QueryFinal = Query.replace("realtime ", "")
                Answer = RealtimeSearchEngine(QueryFinal)
                TTS(Answer)
                return True
            elif "exit" in Queries:
                QueryFinal = "Okay, Bye!"
                Answer = Chatbot(QueryFinal)
                TTS(Answer)
                os._exit(1)

def FirstThread():
    while True:
        MainExecution()

def SecondThread():
    while True:
        sleep(1)

if __name__ == "__main__":
    thread1 = threading.Thread(target=FirstThread, daemon=True)
    thread1.start()
    SecondThread()
