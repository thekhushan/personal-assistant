from googlesearch import search
from groq import Groq
from json import load, dump
import datetime
from dotenv import dotenv_values
import requests
from bs4 import BeautifulSoup
import os

# --- Configuration ---


# --- Load environment variables ---
env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIKey")

if not GroqAPIKey:
    raise ValueError("GroqAPIKey not found in .env file. Please ensure it's set.")
client = Groq(api_key=GroqAPIKey)

# --- System Prompt ---
System = f"""Hello, I am {Username}. You are a very accurate and advanced AI chatbot named {Assistantname} which has real-time up-to-date information from the internet.
You will be provided with recent search results relevant to the user's query.
Use the provided search results and real-time information (like date/time) when relevant to answer the user's query.
*** Provide Answers In a Professional Way, make sure to add full stops, commas, question marks, and use proper grammar. ***
*** Answer the query directly and concisely. Do not say “Here are the websites I found” — give the exact answer instead. ***"""

SystemMessage = [{"role": "system", "content": System}]

# --- Ensure Chat Log Directory Exists ---
os.makedirs(CHAT_LOG_DIR, exist_ok=True)

# --- Load/Initialize Chat History ---
try:
    with open(CHAT_LOG_FILE, "r") as f:
        messages_history = load(f)
except (FileNotFoundError, ValueError):
    messages_history = []
    with open(CHAT_LOG_FILE, "w") as f:
        dump(messages_history, f, indent=4)

# --- Helper Functions ---
def GoogleSearch(query):
    try:
        results = list(search(query, advanced=True, num_results=3))  # reduced to 3
        if not results:
            return "No search results found."

        search_context = f"Search results for '{query}':\n"
        for i, result in enumerate(results):
            title = getattr(result, 'title', 'N/A')
            description = getattr(result, 'description', 'N/A')
            search_context += f"- {title}: {description}\n"
        return search_context.strip()
    except Exception as e:
        return f"An error occurred during the search for '{query}': {e}"

def AnswerModifier(Answer):
    lines = Answer.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = '\n'.join(non_empty_lines).replace("</s>", "").strip()
    return modified_answer

def Information():
    return datetime.datetime.now().strftime("Time: %Y-%m-%d %H:%M:%S")

# --- Main Function ---
def RealtimeSearchEngine(prompt):
    global messages_history

    time_info = Information()
    search_results = GoogleSearch(prompt)

    api_messages = SystemMessage[:]
    api_messages.extend(messages_history[-6:])  # Keep last 6 messages only
    context_content = f"{time_info}\n\n{search_results}"
    api_messages.append({"role": "system", "content": context_content})
    api_messages.append({"role": "user", "content": prompt})

    try:
        completion = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=api_messages,
            max_tokens=2048,
            temperature=0.7,
            top_p=1,
            stream=True,
            stop=None
        )

        Answer = ""
        print(f"\n{Assistantname}: ", end="")
        for chunk in completion:
            if chunk.choices[0].delta.content:
                content_piece = chunk.choices[0].delta.content
                Answer += content_piece
                print(content_piece, end="", flush=True)
        print()

    except Exception as e:
        print(f"\n!!! Groq API Error: {e} !!!")
        return "Sorry, I encountered an error trying to generate a response."

    CleanedAnswer = AnswerModifier(Answer)
    messages_history.append({"role": "user", "content": prompt})
    messages_history.append({"role": "assistant", "content": CleanedAnswer})

    try:
        with open(CHAT_LOG_FILE, "w") as f:
            dump(messages_history, f, indent=4)
    except Exception as e:
        print(f"!!! Error saving chat log: {e} !!!")

    return CleanedAnswer

# --- Main Execution Loop ---
if __name__ == "__main__":
    print(f"Starting chat with {Assistantname}. Type 'quit' or 'exit' to end.")
    while True:
        prompt = input(f'{Username}: ')
        if prompt.lower() in ['quit', 'exit']:
            print(f"{Assistantname}: Goodbye!")
            break
        if not prompt.strip():
            print(f"{Assistantname}: Please enter a query.")
            continue
        RealtimeSearchEngine(prompt)
