from langchain.prompts import PromptTemplate
from documents_processing.document_prompt import PDF_DOC_TXT_QA
from settings.llm_aws_settings import llm
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentHandler:
    def handle_qa(
        self,
        user_input: str,
        assistant_name: str,
        user_name: str,
        chat_history: list,
        embedding_result: dict,
        original_template: str,
        date_time: str,
        file_types: list,
        file_content: str
    ) -> str:
        try:
            # Build the prompt here
            doc_prompt = PromptTemplate(
                input_variables=[
                    "user_input",
                    "assistant_name",
                    "user_name",
                    "chat_history",
                    "original_template",
                    "date_time",
                    "embedding_result",
                    "file_type",
                    "file_content"
                ],
                template=PDF_DOC_TXT_QA.pdf_doc_txt,
            )

            prompt = doc_prompt.format(
                user_input=user_input,
                assistant_name=assistant_name,
                user_name=user_name,
                chat_history=chat_history,
                original_template=original_template,
                date_time=date_time,
                embedding_result=embedding_result,
                file_type=", ".join(file_types),
                file_content=file_content
            )

            # Stream response from the LLM
            full_response = []
            for chunk in llm.stream(prompt):
                if chunk.content:
                    full_response.append(chunk.content)
                    print(chunk.content, end="", flush=True)

            final_response = "".join(full_response)
            return final_response

        except Exception as e:
            error_msg = f"Document QA handling error: {str(e)}"
            logger.error(error_msg)
            return f"Sorry, I encountered an error processing your document question: {str(e)}"
