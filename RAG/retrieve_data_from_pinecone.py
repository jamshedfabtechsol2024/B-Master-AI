import logging
from pinecone import Pinecone
from typing import List, Optional, Dict
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Load environment variables
load_dotenv()

logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)

class EmbeddingGenerator:
    def __init__(self, model_name: str):
        self.embedding_model = model_name
        self.embedding_generator = OpenAIEmbeddings(model=self.embedding_model)  # Initialize once


    def split_text(self, data):
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            is_separator_regex=False,
        )
        texts = text_splitter.create_documents([data])
        return [text.page_content for text in texts]
    
    def generate_embedding(self, text: str):
        """Generates an embedding for the given text using OpenAI embeddings."""
        try:
            return self.embedding_generator.embed_query(text)
        except Exception as e:
            self.logger.error(f"Embedding generation error: {e}")
            return None

    def generate_embeddings_for_pdf(self, chunks: List[str]):
        """Generates embeddings for a list of texts."""
        embeddings = []
        for i, chunk in enumerate(chunks):
            try:
                embedding = self.generate_embedding(chunk)
                embeddings.append(embedding)
            except Exception as e:
                print(f"Error generating embedding for chunk {i}: {e}")

        return embeddings


class PineconeRetriever:
    def __init__(self, api_key: str, index_name: str):
        """Initializes the PineconeRetriever with API key and index name."""
        self.pinecone_api = api_key
        self.index_name = index_name
        self.pc = Pinecone(api_key=self.pinecone_api)
        self.index = self.pc.Index(host=self.index_name)
    
    def store_chunks(self, embeddings, chunks, id_name: str, pdf_id: str, namespace: str = "default"):
        """Store PDF chunks into Pinecone."""
        records = []
        for i, (embedding, chunk) in enumerate(zip(embeddings, chunks)):
            records.append({
                "id": f"{id_name}-{pdf_id}-chunk-{i}",  # Unique ID for each chunk
                "values": embedding,
                "metadata": {"text": chunk, "pdf_id": pdf_id}
            })
        # Upsert the records into Pinecone
        self.index.upsert(vectors=records, namespace=namespace)

    def store_assistant_pdf_chunks(self, embeddings, chunks, pdf_id: str, assistant_name: str = "default"):
        """Store PDF chunks into Pinecone."""
        records = []
        for i, (embedding, chunk) in enumerate(zip(embeddings, chunks)):
            records.append({
                "id": f"{assistant_name}-pdf-{pdf_id}-chunk-{i}",  # Unique ID for each chunk
                "values": embedding,
                "metadata": {"text": chunk, "pdf_id": pdf_id}
            })
        # Upsert the records into Pinecone
        self.index.upsert(vectors=records, namespace=assistant_name)    

    def store_assistant_note_chunks(self, embeddings, chunks, note_id: str, assistant_name: str = "default"):
        """Store PDF chunks into Pinecone."""
        records = []
        for i, (embedding, chunk) in enumerate(zip(embeddings, chunks)):
            records.append({
                "id": f"{assistant_name}-note-{note_id}-chunk-{i}",  # Unique ID for each chunk
                "values": embedding,
                "metadata": {"text": chunk, "note_id": note_id}
            })
        # Upsert the records into Pinecone
        self.index.upsert(vectors=records, namespace=assistant_name)     

    def retrieve_text_from_pinecone(self, query_embedding: list , namespace: str, top_k: int = 2) -> Optional[Dict]:
        """Queries Pinecone for relevant text using the embedding."""
        try:
            query_results = self.index.query(
                namespace=namespace,
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True
            )
            return query_results
        except Exception as e:
            logger.error(f"Error in Pinecone query: {e}")
            return None
    
    def delete_data_from_pinecone(self, namespace: str, pdf_id: str):
        """Deletes data from Pinecone by `pdf_id`."""
        try:
            results = self.index.query(
                vector=[0] * 3072,  # Ensure correct vector dimension
                filter={"pdf_id": {"$eq": pdf_id}},
                namespace=namespace,
                top_k=10000
            )
            if results.matches:
                ids_to_delete = [match.id for match in results.matches]
                self.index.delete(ids=ids_to_delete, namespace=namespace)
        except Exception as e:
            logger.error(f"Error in Pinecone deletion: {e}")

    def delete_namesapce(self, namespace: str):
        try:
            self.index.delete(delete_all=True, namespace=namespace)    
        except Exception as e:
            logger.error(f"Error in Pinecone deletion: {e}")

    def retrieve_all_namespace(self):
        return self.index.describe_index_stats()              

        
    
        
        