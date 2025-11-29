from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()


OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

def initialize_client(api_key: str):
    """Initialize the OpenAI client."""
    return OpenAI(api_key=api_key)

def generate_response(client, prompt: str):
    """Generate a response from OpenAI based on the given prompt."""
    completion = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "user", "content": prompt}
        ],
        stream=True
    )
    return completion

def main(query: str):
    """Main function to run the chatbot."""
    client = initialize_client(OPENAI_API_KEY)
    
    prompt = f"""
    You are an intelligent AI assistant designed to assist users with their queries in a precise and helpful manner. Follow these guidelines while responding:
    - Understand the context of the user’s query and provide accurate information.
    - Keep responses clear, concise, and well-structured.
    - If the query requires step-by-step guidance, provide a structured response.
    - If the query is unclear, ask clarifying questions before responding.
    - Always ensure your response is relevant to the user’s request.
    - If the query involves recent events or real-time information, retrieve the latest data before responding.

    User Query: {query}

    Now, respond to the user query accordingly.

    FORMAT INSTRUCTIONS:
    - Use clear HTML formatting with semantic structure
    - Employ headings (<h2>, <h3>) for hierarchical organization
    - Utilize lists (<ul>, <li>) for scannable content
    - Apply emphasis (<strong>, <em>, <u>) strategically for key points
    - Create comparison tables where appropriate
    - Include visual separation between major sections
    - Balance depth with readability - prioritize practical application over theory
    - Do not include Markdown formatting in your response
    - donot add ```html ```  FOllow the above instructions Strictly.
    """
    
    completion = generate_response(client, prompt)
    for chunk in completion:
        print(chunk.choices[0].delta)
    

if __name__ == "__main__":
    query = "What is the best way to learn machine learning?"
    main(query)

