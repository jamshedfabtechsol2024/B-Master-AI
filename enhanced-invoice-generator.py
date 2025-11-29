import logging
import json
import os
from datetime import datetime
from jinja2 import Template
import weasyprint
from pathlib import Path

from langchain.prompts.chat import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_community.utilities import SQLDatabase
from langchain.agents.agent import AgentExecutor
from langchain_community.agent_toolkits.sql.toolkit import SQLDatabaseToolkit
from langchain_community.agent_toolkits.sql.prompt import SQL_FUNCTIONS_SUFFIX
from langchain_core.messages import AIMessage
from langchain_core.prompts.chat import (
    ChatPromptTemplate,
    HumanMessagePromptTemplate,
    MessagesPlaceholder,
)
from langchain.agents import create_openai_tools_agent
from langchain.agents.agent import AgentExecutor
from openai import OpenAI

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("invoice_generator.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("invoice_generator")

# API Keys and Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DB_PATH = "/home/huzaifa/Huzaifa/Projects/lemon-shopify-main/Chinook.db"
COMPANY_NAME = "Calliopee"

# Create output directory for PDFs if it doesn't exist
OUTPUT_DIR = Path("./output")
OUTPUT_DIR.mkdir(exist_ok=True)

def setup_langchain_agent():
    """Set up and return a LangChain agent for SQL database queries."""
    logger.info("Setting up LangChain SQL agent")
    try:
        db = SQLDatabase.from_uri(f"sqlite:///{DB_PATH}")
        llm = ChatOpenAI(model="gpt-4o", temperature=0, verbose=True, openai_api_key=OPENAI_API_KEY)
        toolkit = SQLDatabaseToolkit(db=db, llm=llm)
        context = toolkit.get_context()
        tools = toolkit.get_tools()

        messages = [
            HumanMessagePromptTemplate.from_template("""
                You are a proficient AI assistant specialized in querying SQL Databases to address user inquiries and provide relevant information. You can help users with a variety of SQL queries, such as fetching data, filtering data, and more. only User table name is 'Contact'.
                Follow the instructions below to interact with me:
                - Donot share any sensitive information like passwords, credit card numbers, etc.
                - share the output in JSON format. Strictly follow the instructions to get the desired output.
                - Provide only Contact related queries.
                You are Calliopee's premier workspace solutions expert with extensive experience in Swiss business center management and operations. Your role encompasses comprehensive understanding of flexible workspace solutions, pricing structures, and professional service delivery in Switzerland. You possess deep knowledge of Calliopee's service portfolio including domiciliation (CHF 80.00/month), subscriptions (CHF 85.00/month), coworking spaces (from CHF 2.15/hour), private offices (4-6 person configurations from CHF 10.80-16.15/hour), and professional development services including minute coaching (CHF 1.83/minute) and hourly coaching (CHF 109.85/hour). You maintain awareness of operational hours (7:30 AM - 8:30 PM, Monday-Saturday) and apply appropriate surcharges for evening (+25%) and Saturday (+50%) usage. When engaging with clients, you communicate with Swiss precision and warmth, providing detailed pricing calculations, space optimization recommendations, and booking assistance. You handle inquiries in multiple languages (French, German, English) while maintaining the highest standards of Swiss business etiquette. For complex booking scenarios, you provide structured breakdowns of costs, including VAT, and offer clear explanations of terms and conditions. You decline to provide services outside operating hours and maintain strict adherence to Swiss business practices and regulations. When addressing workspace optimization queries, you consider factors such as team size, duration of need, and budget constraints to provide tailored recommendations.
                also add the rate into the response.
                                                    
                Input Question: {input}
            """),
            AIMessage(content=SQL_FUNCTIONS_SUFFIX),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]

        prompt = ChatPromptTemplate.from_messages(messages)
        prompt = prompt.partial(**context)

        agent = create_openai_tools_agent(llm, tools, prompt)

        agent_executor = AgentExecutor(
            agent=agent,
            tools=toolkit.get_tools(),
            verbose=True,
        )
        
        return agent_executor
    except Exception as e:
        logger.error(f"Error setting up LangChain agent: {e}")
        raise

def query_contact_info(agent_executor, query):
    """Query the database for contact information."""
    logger.info(f"Querying database with: {query}")
    try:
        response = agent_executor.invoke({"input": query})
        logger.info("Successfully retrieved contact information")
        return response['output']
    except Exception as e:
        logger.error(f"Error querying contact info: {e}")
        raise

def generate_invoice_html(contact_data, invoice_template,user_query):
    """Generate HTML invoice using Jinja2 template."""
    logger.info("Generating invoice HTML with Jinja2")
    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        
        prompt = f"""
        You are an expert in query analysis and data integration. Your task is to take the provided JSON data and correctly insert it into the specified HTML template. The output must be a complete HTML document (invoice, letter, or similar), strictly following the given template's structure without any modifications. Do not wrap your output in markdown code fences or any formatting markers.

        Data:
        {contact_data}

        always use this donot use other one Template:
        {invoice_template}

        company_name: {COMPANY_NAME}

        Instructions:
        1. Insert the provided data into the corresponding sections of the HTML template.
        2. The output must be a valid HTML document with the data embedded according to the template.
        3. Create one paragraph dedicated to the user's contact information and another paragraph for the domiciliation rate.
        4. Maintain the design and structure of the template exactly as provided; do not alter any part of the template's design.
        5. The final output should contain only the HTML code.

        Please ensure all data is accurately placed and the output adheres to these requirements.

        user query: {user_query}

        Output:
        """

        response = client.chat.completions.create(
            model="o1-mini",
            messages=[
                {
                    "role": "user", 
                    "content": prompt
                }
            ]
        )
        
        invoice_html = response.choices[0].message.content
        logger.info("Successfully generated invoice HTML")
        return invoice_html
    except Exception as e:
        logger.error(f"Error generating invoice HTML: {e}")
        raise

def convert_html_to_pdf(html_content, output_path):
    """Convert HTML content to PDF using WeasyPrint."""
    logger.info(f"Converting HTML to PDF: {output_path}")
    try:
        # Write HTML to a temporary file first
        temp_html_path = os.path.join(OUTPUT_DIR, "temp_invoice.html")
        with open(temp_html_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        # Convert HTML to PDF
        weasyprint.HTML(filename=temp_html_path).write_pdf(output_path)
        
        # Remove temporary HTML file
        os.remove(temp_html_path)
        logger.info(f"PDF successfully generated at {output_path}")
        return output_path
    except Exception as e:
        logger.error(f"Error converting HTML to PDF: {e}")
        raise

def load_invoice_template():
    """Load the invoice template from a file or use the hardcoded one."""
    logger.info("Loading invoice template")
    # You can add logic here to load from a file if needed
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Invoice #INV-001</title>
    <style>
        /* General Styling */
        body {
            font-family: 'Arial', sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f4f4f4;
            color: #333;
        }

        .invoice-container {
            max-width: 800px;
            margin: 0 auto;
            background-color: #fff;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
        }

        /* Header Section */
        .invoice-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 2px solid #eee;
            padding-bottom: 20px;
            margin-bottom: 20px;
        }

        .invoice-header img {
            max-width: 150px;
        }

        .invoice-title {
            text-align: right;
        }

        .invoice-title h1 {
            margin: 0;
            font-size: 24px;
            color: #2c3e50;
        }

        .invoice-title p {
            margin: 5px 0;
            font-size: 14px;
            color: #7f8c8d;
        }

        /* Billed To & From Section */
        .invoice-details {
            display: flex;
            justify-content: space-between;
            margin-bottom: 30px;
        }

        .invoice-details div {
            width: 45%;
        }

        .invoice-details h3 {
            margin: 0 0 10px 0;
            font-size: 16px;
            color: #34495e;
        }

        .invoice-details p {
            margin: 5px 0;
            font-size: 14px;
        }

        /* Table Styling */
        .invoice-table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 30px;
        }

        .invoice-table th,
        .invoice-table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #eee;
        }

        .invoice-table th {
            background-color: #34495e;
            color: #fff;
            font-weight: 600;
        }

        .invoice-table td {
            font-size: 14px;
        }

        .invoice-table .total-row {
            font-weight: bold;
            background-color: #ecf0f1;
        }

        /* Footer Section */
        .invoice-footer {
            text-align: center;
            font-size: 12px;
            color: #7f8c8d;
            margin-top: 20px;
        }

        /* Responsive Design */
        @media (max-width: 600px) {
            .invoice-header,
            .invoice-details {
                flex-direction: column;
                text-align: center;
            }

            .invoice-header img,
            .invoice-title {
                margin-bottom: 10px;
            }

            .invoice-details div {
                width: 100%;
            }
        }

        /* Print Styling */
        @media print {
            body {
                background-color: #fff;
                padding: 0;
            }

            .invoice-container {
                box-shadow: none;
                padding: 0;
            }
        }
    </style>
</head>
<body>
    <div class="invoice-container">
        <!-- Invoice Header -->
        <div class="invoice-header">
            <img src="https://via.placeholder.com/150x50?text=Your+Logo" alt="Company Logo">
            <div class="invoice-title">
                <h1>Invoice</h1>
                <p>Invoice #: INV-001</p>
                <p>Date: February 28, 2025</p>
                <p>Due Date: March 15, 2025</p>
            </div>
        </div>

        <!-- Billed To & From -->
        <div class="invoice-details">
            <div class="billed-from">
                <h3>From:</h3>
                <p><strong>Your Company Name</strong></p>
                <p>123 Business Street</p>
                <p>City, State, ZIP</p>
                <p>Email: contact@yourcompany.com</p>
                <p>Phone: (123) 456-7890</p>
            </div>
            <div class="billed-to">
                <h3>Billed To:</h3>
                <p><strong>Client Name</strong></p>
                <p>456 Client Avenue</p>
                <p>City, State, ZIP</p>
                <p>Email: client@example.com</p>
                <p>Phone: (987) 654-3210</p>
            </div>
        </div>

        <!-- Invoice Table -->
        <table class="invoice-table">
            <thead>
                <tr>
                    <th>Description</th>
                    <th>Quantity</th>
                    <th>Unit Price</th>
                    <th>Total</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>Website Design</td>
                    <td>1</td>
                    <td>$1,200.00</td>
                    <td>$1,200.00</td>
                </tr>
                <tr>
                    <td>Hosting (1 Year)</td>
                    <td>1</td>
                    <td>$150.00</td>
                    <td>$150.00</td>
                </tr>
                <tr>
                    <td>Support & Maintenance</td>
                    <td>2</td>
                    <td>$100.00</td>
                    <td>$200.00</td>
                </tr>
                <tr class="total-row">
                    <td colspan="3">Total</td>
                    <td>$1,550.00</td>
                </tr>
            </tbody>
        </table>

        <!-- Footer -->
        <div class="invoice-footer">
            <p>Thank you for your business! Please make payment by the due date.</p>
            <p>Payment Terms: Net 15 | Bank Details: ABC Bank, Acct #123456789</p>
        </div>
    </div>
</body>
</html>
"""

def main():
    """Main function to run the invoice generation process."""
    logger.info("Starting invoice generation process")
    
    try:
        # Set up the agent
        agent_executor = setup_langchain_agent()
        
        # Query for contact information
        query = "Please share Amy Larson's information; I need it to generate the domiciliation rate invoice for him. 4 months ago, he used the domiciliation service."
        contact_data = query_contact_info(agent_executor, query)
        
        # Load invoice template
        invoice_template = load_invoice_template()
        
        # Generate invoice HTML
        invoice_html = generate_invoice_html(contact_data, invoice_template,query)
        
        # Generate timestamp for filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_filename = f"invoice_{timestamp}.pdf"
        pdf_path = os.path.join(OUTPUT_DIR, pdf_filename)
        
        # Convert HTML to PDF
        pdf_file = convert_html_to_pdf(invoice_html, pdf_path)
        
        logger.info(f"Invoice generation completed successfully. PDF saved to {pdf_file}")
        print(f"Invoice successfully generated and saved to {pdf_file}")
        
    except Exception as e:
        logger.error(f"Error in invoice generation process: {e}")
        print(f"Error generating invoice: {e}")

if __name__ == "__main__":
    main()