from langchain.prompts import PromptTemplate
from stt_deepgram.transcript_prompt import TranscriptPrompt
from settings.llm_aws_settings import llm
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SSTTQAHandler:
    def sst_handle_qa(self, user_input: str, assistant_name: str, user_name: str, chat_history: list, embedding_result: dict, original_template: str, date_time: str) -> str:
        try:
            
            qa_prompt = PromptTemplate(
                input_variables=["user_input", "assistant_name", "user_name", "chat_history", "embedding_result", "original_template", "date_time"],
                template=TranscriptPrompt.stt_prompt,
            )
            prompt = qa_prompt.format(
                user_input=user_input,
                assistant_name=assistant_name,
                user_name=user_name,
                chat_history=chat_history,
                embedding_result=embedding_result,
                original_template=original_template,
                date_time=date_time 
            )
            full_response = []
            for chunk in llm.stream(prompt):
                if chunk.content:
                    full_response.append(chunk.content)
                    print(chunk.content, end="", flush=True)
            
            final_response = "".join(full_response)
            return final_response

        except Exception as e:
            error_msg = f"QA handling error: {str(e)}"
            logger.error(error_msg)
            return f"Sorry, I encountered an error processing your question: {str(e)}"