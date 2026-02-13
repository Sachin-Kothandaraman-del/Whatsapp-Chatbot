import base64
import mimetypes
from PIL import Image
import requests
from pathlib import Path
from deepgram import DeepgramClient
import logging
from config import *

# Setup logging
logger = logging.getLogger(__name__)

# Deepgram client setup (v5 SDK: uses api_key= or DEEPGRAM_API_KEY env var)
deepgram_client = DeepgramClient(api_key=DEEPGRAM_API_KEY)


async def transcribe_audio_files(audio_dir: str, audio_file: str = None) -> dict:
    transcriptions = {}
    try:
        audio_dir_path = Path(audio_dir)
        if audio_file:
            audio_files = [Path(audio_file)] if os.path.exists(audio_file) else []
        else:
            audio_files = list(audio_dir_path.glob("*.ogg")) + list(audio_dir_path.glob("*.mp3"))
        
        if not audio_files:
            logger.info(f"No audio files found in {audio_dir} or specified file {audio_file}")
            return transcriptions

        for af in audio_files:
            try:
                logger.info(f"Transcribing {af}...")
                with open(af, "rb") as f:
                    buffer_data = f.read()
                response = deepgram_client.listen.v1.media.transcribe_file(
                    request=buffer_data,
                    model="nova-2",
                    smart_format=True,
                    language="hi",
                    punctuate=True,
                )
                transcript = response.results.channels[0].alternatives[0].transcript
                transcriptions[str(af)] = transcript
                logger.info(f"Transcription: {transcript}")
            except Exception as e:
                logger.error(f"Error transcribing {af}: {str(e)}")
    except Exception as e:
        logger.error(f"Error processing audio files: {str(e)}")
    return transcriptions


def process_image_with_ocr(cropped_path):
    try:
        if not cropped_path:
            return None

        with open(cropped_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
            mimetypes_type, _ = mimetypes.guess_type(cropped_path)
            data_url = f"data:{mimetypes_type};base64,{encoded_string}"

        response = requests.post(
            OCR_URL,
            json={"imageurl": data_url},
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        data = response.json()

        return {
            "amount": data.get("amount", "Not found"),
            "transaction_id": data.get("transaction_id"),
            "upi_ref": data.get("upi_ref")
        }

    except Exception as e:
        logger.error(f"Error processing image with OCR API: {e}")
        return None