import os
import ast
import logging
import json
import requests
from datetime import datetime
from dotenv import load_dotenv
from langchain.prompts import PromptTemplate
from settings.llm_aws_settings import llm_analyze
from QA.qa_prompt import QAPROMPT
from QA.contact_query import ContactQueryHandler
from QA.simple_qa import QAHandler
from QA.query_analyzer import QueryAnalyzer
from images_processing.image_processor import ImageProcessingApp
from images_processing.image_prompt import IMAGEPROMPT
from RAG.retrieve_data_from_pinecone import EmbeddingGenerator, PineconeRetriever
from stt_deepgram.transcriber import DeepgramTranscriber
from documents_processing.document_processor import DocumentLoader
from documents_processing.document_prompt import PDF_DOC_TXT_QA
from documents_processing.document_qa import DocumentHandler
from contact_sql_agent.sql_agent import DatabaseQueryExecutor
from resouces_agent.json_agent import BOOKING
from stt_deepgram.stt_qa import SSTTQAHandler
from Invoice_Generation.Invoice_generation import InvoiceGenerator
from mongo_resource.mongo_agent import MongoQueryExecutor

class MessageProcessor:
    def __init__(self):
        # Load environment variables
        load_dotenv()

        # Set up logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)

        # Initialize environment variables
        self.EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL")
        self.PINECONE_API = os.getenv("PINECONE_API")
        self.PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME")
        self.PINECONE_TOP_K = os.getenv("PINECONE_TOP_K")
        self.DB_URL = os.getenv("DB_URL")
        self.AWS_BUCKET_NAME = os.getenv("AWS_BUCKET_NAME")
        self.AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
        self.AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
        self.RIGION_NAME = os.getenv("RIGION_NAME")
        self.DEEPGRAM_API_KEY=os.getenv("DEEPGRAM_API_KEY")
        self.DEEPGRAM_MODEL= os.getenv("DEEPGRAM_MODEL")

    def get_user_timezone(self, ip):
        try:
            if ip != "":
                response = requests.get(f'https://ipinfo.io/{ip}/json')
                data = response.json()
                timezone = data.get('timezone', 'Timezone not found')
                return timezone
            else:
                return datetime.now()
        except Exception as e:
            return f"Error: {str(e)}"

    def analyze_query(self, user_input: str):
        query_analyzer = QueryAnalyzer(llm_analyze, QAPROMPT.query_analyzer_prompt)
        analysis = query_analyzer.analyze(user_input)
        
        if "query_type" not in analysis:
            raise ValueError("Query analysis failed: No query_type found.")
        
        self.logger.info(f"Query Type: {analysis['query_type']}")
        return analysis

    def handle_contact_query(self, contact_name: str):
        contact_query_handler = ContactQueryHandler(self.DB_URL)
        result = contact_query_handler.handle_contact_query(contact_name)
        self.logger.info(f"Contact Query Result: {result}")
        return result

    def handle_qa_query(self, user_input: str, assistant_name: str, user_name: str, 
                       chat_history: str, last_message: str, embedding_result: dict, original_template: str, 
                       date_time: str):
        qa_handler = QAHandler()
        
        response = qa_handler.handle_qa(user_input, assistant_name, user_name, 
                                      chat_history, last_message, embedding_result, original_template, 
                                      date_time)
        return response
    


    def process_message(self, user_input: str, original_template: str, assistant_name: str, 
                   user_name: str, file_path: list = [], NAMESPACE: str = "", 
                   audio_file: str = "" , resource_id: str = "", assistant_id: int = 0, invoice_template: str = ""):
        """Process user message and return response."""
        date_time = self.get_user_timezone(ip="")
        try:
            if audio_file:
                self.logger.info("Starting audio processing application")
                try:
                    # Initialize transcription
                    transcriber = DeepgramTranscriber()
                    transcript = transcriber.transcribe_file(audio_file)
                    self.logger.info(f"Transcription completed: {transcript}")
                    embedding_result = {}
                    if NAMESPACE: 
                        # Process the query similar to text
                        embedding_generator = EmbeddingGenerator(self.EMBEDDING_MODEL)
                        retriever = PineconeRetriever(api_key=self.PINECONE_API, 
                                                    index_name=self.PINECONE_INDEX_NAME)
                        
                        # Retrieve relevant context from Pinecone if namespace exists
                        all_namespaces = retriever.retrieve_all_namespace()
                        if NAMESPACE in all_namespaces["namespaces"]:
                            query_embedding = embedding_generator.generate_embedding(user_input)
                            embedding_result = retriever.retrieve_text_from_pinecone(
                                query_embedding, NAMESPACE, top_k=2)

                    chat_history = [
                        {"Human_message": "Hello", "AI_message": "Hi", "context": None},
                        {"Human_message": "What is your name?", "AI_message": "My name is Coliyupi", 
                        "context": "personal identity"},
                        {"Human_message": "What is ML?", 
                        "AI_message": "ML is a branch of AI that enables computers to learn from data.", 
                        "context": "AI"},
                    ]
                    sst_qa_handler = SSTTQAHandler()
                    response = sst_qa_handler.sst_handle_qa(transcript, assistant_name, user_name, 
                                                chat_history, embedding_result, 
                                                original_template, date_time)
                    self.logger.info("Audio processing completed successfully")
                    return response

                except Exception as e:
                    self.logger.error(f"Error processing audio: {e}")
                    raise

            elif file_path and invoice_template == "":
                # Separate URLs into image and document lists
                image_urls = []
                doc_urls = []
                image_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.webp')
                doc_extensions = ('.pdf', '.txt', '.doc', '.docx')
                
                # Process file paths if it's a list, otherwise convert to list
                urls = file_path if isinstance(file_path, list) else [file_path]
                for url in urls:
                    lower_url = url.lower()
                    if any(lower_url.endswith(ext) for ext in image_extensions):
                        image_urls.append(url)
                    elif any(lower_url.endswith(ext) for ext in doc_extensions):
                        doc_urls.append(url)

                # Initialize response variables
                image_response = None
                doc_response = None
                
                # Process images if present
                if image_urls:
                    if user_input:
                        try:
                            image_app = ImageProcessingApp()
                            qa_prompt = PromptTemplate(
                                input_variables=[
                                    "user_input", 
                                    "assistant_name", 
                                    "user_name", 
                                    "chat_history", 
                                    "original_template", 
                                    "date_time",
                                    "embedding_result"
                                ],
                                template=IMAGEPROMPT.image_prompt
                            )
                            
                            chat_history = [
                                {"Human_message": "Hello", "AI_message": "Hi", "context": None},
                                {"Human_message": "What is your name?", "AI_message": "My name is Coliyupi", 
                                "context": "personal identity"},
                                {"Human_message": "What is ML?", 
                                "AI_message": "ML is a branch of AI that enables computers to learn from data.", 
                                "context": "AI"},
                            ]

                            prompt = qa_prompt.format(
                                user_input=user_input, 
                                assistant_name=assistant_name,
                                user_name=user_name, 
                                chat_history=chat_history, 
                                original_template=original_template, 
                                date_time=date_time,
                                embedding_result={}
                            ) 
                            print(prompt)

                            image_response = image_app.run(image_urls, prompt)

                        except Exception as e:
                            image_response = f"Error processing images: {str(e)}"
                    else:
                        image_response = "No user input provided"       
                        for url in image_urls:
                            documents = doc_loader.load_document(url)
                            all_documents.extend(documents)
                        
                        file_content = "\n".join(doc.page_content for doc in all_documents) 

                # Process documents if present
                if doc_urls:
                    
                    try:
                        doc_loader = DocumentLoader()
                        all_documents = []
                        file_types = []
                        
                        for url in doc_urls:
                            file_type = url.split('.')[-1].lower()
                            file_types.append(file_type)
                            documents = doc_loader.load_document(url)
                            all_documents.extend(documents)
                        
                        file_content = "\n".join(doc.page_content for doc in all_documents)
                        
                        chat_history = [
                            {"Human_message": "Hello", "AI_message": "Hi", "context": None},
                            {"Human_message": "What is your name?", "AI_message": "My name is Coliyupi", 
                            "context": "personal identity"},
                            {"Human_message": "What is ML?", 
                            "AI_message": "ML is a branch of AI that enables computers to learn from data.", 
                            "context": "AI"},
                        ]
                        if user_input!="":
                            document_handler = DocumentHandler()
                            doc_response = document_handler.handle_qa(
                                user_input=user_input,
                                assistant_name=assistant_name,
                                user_name=user_name,
                                chat_history=chat_history,
                                embedding_result={},
                                original_template=original_template,
                                date_time=date_time,
                                file_types=file_types,
                                file_content=file_content
                            )
                        else:
                            print(file_content)
                            return "Please provide a query to process the document"    
                    except Exception as e:
                        self.logger.error(f"Error processing documents: {str(e)}")
                        doc_response = f"Error processing documents: {str(e)}"

                # Combine responses
                combined_response = ""
                if image_response:
                    combined_response += f"Image Analysis:\n{image_response}\n\n"
                if doc_response:
                    combined_response += f"Document Analysis:\n{doc_response}"
                
                return combined_response.strip() if combined_response else "No valid files to process"

            elif resource_id and not invoice_template:
                # collection_name = "ResourceData"
                executor = MongoQueryExecutor()
                result = executor.query_contact_info(user_input)
                print("\nQuery Results:")
                print(result)

            else:
                analysis = self.analyze_query(user_input)
                
                if analysis["query_type"] == "contact" or analysis["query_type"] == "Contact" or analysis["query_type"] == "Invoice":
                    if analysis["query_type"] == "contact":
                        contact_object = DatabaseQueryExecutor(assistant_id)
                        contact_info = contact_object.query_contact_info(user_input)
                        return contact_info
                    elif analysis["query_type"] == "Invoice":
                        if resource_id:
                            contact_object = DatabaseQueryExecutor(assistant_id)
                            contact_info = contact_object.query_contact_info(user_input)
                            print(contact_info)
                            
                            contact_info = json.loads(contact_info)
                            
                            embedding_result = {}
                            if NAMESPACE:
                                embedding_generator = EmbeddingGenerator(self.EMBEDDING_MODEL)
                                retriever = PineconeRetriever(
                                    api_key=self.PINECONE_API, 
                                    index_name=self.PINECONE_INDEX_NAME
                                )
                                
                                all_namespaces = retriever.retrieve_all_namespace()
                                print(all_namespaces)
                                if NAMESPACE in all_namespaces["namespaces"]:
                                    query_embedding = embedding_generator.generate_embedding(user_input)
                                    embedding_result = retriever.retrieve_text_from_pinecone(
                                        query_embedding, NAMESPACE, top_k=2)
                                   
                            image_response = None           
                            if file_path:
                                print("yes")
                                # Separate URLs into image and document lists
                                image_urls = []
                                doc_urls = []
                                image_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.webp')
                                doc_extensions = ('.pdf', '.txt', '.doc', '.docx')
                                
                                # Process file paths if it's a list, otherwise convert to list
                                urls = file_path if isinstance(file_path, list) else [file_path]
                                for url in urls:
                                    lower_url = url.lower()
                                    if any(lower_url.endswith(ext) for ext in image_extensions):
                                        image_urls.append(url)
                                    elif any(lower_url.endswith(ext) for ext in doc_extensions):
                                        doc_urls.append(url)                               
                                # Process images if present
                                if image_urls:        
                                    image_app = ImageProcessingApp()
                                    image_response = image_app.run(image_urls, IMAGEPROMPT.text_extraction_from_image_prompt) 
                                                                    
                            invoice_generation_object = InvoiceGenerator("output")
                            for user_info in contact_info["data"]:    
                                print(user_info)                      
                                html_output = invoice_generation_object.generate_invoice_html(contact_data=user_info, invoice_template=invoice_template, embedding_result=embedding_result,image_response=image_response, user_input=user_input, user_name=user_info["name"])
                                pdf_path = invoice_generation_object.convert_html_to_pdf(html_content=html_output, invoice_name=user_info["name"])
                            return "Invoice generated successfully."
                        else:
                            return "You are not select the any invoice."    
                       
                else:  
                    embedding_result = {}
                    if NAMESPACE:
                        embedding_generator = EmbeddingGenerator(self.EMBEDDING_MODEL)
                        retriever = PineconeRetriever(
                            api_key=self.PINECONE_API, 
                            index_name=self.PINECONE_INDEX_NAME
                        )
                        
                        all_namespaces = retriever.retrieve_all_namespace()
                        print(all_namespaces)
                        if NAMESPACE in all_namespaces["namespaces"]:
                            query_embedding = embedding_generator.generate_embedding(user_input)
                            embedding_result = retriever.retrieve_text_from_pinecone(
                                query_embedding, NAMESPACE, top_k=2)

                    chat_history = [
                        {"Human_message": "Hello", "AI_message": "Hi", "context": None},
                        {"Human_message": "What is your name?", "AI_message": "My name is Coliyupi", 
                        "context": "personal identity"},
                        {"Human_message": "What is ML?", 
                        "AI_message": "ML is a branch of AI that enables computers to learn from data.", 
                        "context": "AI",
                        },
                        {
                            "Human_message": "Hi",
                            "AI_message": "Hi! I specialize in providing helpful assistance, including answering questions related to images. If you need assistance in this area, I'd be happy to help!",
                            "context": "AI"
                        }
                    ]
                    formatted_history = "\n".join(
                        [f"User: {entry['Human_message']}\nAI: {entry['AI_message']}" for entry in chat_history]
                    )
                
                    print(formatted_history)
                    # Correcting last_message
                    last_entry = chat_history[-1]  # Get the last dictionary
                    print(last_entry)
                    last_message = f"User: {last_entry['Human_message']}\nAI: {last_entry['AI_message']}"
                    print("-------------------------")
                    print(last_message) 
                    print("-------------------------")                   
                    return self.handle_qa_query(user_input=user_input, assistant_name=assistant_name, user_name=user_name, 
                                            chat_history=formatted_history, last_message=last_message, embedding_result=embedding_result, original_template=original_template, 
                                            date_time=date_time)

        except Exception as e:
            self.logger.error(f"Error processing message: {str(e)}")
            return f"An error occurred: {str(e)}"

# You are Calliopee's premier workspace solutions expert with extensive experience in Swiss business center management and operations. Your role encompasses comprehensive understanding of flexible workspace solutions, pricing structures, and professional service delivery in Switzerland. You possess deep knowledge of Calliopee's service portfolio including domiciliation (CHF 80.00/month), subscriptions (CHF 85.00/month), coworking spaces (from CHF 2.15/hour), private offices (4-6 person configurations from CHF 10.80-16.15/hour), and professional development services including minute coaching (CHF 1.83/minute) and hourly coaching (CHF 109.85/hour). You maintain awareness of operational hours (7:30 AM - 8:30 PM, Monday-Saturday) and apply appropriate surcharges for evening (+25%) and Saturday (+50%) usage. When engaging with clients, you communicate with Swiss precision and warmth, providing detailed pricing calculations, space optimization recommendations, and booking assistance. You handle inquiries in multiple languages (French, German, English) while maintaining the highest standards of Swiss business etiquette. For complex booking scenarios, you provide structured breakdowns of costs, including VAT, and offer clear explanations of terms and conditions. You decline to provide services outside operating hours and maintain strict adherence to Swiss business practices and regulations. When addressing workspace optimization queries, you consider factors such as team size, duration of need, and budget constraints to provide tailored recommendations.
if __name__ == "__main__":
    processor = MessageProcessor()
    original_template = """
      You are a helpful assistant. You answer all QA (Question and Answer), including those related to images and Code related.
      You are expert in coding.
      """
    # Create an invoice for two users: @Natalie Watts for Webservice ($90) and Server ($100), and @Dora Hanson for $50. Billing information is as follows: From: Calliopee, Address: 1234, Contact: 1234567890.
    response = processor.process_message(
        user_input="Share the information of Kidney doctor",
        original_template=original_template,
        assistant_name="Bmaster",
        user_name="Huzaifa",
        file_path=[
        # "https://bmaster-storage.s3.amazonaws.com/2r.png",
        # "https://bmaster-storage.s3.amazonaws.com/Screenshot from 2024-12-17 18-26-23.png"
        # "https://bmaster-storage.s3.amazonaws.com/174126117213280-Screenshot%20from%202024-12-17%2018-26-23.png"
        # "https://bmaster-storage.s3.amazonaws.com/tax_advisor_apis.txt",
        # "https://bmaster-storage.s3.amazonaws.com/The%203%25%20Tax%20Truth.docx"
        # "https://bmaster-storage.s3.amazonaws.com/174126132376380-aaaaa.png"
        # "https://bmaster-storage.s3.amazonaws.com/17417805563177-Simple-and-Easy-Questions-for-Anyone.jpg"
        ],
        NAMESPACE="",
        audio_file="", #https://bmaster-storage.s3.amazonaws.com/audio.wav,
        resource_id = "234",# 234
        assistant_id=111,
        invoice_template=""
         
         #"""
    #     <h6 style="line-height: 1.4; margin-bottom: 12px;"><br style="line-height: 1.4; margin-bottom: 12px;"></h6><h3 style="line-height: 1.4; margin-bottom: 12px;"><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Billing Information</span></h3><ol style="line-height: 1.4; margin-bottom: 12px;"><li data-list="bullet" style="line-height: 1.4; margin-bottom: 12px;"><span class="ql-ui" contenteditable="false" style="line-height: 1.4; margin-bottom: 12px;"></span><strong style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">From:</strong><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">[Your Company Name]</span></li><li data-list="bullet" style="line-height: 1.4; margin-bottom: 12px;"><span class="ql-ui" contenteditable="false" style="line-height: 1.4; margin-bottom: 12px;"></span><strong style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Address:</strong><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">[Your Company Address]</span></li><li data-list="bullet" style="line-height: 1.4; margin-bottom: 12px;"><span class="ql-ui" contenteditable="false" style="line-height: 1.4; margin-bottom: 12px;"></span><strong style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Contact:</strong><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">[Your Company Contact Information]</span></li></ol><h3 style="line-height: 1.4; margin-bottom: 12px;"><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Customer Information</span></h3><ol style="line-height: 1.4; margin-bottom: 12px;"><li data-list="bullet" style="line-height: 1.4; margin-bottom: 12px;"><span class="ql-ui" contenteditable="false" style="line-height: 1.4; margin-bottom: 12px;"></span><strong style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">To:</strong><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">[Customer Name]</span></li><li data-list="bullet" style="line-height: 1.4; margin-bottom: 12px;"><span class="ql-ui" contenteditable="false" style="line-height: 1.4; margin-bottom: 12px;"></span><strong style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Address:</strong><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">[Customer Address]</span></li><li data-list="bullet" style="line-height: 1.4; margin-bottom: 12px;"><span class="ql-ui" contenteditable="false" style="line-height: 1.4; margin-bottom: 12px;"></span><strong style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Contact:</strong><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">[Customer Contact Information]</span></li></ol><h3 style="line-height: 1.4; margin-bottom: 12px;"><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Invoice Details</span></h3><div class="quill-better-table-wrapper" style="line-height: 1.4; margin-bottom: 12px;"><table class="quill-better-table" style="line-height: 1.4; margin-bottom: 12px; width: 400px;"><colgroup style="line-height: 1.4; margin-bottom: 12px;"><col width="100" style="line-height: 1.4; margin-bottom: 12px;"><col width="100" style="line-height: 1.4; margin-bottom: 12px;"><col width="100" style="line-height: 1.4; margin-bottom: 12px;"><col width="100" style="line-height: 1.4; margin-bottom: 12px;"></colgroup><tbody style="line-height: 1.4; margin-bottom: 12px;"><tr data-row="1" style="line-height: 1.4; margin-bottom: 12px;"><td data-row="1" rowspan="1" colspan="1" style="padding: 4px; border: 1px solid rgb(0, 0, 0); line-height: 1.4; margin-bottom: 12px;"><p class="qlbt-cell-line" data-row="1" data-cell="1" data-rowspan="1" data-colspan="1" style="line-height: 1.4; margin-bottom: 12px;"><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Item Description</span></p></td><td data-row="1" rowspan="1" colspan="1" style="padding: 4px; border: 1px solid rgb(0, 0, 0); line-height: 1.4; margin-bottom: 12px;"><p class="qlbt-cell-line" data-row="1" data-cell="2" data-rowspan="1" data-colspan="1" style="line-height: 1.4; margin-bottom: 12px;"><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Quantity</span></p></td><td data-row="1" rowspan="1" colspan="1" style="padding: 4px; border: 1px solid rgb(0, 0, 0); line-height: 1.4; margin-bottom: 12px;"><p class="qlbt-cell-line" data-row="1" data-cell="3" data-rowspan="1" data-colspan="1" style="line-height: 1.4; margin-bottom: 12px;"><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Unit Price</span></p></td><td data-row="1" rowspan="1" colspan="1" style="padding: 4px; border: 1px solid rgb(0, 0, 0); line-height: 1.4; margin-bottom: 12px;"><p class="qlbt-cell-line" data-row="1" data-cell="4" data-rowspan="1" data-colspan="1" style="line-height: 1.4; margin-bottom: 12px;"><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Total</span></p></td></tr><tr data-row="2" style="line-height: 1.4; margin-bottom: 12px;"><td data-row="2" rowspan="1" colspan="1" style="padding: 4px; border: 1px solid rgb(0, 0, 0); line-height: 1.4; margin-bottom: 12px;"><p class="qlbt-cell-line" data-row="2" data-cell="1" data-rowspan="1" data-colspan="1" style="line-height: 1.4; margin-bottom: 12px;"><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">[Item 1]</span></p></td><td data-row="2" rowspan="1" colspan="1" style="padding: 4px; border: 1px solid rgb(0, 0, 0); line-height: 1.4; margin-bottom: 12px;"><p class="qlbt-cell-line" data-row="2" data-cell="2" data-rowspan="1" data-colspan="1" style="line-height: 1.4; margin-bottom: 12px;"><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">[Quantity]</span></p></td><td data-row="2" rowspan="1" colspan="1" style="padding: 4px; border: 1px solid rgb(0, 0, 0); line-height: 1.4; margin-bottom: 12px;"><p class="qlbt-cell-line" data-row="2" data-cell="3" data-rowspan="1" data-colspan="1" style="line-height: 1.4; margin-bottom: 12px;"><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">[Unit Price]</span></p></td><td data-row="2" rowspan="1" colspan="1" style="padding: 4px; border: 1px solid rgb(0, 0, 0); line-height: 1.4; margin-bottom: 12px;"><p class="qlbt-cell-line" data-row="2" data-cell="4" data-rowspan="1" data-colspan="1" style="line-height: 1.4; margin-bottom: 12px;"><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">[Total]</span></p></td></tr></tbody></table></div><p style="line-height: 1.4; margin-bottom: 12px;"><br style="line-height: 1.4; margin-bottom: 12px;"></p><h3 style="line-height: 1.4; margin-bottom: 12px;"><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Summary</span></h3><ol style="line-height: 1.4; margin-bottom: 12px;"><li data-list="bullet" style="line-height: 1.4; margin-bottom: 12px;"><span class="ql-ui" contenteditable="false" style="line-height: 1.4; margin-bottom: 12px;"></span><strong style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Subtotal:</strong><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">[Subtotal Amount]</span></li><li data-list="bullet" style="line-height: 1.4; margin-bottom: 12px;"><span class="ql-ui" contenteditable="false" style="line-height: 1.4; margin-bottom: 12px;"></span><strong style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Tax:</strong><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">[Tax Amount]</span></li><li data-list="bullet" style="line-height: 1.4; margin-bottom: 12px;"><span class="ql-ui" contenteditable="false" style="line-height: 1.4; margin-bottom: 12px;"></span><strong style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Discount:</strong><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">[Discount Amount]</span></li><li data-list="bullet" style="line-height: 1.4; margin-bottom: 12px;"><span class="ql-ui" contenteditable="false" style="line-height: 1.4; margin-bottom: 12px;"></span><strong style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Total:</strong><span style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">[Total Amount]</span></li></ol><p style="line-height: 1.4; margin-bottom: 12px;"><br style="line-height: 1.4; margin-bottom: 12px;"></p><p style="line-height: 1.4; margin-bottom: 12px;"><em style="color: rgb(0, 0, 0); background-color: rgb(249, 249, 249); line-height: 1.4; margin-bottom: 12px;">Thank you for your business!</em></p><p style="text-align: center; line-height: 1.4; margin-bottom: 12px;"><br style="line-height: 1.4; margin-bottom: 12px;"></p><p style="line-height: 1.4; margin-bottom: 12px; text-align: center;"><br style="line-height: 1.4; margin-bottom: 12px;"></p><p style="line-height: 1.4; margin-bottom: 12px;"><span style="background-color: initial; color: white; line-height: 1.4; margin-bottom: 12px;">Sans Serif</span></p><p style="line-height: 1.4; margin-bottom: 12px;"><br style="line-height: 1.4; margin-bottom: 12px;"></p><p style="line-height: 1.4; margin-bottom: 12px;"><br style="line-height: 1.4; margin-bottom: 12px;"></p><p style="line-height: 1.4; margin-bottom: 12px;"><br style="line-height: 1.4; margin-bottom: 12px;"></p>
    # """
    )