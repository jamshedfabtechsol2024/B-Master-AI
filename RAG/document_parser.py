import os 
import requests
import boto3
from docx import Document
from settings.llm_aws_settings import s3_client
from dotenv import load_dotenv
load_dotenv()

class DocumentParser:
    def __init__(self, upstage_api_key, upstage_api_url, bucket_name):
        self.api_key = upstage_api_key
        self.url = upstage_api_url
        self.headers = {"Authorization": f"Bearer {self.api_key}"}

    def get_pdf_from_s3(self, file_key, bucket_name):
        """Retrieve PDF file bytes from S3."""
        try:
            response = s3_client.get_object(Bucket=bucket_name, Key=file_key)
            return response["Body"].read()
        except Exception as e:
            print(f"Error retrieving PDF from S3: {e}")
            return None

    def process_pdf_with_ocr(self, file_bytes):
        """Send PDF file to OCR API for processing."""
        try:
            files = {"document": ("file.pdf", file_bytes, "application/pdf")}
            response = requests.post(self.url, headers=self.headers, files=files)
            response.raise_for_status()  # Raise an exception for HTTP errors
            return response.json().get("text", "")
        except requests.exceptions.RequestException as e:
            print(f"Error processing PDF with OCR API: {e}")
            return None

    def extract_text_from_docx(self, filename):
        try:
            doc = Document(filename)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text
        except Exception as e:
            return f"Error: {str(e)}"
    
    def extract_text_from_txt(self, filename):
        try:
            with open(filename, "r", encoding="utf-8") as file:
                text = file.read()
            return text
        except Exception as e:
            return f"Error: {str(e)}"