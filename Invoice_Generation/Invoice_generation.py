import os
import logging
import weasyprint
from settings.llm_aws_settings import llm_for_invoice
from langchain.prompts import PromptTemplate
from Invoice_Generation.invoice_prompt import INVOICEPROMPT
from settings.llm_aws_settings import s3_client, bucket_name
logger = logging.getLogger(__name__)

class InvoiceGenerator:
    def __init__(self, output_dir):
        self.output_dir = output_dir
          
    def generate_invoice_html(self, contact_data, invoice_template, embedding_result, image_response, user_input, user_name):
        logger.info("Generating invoice HTML with Jinja2")
        try:
            invoice_prompt = PromptTemplate(
            input_variables=["contact_data", "invoice_template", "embedding_result", "image_response","user_input", "user_name"],
            template=INVOICEPROMPT.prompt)

            prompt = invoice_prompt.format(
                user_input=user_input,
                user_name=user_name,
                contact_data=contact_data,
                invoice_template=invoice_template,
                embedding_result=embedding_result,
                image_response=image_response
                )

            invoice_html = llm_for_invoice.invoke(prompt)
            # print(invoice_html.content)
            logger.info("Successfully generated invoice HTML")
            return invoice_html.content
        except Exception as e:
            logger.error(f"Error generating invoice HTML: {e}")
            raise

    def upload_pdf_to_s3(self,pdf_file_path, invoice_name):
        
        s3_key = f"{invoice_name}.pdf" # S3 object key (folder structure in S3)

        # Upload file to S3
        try:
            # Upload file to S3
            s3_client.upload_file(pdf_file_path, bucket_name, s3_key)
            logger.info(f"File uploaded to S3: {s3_key}")

            # Remove local file after successful upload
            if os.path.exists(pdf_file_path):
                os.remove(pdf_file_path)
                logger.info(f"Local file deleted: {pdf_file_path}")

        except Exception as e:
            logger.error(f"Error uploading file to S3: {e}")
            raise

    def convert_html_to_pdf(self, html_content, invoice_name):
        logger.info("Converting HTML to PDF")
        try:
            output_pdf_path = os.path.join(self.output_dir, invoice_name)  # Define output path internally
            
            weasyprint.HTML(string=html_content).write_pdf(output_pdf_path)  # Directly convert HTML string to PDF
            
            self.upload_pdf_to_s3(output_pdf_path, invoice_name)

            logger.info(f"PDF successfully generated at {output_pdf_path}")
            return output_pdf_path
        except Exception as e:
            logger.error(f"Error converting HTML to PDF: {e}")
            raise