import logging
import os
from dotenv import load_dotenv
from settings.llm_aws_settings import llm_image

# Load environment variables from .env file
load_dotenv()

OPENAI_MODEL_QA = os.getenv("OPENAI_MODEL_QA")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("image_processor.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ImageProcessor:
    def __init__(self):
        logger.info("Initializing ImageProcessor")
        self.llm_image = llm_image
        logger.debug("LLM initialized with model: %s", OPENAI_MODEL_QA)

    @staticmethod
    def create_image_prompt(image_urls, prompt: str) -> list:
        logger.debug("Creating image prompt with multiple URLs")
        
        # Start with a single content item for text
        content_list = [{"type": "text", "text": prompt}]

        # Append each image as a separate item
        for url in image_urls:
            content_list.append({
                "type": "image_url",
                "image_url": {"url": url}
            })
        
        return [
            {
                "role": "user",
                "content": content_list
            }
        ]
    def process_image_stream(self, image_urls, prompt: str) -> None:
        logger.info("Starting image processing for URLs: %s", image_urls)
        try:
            messages = self.create_image_prompt(image_urls, prompt)
            logger.debug("Created messages for streaming with multiple images")

            image_response=""
            for chunk in self.llm_image.stream(messages):
                if chunk.content:
                    print(chunk.content, end="", flush=True)
                    image_response = image_response + chunk.content   
            logger.info("Image processing completed successfully for all images")
            return image_response
            
        except Exception as e:
            error_msg = f"Error processing image(s): {str(e)}"
            logger.error(error_msg)
            print(error_msg)


class ImageProcessingApp:
    def __init__(self):
        logger.info("Initializing ImageProcessingApp")
        self.processor = ImageProcessor()

    def run(self, image_urls, prompt: str) -> None:
        logger.info("Running image processing application for URLs: %s", image_urls)
        image_data = self.processor.process_image_stream(image_urls, prompt)
        return image_data


