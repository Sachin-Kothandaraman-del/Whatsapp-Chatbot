import os

# === Configurations ===
FOLDER_PATH = "./"

AUDIO_DIR = os.path.join(os.getcwd(), "audios")
IMAGE_DIR = os.path.join(os.getcwd(), "images")
SOCKET_PORT = 5050

PDF_PATH = "Card-Games.pdf"  # Adjust to your PDF path
KNOWLEDGE_BASE_FILE = "knowledge_base.json"
EMBEDDINGS_FILE = "embeddings.pkl"
CACHE_DB = "cache.db"
STATES_FILE = "user_states.json"
TIMESTAMP_FILE = ".faq_mtime"

# === API KEYS ===
# IMPORTANT: Replace with your actual API keys
# For production, use environment variables instead:
# GROQ_API_KEY = os.getenv("GROQ_API_KEY")
# DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")

GROQ_API_KEY = "your_groq_api_key_here"  # Get from https://console.groq.com/
DEEPGRAM_API_KEY = "your_deepgram_api_key_here"  # Get from https://deepgram.com/

# Embedding file path
EMBEDDING_FILE = os.path.join(FOLDER_PATH, "embeddings.pkl")


