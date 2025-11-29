import os
import logging
from deepgram import (
    DeepgramClient,
    PrerecordedOptions,
)
from dotenv import load_dotenv
# Load environment variables from .env file
load_dotenv()
# Get Deepgram API key from environment variable
DEEPGRAM_API_KEY,DEEPGRAM_MODEL = os.getenv("DEEPGRAM_API_KEY"),os.getenv("DEEPGRAM_MODEL")
# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
class DeepgramTranscriber:
    def __init__(self):
        # Initialize Deepgram client
        self.deepgram = DeepgramClient(DEEPGRAM_API_KEY)
        self.DEEPGRAM_MODEL=DEEPGRAM_MODEL
    def transcribe_file(self, file_path):
        try:
            AUDIO_URL = {
            "url": file_path
            }
            options = PrerecordedOptions(
                model=self.DEEPGRAM_MODEL,
                language="en",
            )

            response = self.deepgram.listen.prerecorded.v("1").transcribe_url(AUDIO_URL, options)
            transcript = response.results.channels[0].alternatives[0].transcript
            return transcript
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            raise