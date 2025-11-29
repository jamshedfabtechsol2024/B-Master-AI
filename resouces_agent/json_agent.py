from crewai import Agent, Task, Crew
from settings.llm_aws_settings import llm

class BOOKING:
    def __init__(self):
        
        self.llm = llm
        # self.max_tokens = max_tokens  # Maximum tokens per chunk
        # self.tokenizer = tiktoken.encoding_for_model(openai_model_qa)  # OpenAI tokenizer
        self._initialize_agents()

    def _initialize_agents(self):
        """Initialize the query answering agent and context checker agent."""
        self.query_agent = Agent(
            role="Query Answering Agent",
            goal="Analyze the user query and return relevant JSON data that matches the request.",
            backstory="An expert in structured data retrieval. Given a user query and a list of JSON objects, extract only the relevant JSON entries that satisfy the query criteria. If none match, return an empty list.",
            llm=self.llm,
            max_iter=2
        )

    # def _token_length(self, text):
    #     return len(self.tokenizer.encode(text))

    # def _split_json_data(self, json_data):
    #     chunks = []
    #     temp_chunk = []
    #     temp_tokens = 0

    #     for entry in json_data:
    #         entry_str = json.dumps(entry)
    #         entry_tokens = self._token_length(entry_str)

    #         if temp_tokens + entry_tokens > self.max_tokens:
    #             chunks.append(temp_chunk)
    #             temp_chunk = []
    #             temp_tokens = 0

    #         temp_chunk.append(entry)
    #         temp_tokens += entry_tokens

    #     if temp_chunk:
    #         chunks.append(temp_chunk)

    #     return chunks

    def process_json(self, user_query, json_data):
        # json_chunks = self._split_json_data(json_data)
        # final_results = []
        # for chunk in json_chunks:
        #     chunk_str = json.dumps(chunk)  # Convert chunk to string before sending
        #     task = Task(
        #         description=f"Analyze the following query and return matching JSON objects:\nQuery: {user_query}\nData: {chunk_str}",
        #         expected_output="""
        #                         A JSON array containing only the matching entries from the provided data. If no entries match, return an empty list.
        #                         CRITICAL REQUIREMENTS:
        #                         - NO explanatory text
        #                         - NO ```json``` formatting or code blocks
        #                         - NO '[]' List in string format
        #                         - NO conversation or thoughts
        #                         """,
        #         agent=self.query_agent
        #     )

        #     crew = Crew(agents=[self.query_agent], tasks=[task])
        #     result = crew.kickoff()
            

        #     if result is not None and result.raw != "[]": # Check if not empty
        #         for key, value in result:
        #             # Ensure it's not an empty list
        #             data_list = ast.literal_eval(value)  # Convert to Python list
        #             print("-------------------------------")
        #             print(data_list)
        #             print("-------------------------------")
        #             final_results.append(data_list)

        task = Task(
                description=f"Analyze the following query and return matching JSON objects:\nQuery: {user_query}\nData: {json_data}",
                expected_output="""
                                A JSON array containing only the matching entries from the provided data. If no entries match, return an empty list.
                                CRITICAL REQUIREMENTS:
                                - NO explanatory text
                                - NO ```json``` formatting or code blocks
                                - NO '[]' List in string format
                                - NO conversation or thoughts
                                """,
                agent=self.query_agent
            )

        crew = Crew(
            agents=[self.query_agent],
            tasks=[task]
        )
        
        final_results = crew.kickoff()

        return final_results.raw