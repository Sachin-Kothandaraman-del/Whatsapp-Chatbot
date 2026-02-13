import asyncio
import os
import json
import pickle
import random
import string
import secrets
import re
import numpy as np
import requests
import spacy
import sys
from langchain_groq import ChatGroq
import logging
from pathlib import Path
from config import *

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
user_states = {}

# Load Spacy model
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS  # This is where PyInstaller unpacks bundled files
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

model_path = Path(BASE_DIR) / "en_core_web_sm"

if not model_path.exists():  # If not found, look in the EXE folder
    model_path = Path(os.path.dirname(sys.executable)) / "en_core_web_sm"

# Load the Spacy model into the nlp variable
try:
    nlp = spacy.load(model_path)
    logger.info(f"Loaded Spacy model from {model_path}")
except Exception as e:
    logger.error(f"Failed to load Spacy model: {e}")
    nlp = None

# Initialize Groq client
client = ChatGroq(
    model="llama2-70b-4096",
    temperature=0.7,
    api_key=GROQ_API_KEY
)

async def send_response(writer, chat_id, response):
    try:
        response_data = {"chatId": chat_id, "response": response}
        message = json.dumps(response_data) + '\n'
        logger.info(f"Preparing to send response: {message}")
        writer.write(message.encode('utf-8'))
        await writer.drain()
        logger.info(f"Response successfully sent for chat {chat_id}")
    except Exception as e:
        logger.error(f"Error sending response: {str(e)}")
        raise


