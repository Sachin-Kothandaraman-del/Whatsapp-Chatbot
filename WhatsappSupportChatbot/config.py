import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# === Configurations ===
# Directory where this config file lives (so paths work regardless of cwd)
_CONFIG_DIR = os.path.dirname(os.path.abspath(__file__))
FOLDER_PATH = "./"

AUDIO_DIR = os.path.join(os.getcwd(), "audios")
IMAGE_DIR = os.path.join(os.getcwd(), "images")
SOCKET_PORT = int(os.getenv("SOCKET_PORT", 5050))

# PDF and data files: resolved relative to config directory so they're found when run from any cwd
PDF_PATH = os.path.join(_CONFIG_DIR, "Card-Games.pdf")  # Put Card-Games.pdf in the WhatsappSupportChatbot folder
KNOWLEDGE_BASE_FILE = os.path.join(_CONFIG_DIR, "knowledge_base.json")
EMBEDDINGS_FILE = os.path.join(_CONFIG_DIR, "embeddings.pkl")
CACHE_DB = os.path.join(_CONFIG_DIR, "cache.db")
STATES_FILE = os.path.join(_CONFIG_DIR, "user_states.json")
TIMESTAMP_FILE = os.path.join(_CONFIG_DIR, ".faq_mtime")
FAISS_INDEX_FILE = os.path.join(_CONFIG_DIR, "faiss_index.bin")

# === API KEYS (Loaded from .env file) ===
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")

# Validate API keys
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in environment variables. Please add it to your .env file.")
if not DEEPGRAM_API_KEY:
    raise ValueError("DEEPGRAM_API_KEY not found in environment variables. Please add it to your .env file.")

# Embedding file path
EMBEDDING_FILE = os.path.join(FOLDER_PATH, "embeddings.pkl")



