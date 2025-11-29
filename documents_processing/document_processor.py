from langchain_community.document_loaders import PyMuPDFLoader, TextLoader, Docx2txtLoader
import requests
import tempfile
import os
from typing import List, Dict

class DocumentLoader:
    def __init__(self):
        self.supported_extensions = {
            'pdf': self._load_pdf,
            'txt': self._load_txt,
            'doc': self._load_doc,
            'docx': self._load_doc
        }

    def load_document(self, url: str) -> List[Dict]:
        """
        Load document from URL based on file extension
        """
        file_extension = url.split('.')[-1].lower()
        
        if file_extension not in self.supported_extensions:
            raise ValueError(f"Unsupported file extension: {file_extension}")
            
        return self.supported_extensions[file_extension](url)

    def _load_pdf(self, url: str) -> List[Dict]:
        """
        Load PDF document directly from URL
        """
        try:
            loader = PyMuPDFLoader(url)
            return loader.load()
        except Exception as e:
            raise Exception(f"Error loading PDF: {str(e)}")

    def _load_txt(self, url: str) -> List[Dict]:
        """
        Load TXT document from URL
        """
        try:
            response = requests.get(url)
            with tempfile.NamedTemporaryFile(delete=False, suffix='.txt') as temp_file:
                temp_file.write(response.content)
                temp_path = temp_file.name
            
            try:
                loader = TextLoader(temp_path)
                return loader.load()
            finally:
                os.remove(temp_path)
        except Exception as e:
            raise Exception(f"Error loading TXT: {str(e)}")

    def _load_doc(self, url: str) -> List[Dict]:
        """
        Load DOC/DOCX document from URL
        """
        try:
            response = requests.get(url)
            extension = url.split('.')[-1].lower()
            with tempfile.NamedTemporaryFile(delete=False, suffix=f'.{extension}') as temp_file:
                temp_file.write(response.content)
                temp_path = temp_file.name
            
            try:
                loader = Docx2txtLoader(temp_path)
                return loader.load()
            finally:
                os.remove(temp_path)
        except Exception as e:
            raise Exception(f"Error loading DOC/DOCX: {str(e)}")

    def process_documents(self, documents: List[Dict]) -> None:
        """
        Process and print document content
        """
        for idx, doc in enumerate(documents, 1):
            print(f"\nDocument {idx}:")
            print("-" * 50)
            print(f"Content: {doc.page_content}")
            print(f"Metadata: {doc.metadata}")
            print("-" * 50)


# # Usage example
# if __name__ == "__main__":
#     # Initialize the document loader
#     doc_loader = DocumentLoader()

#     # Example URLs
#     urls = [
#         "https://bmaster-storage.s3.amazonaws.com/Resume.pdf",
#         "https://bmaster-storage.s3.amazonaws.com/tax_advisor_apis.txt",
#         "https://bmaster-storage.s3.amazonaws.com/The%203%25%20Tax%20Truth.docx"
#     ]

#     # Process each URL
#     for url in urls:
#         try:
#             print(f"\nProcessing file: {url}")
#             documents = doc_loader.load_document(url)
#             doc_loader.process_documents(documents)
#         except Exception as e:
#             print(f"Error processing {url}: {str(e)}")