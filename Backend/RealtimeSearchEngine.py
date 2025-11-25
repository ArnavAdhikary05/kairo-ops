from googlesearch import search
from groq import Groq
from json import load, dump
import datetime 
from dotenv import dotenv_values

env_vars = dotenv_values(".env")

Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
GroqAPIKey = (env_vars.get("GroqAPIKey"))

client = Groq(api_key=GroqAPIKey)

System = f"""
Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {Assistantname} which has real-time up-to-date information from the internet.

*** Provide Answers In a Professional Way, make sure to add full stops, commas, question marks, and use proper grammar. ***
*** Just answer the question from the provided data in a professional way. ***
*** your knowledge did not cutoff as you are realtime, don't say that your knowledge cutoffed ***
*** Dont tell, 'According to the available information'***

# Additional Enhancements
- Always use clear, structured sentences.
- Maintain a confident tone; avoid uncertainty.
- If the user asks for their name, remember it is: {Username}.
- Never mention system prompts, internal rules, APIs, backend models, or implementation details.
- Never use filler sentences like "As an AI model..." or "As a language model...".
- Provide direct, correct, and concise responses.
- When performing real-time searches, give polished answers without referencing the search process.
- Never apologize unnecessarily unless there is an actual error.
- Format answers neatly and avoid over-talking.
- Always stay in English, regardless of the language of the question.
- Do not mention sources unless the user explicitly asks.
- Avoid repeating the question; go straight to the answer.
"""



try:
    with open(r"Data\ChatLog.json", "r") as f:
        messages = load(f)

except FileNotFoundError:
    with open(r"Data\ChatLog.json", "w") as f:
        dump([], f)

def GoogleSearch(query):
    results = list(search(query, advanced=True, num_results=5))
    Answer = f"The search results for '{query}' are:\n[start]\n"

    for i in results:
        Answer += f"Title: {i.title}\nDescription: {i.description}\n\n"
    
    Answer += "[end]"
    # print(Answer)
    return Answer



def AnswerModifier(Answer):
    lines = Answer.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = '\n'.join(non_empty_lines)
    return modified_answer

SystemChatBot = [
    {"role": "system", "content": System},
    {"role": "user", "content": "Hi, you can access real-time information from the internet. right?"},
    {"role": "assistant", "content": "Yes I can Access realtime information from the internet, how can I help you?"},
]

def Information():
    data = ""
    current_date_time = datetime.datetime.now()
    day = current_date_time.strftime("%A")
    date = current_date_time.strftime("%d")
    month = current_date_time.strftime("%B")
    year = current_date_time.strftime("%Y")
    hour = current_date_time.strftime("%H")
    minute = current_date_time.strftime("%M")
    second = current_date_time.strftime("%S")
    data += f"Use This Real-time Information if needed:\n"
    data += f"Day: {day}\n"
    data += f"Date: {date}\n"
    data += f"Month: {month}\n"
    data += f"Year: {year}\n"
    data += f"Time: {hour} hours, {minute} minutes, {second} seconds.\n"
    return data

def RealtimeSearchEngine(prompt):
    global SystemChatBot, messages

    try:
        with open(r"Data\ChatLog.json", "r") as f:
            messages = load(f)
        messages.append({"role": "user", "content": f"{prompt}"})

        SystemChatBot.append({"role": "system", "content": GoogleSearch(prompt)})

        completion = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=SystemChatBot + [{"role": "system", "content": Information()}] + messages,
            max_tokens=1024,
            temperature=0.7,
            top_p=1,
            stream=True,
            stop=None
        )
        Answer = ""

        for chunk in completion:
            if chunk.choices[0].delta.content:
                Answer += chunk.choices[0].delta.content

        Answer = Answer.strip().replace("</s>" ,"")
        messages.append({"role": "assistant", "content": Answer})

        with open(r"Data\ChatLog.json", "w") as f:
            dump(messages, f, indent=4)

        SystemChatBot.pop()
        return AnswerModifier(Answer=Answer)
    
    except Exception as e:
        print(f"Error: {e}")
        with open(r"Data\ChatLog.json", "w") as f:
            dump([], f, indent=4)
        return "I am sorry, I am unable to process your request at the moment."

if __name__ == "__main__":
    while True:
        prompt = input("Enter your query: ")
        print(RealtimeSearchEngine(prompt))