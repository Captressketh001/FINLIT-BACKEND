import os
from pyngrok import ngrok
from dotenv import load_dotenv
import uvicorn

# Load environment variables from .env
load_dotenv()

# Get ngrok auth token from env
NGROK_AUTH_TOKEN = os.getenv("NGROK_AUTHTOKEN")
if not NGROK_AUTH_TOKEN:
    raise ValueError("NGROK_AUTH_TOKEN not found in environment variables")
ngrok.set_auth_token(NGROK_AUTH_TOKEN)

# Get Uvicorn port from env or default to 8000
PORT = int(os.getenv("PORT", 8000))

# Open ngrok tunnel on the same port
public_url = ngrok.connect(PORT)
print(f"Ngrok tunnel URL: {public_url}")

# Optional: you can also print a message to let users know
print(f"FastAPI app will be accessible via {public_url}")

# Start the FastAPI app
uvicorn.run("main:app", host="0.0.0.0", port=PORT)
