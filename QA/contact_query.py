import os
import json
import logging
from dotenv import load_dotenv
from QA.db import ContactInfo


# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

db_url = os.getenv("DB_URL")


class ContactQueryHandler:
    """Class to handle contact-specific queries."""

    def __init__(self, db_url: str):
        self.db_url = db_url

    def handle_contact_query(self, contact_name: str) -> str:
        """Handle contact-specific queries."""
        try:
            contact = ContactInfo(self.db_url)
            result = contact.get_contact_info(contact_name)
            return json.dumps(result, indent=2)
        except Exception as e:
            logger.error(f"Contact query error: {str(e)}")
            return json.dumps({
                "status": "error",
                "message": "Failed to retrieve contact information",
                "error_details": str(e)
            })
