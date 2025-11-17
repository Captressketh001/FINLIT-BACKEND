from fastapi import FastAPI, Request
from langchain.chat_models import init_chat_model
from langchain.prompts import ChatPromptTemplate
import re, random, requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
ULTRAMSG_INSTANCE_ID = os.getenv("ULTRAMSG_INSTANCE_ID")
ULTRAMSG_TOKEN = os.getenv("ULTRAMSG_TOKEN")
os.environ["LANGCHAIN_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

app = FastAPI()

# Initialize LangChain chat model
chat = init_chat_model("gpt-4o-mini", model_provider="openai")

# Simple financial tips database
FINANCIAL_TIPS = [
    "Tip: Always save at least 10% of your income.",
    "Tip: Any investment promising 40% weekly return is a scam.",
    "Tip: Loan sharks may trap you with high interest. Use trusted banks.",
]

# Scam detection regex patterns
SCAM_PATTERNS = [r"40% weekly", r"double your money", r"pay once.*earn forever"]

def check_scam(text: str) -> str:
    for pattern in SCAM_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return "This looks like a scam. Be careful!"
    return None

def send_whatsapp_message(to: str, message: str):
    """
    Sends a WhatsApp message via UltraMsg API using JSON payload
    """
    url = f"https://api.ultramsg.com/{ULTRAMSG_INSTANCE_ID}/messages/chat"
    payload = {
        "token": ULTRAMSG_TOKEN,
        "to": to,
        "body": message
    }
    headers = {"Content-Type": "application/json"}

    # Use JSON payload
    response = requests.post(url, json=payload, headers=headers)

    # Print for debugging
    print(response.status_code, response.text)
    return response.text

@app.post("/whatsapp")

async def whatsapp_webhook(request: Request):
    """
    Receives messages from WhatsApp webhook and replies
    """
    try:
        data = await request.json()
    except Exception:
        data = await request.form()
    print(data, 'data')
    msg_data = data.get("data", {})
    user_message = msg_data.get("body", "")
    print(user_message, 'user_message')
    sender = msg_data.get("from", "")
    print(sender, 'sender')

    # Scam check first
    scam_alert = check_scam(user_message)
    if scam_alert:
        reply = scam_alert
    elif "tip" in user_message.lower():
        reply = random.choice(FINANCIAL_TIPS)
    else:
        # Use AI for explanation
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a friendly financial teacher for Nigerians. "
                       "Explain money and finance concepts simply in English. "
                       "Give clear examples, practical tips, and easy steps that a regular Nigerian can follow."),
            ("user", user_message)
        ])
        response = chat.invoke(prompt.format_messages())
        reply = response.content

    # Send response to WhatsApp using JSON
    send_whatsapp_message(sender, reply)

    return {"status": "ok", "reply": reply}
