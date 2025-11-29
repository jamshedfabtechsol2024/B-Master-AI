import logging
from datetime import datetime

from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database setup
Base = declarative_base()
class Contact(Base):
    __tablename__ = 'contacts'
    
    id = Column(String(36), primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    description = Column(String(500))
    role = Column(String(100))
    address = Column(String(500))
    date_added = Column(DateTime, default=datetime.utcnow)
    last_interaction = Column(DateTime, default=datetime.utcnow)

class ContactInfo:
    def __init__(self, db_url: str):
        """Initialize database connection"""
        self.engine = create_engine(db_url)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def get_contact_info(self, username: str) -> dict:
        """Query contact information from database"""
        session = self.Session()
        try:
            username = username.replace('@', '').strip()
            if not username:
                return {"status": "error", "message": "Invalid query: Username cannot be empty"}

            logger.info(f"Searching for contacts matching username: {username}")
            contacts = session.query(Contact).filter(
                Contact.name.ilike(f"%{username}%")
            ).all()

            if not contacts:
                return {
                    "status": "error",
                    "message": f"No contact found for {username}",
                    "results": []
                }

            results = [{
                "name": contact.name,
                "email": contact.email,
                "role": contact.role,
                "description": contact.description,
                "address": contact.address,
                "last_interaction": contact.last_interaction.isoformat() if contact.last_interaction else None,
                "date_added": contact.date_added.isoformat() if contact.date_added else None
            } for contact in contacts]
            
            return {
                "status": "success",
                "message": f"Found {len(results)} match(es) for {username}",
                "results": results
            }

        except Exception as e:
            logger.error(f"Database query error: {str(e)}")
            return {
                "status": "error",
                "message": f"Database error: {str(e)}",
                "error_details": {"type": type(e).__name__, "description": str(e)}
            }
        finally:
            session.close()
