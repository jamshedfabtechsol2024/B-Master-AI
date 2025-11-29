import os
import logging
from dotenv import load_dotenv

from openai import OpenAI

# Load environment variables from .env file
load_dotenv()

# Get OpenAI API key from environment variable
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_API_IMAGE_MODEL = os.getenv("OPENAI_API_IMAGE_MODEL")
OPENAI_API_IMAGE_SIZE = os.getenv("OPENAI_API_IMAGE_SIZE")
OPENAI_API_IMAGE_QUALITY = os.getenv("OPENAI_API_IMAGE_QUALITY")
OPENAI_API_IMAGE_QUANTITY = int(os.getenv("OPENAI_API_IMAGE_QUANTITY"))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('image_generator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ImageGenerator:
    """
    A class to generate images using OpenAI's DALL·E model.
    """
    def __init__(self):
        """
        Initializes the OpenAI client.
        """
        self.client = OpenAI(api_key=OPENAI_API_KEY)

    def generate_image(self, prompt: str) -> list:
        logger.info("Generating image for prompt: %s", prompt)
        
        response = self.client.images.generate(
            model=OPENAI_API_IMAGE_MODEL,
            prompt=prompt,
            size=OPENAI_API_IMAGE_SIZE,
            quality=OPENAI_API_IMAGE_QUALITY,
            n=OPENAI_API_IMAGE_QUANTITY,
        )
        
        image_urls = [image.url for image in response.data]
        
        logger.info("Generated %d image(s)", len(image_urls))
        
        return image_urls


if __name__ == "__main__":
    generator = ImageGenerator()
    image_urls = generator.generate_image("a men write coding in LCD. It hear is black and it wear the clases.His mouth a little fat?")
    
    for url in image_urls:
        print(url)