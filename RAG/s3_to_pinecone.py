import os
from RAG.document_parser import DocumentParser
from RAG.retrieve_data_from_pinecone import EmbeddingGenerator, PineconeRetriever
from dotenv import load_dotenv

class S3ToPineconePipeline:
    def __init__(self):
        load_dotenv()
        
        self.upstage_api_key = os.getenv("UPSTAGE_API_KEY")
        self.upstage_api_url = os.getenv("UPSTAGE_API_URL")
        self.aws_bucket_name = os.getenv("AWS_BUCKET_NAME")
        self.aws_access_key_id = os.getenv("AWS_ACCESS_KEY_ID")
        self.aws_secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY")
        self.region_name = os.getenv("RIGION_NAME")
        self.embedding_model = os.getenv("EMBEDDING_MODEL")
        self.pinecone_api = os.getenv("PINECONE_API")
        self.pinecone_index_name = os.getenv("PINECONE_INDEX_NAME")
        
        self.dp = DocumentParser(self.upstage_api_key, self.upstage_api_url, self.aws_bucket_name)
        self.eg = EmbeddingGenerator(self.embedding_model)
        self.retriever = PineconeRetriever(self.pinecone_api, self.pinecone_index_name)
    
    def process_and_store(self, file_name: str, pdf_id: str, assistant_name: str):
        # Retrieve file from S3
        file_bytes = self.dp.get_pdf_from_s3(file_name, self.aws_bucket_name)
        
        # Process PDF using OCR
        data = self.dp.process_pdf_with_ocr(file_bytes)
        word_count = len(data.split())
        if word_count <= 2500:
            print("Skipping embedding generation as word count is less than 2500.")
            return data
        # Generate embeddings
        texts = self.eg.split_text(data)
        embeddings = self.eg.generate_embeddings_for_pdf(texts)
        
        # Store embeddings in Pinecone
        self.retriever.store_assistant_pdf_chunks(embeddings=embeddings, chunks=texts, pdf_id=pdf_id, assistant_name=assistant_name)
        
        print("Process completed successfully!")

# Usage
if __name__ == "__main__":
    pipeline = S3ToPineconePipeline()
    pipeline.process_and_store(file_name="resume.pdf", pdf_id="1", assistant_name="Huzaifa804")
