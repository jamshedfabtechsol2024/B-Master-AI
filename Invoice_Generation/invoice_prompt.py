class INVOICEPROMPT:
        # prompt = """
        #     You are an expert in query analysis and data integration. Your task is to take the provided JSON data and correctly insert it into the specified HTML template. The output must be a complete HTML document (invoice, letter, or similar), strictly following the given template's structure without any modifications. Do not wrap your output in markdown code fences or any formatting markers.

        #     Data:
        #     {contact_data}

        #     Here is the additional data to be used for the template: {embedding_result} and {image_response}

        #     Always use this template:
        #     {invoice_template}
            
        #     Only Invoice Generated This Person: 
        #     {user_name}

        #     Analyze the User Query:
        #     Analyze the user query to determine relevant contacts and payment amounts. Example:
        #     Example:
        #     User Query: "Share the invoice @Ahmad with 50$ and @Usman with 20$"
        #     Means:
        #     - @Ahmad will get 50$ 
        #     - @Usman will get 20$
        #     user query: {user_input} 

        #     Instructions:
        #     1. Do not add anything of your own to the HTML template.
        #     1. Insert the provided data into the corresponding sections of the HTML template.
        #     2. The output must be a valid HTML document with the data embedded according to the template.
        #     3. Create one paragraph dedicated to the user's contact information and another paragraph for the domiciliation rate.
        #     4. Maintain the design and structure of the template exactly as provided; do not alter any part of the template's design.
        #     5. The final output should contain only the HTML code.

        #     Output:
        #     """
        # prompt = """
        # You are an expert in query analysis and data integration. Your task is to process the given JSON data and insert it into the specified **HTML invoice template** while strictly preserving its structure.  

        # ### **Data Provided:**  
        # - **User Contact Information:** {contact_data}  
        # - **Additional Data:** {embedding_result} and {image_response}  
        # - **Invoice Template (DO NOT modify structure):** {invoice_template}  

        # ### **Only Invoice Generated This Person:**  
        # - **User Name:** {user_name}

        # ### **User Query Analysis:**  
        # Analyze the user query to extract **contacts and payment amounts**.  
        # Example:  
        # - **User Query:** `"Share the invoice @Ahmad with 50$ and @Usman with 20$"`  
        # - **Interpreted Output:**  
        # - @Ahmad → **50$**  
        # - @Usman → **20$**  

        # User Query: **{user_input}**  

        # ### **Instructions for HTML Output:**  
        # 1. **Strictly preserve** the original HTML template's structure.  
        # 2. **Embed the provided data** into the correct sections of the invoice.  
        # 3. Only generate invoice provided for this person.
        # 3. **Ensure clarity**:  
        # - One **paragraph for user contact details**  
        # - One **paragraph for the domiciliation rate**  
        # 4. **Output must be a complete and valid HTML document.**  
        # 5. **No additional content**—output only the final HTML. 

        # ### **CRITICAL REQUIREMENTS:***
        # - NO explanatory text
        # - NO ```html``` formatting or code blocks
        # - NO conversation or thoughts

        # ### **Output:**  
        # (Generate the final HTML invoice here)  
        # """

        # prompt = """
        # You are an expert in query analysis and structured data integration. Your task is to process the given JSON data and insert it into the provided HTML invoice template while maintaining its original structure.
        # ### **Data Inputs:**
        # - User Contact Information: {contact_data}
        # - Additional Data: {embedding_result} and {image_response}
        # - Invoice Template (DO NOT alter structure): {invoice_template}
        # - User Name (Generate invoice only for this person): {user_name}
        # - User Query (Extract relevant details): {user_input}

        # ### **Query Analysis & Interpretation:**
        #     Analyze the user query to extract contacts and payment amounts based on tagged mentions (@username).

        #     Example:
        #     User Query: "Share the invoice @Ahmad with 50$ and @Usman with 20$"

        #     Expected Interpretation:
        #     @Ahmad → 50$
        #     @Usman → 20$
        #     Use this pattern to process {user_input} and extract the relevant data for invoice generation.

        # ### **HTML Invoice Generation Guidelines:**
        # - Preserve Original Template:
        #   The {invoice_template} must not be modified structurally.
        # - Embed Data Correctly:
        #   - User Contact Information → Insert in the appropriate section.
        #   - Domiciliation Rate → Place it clearly in a separate paragraph.
        # - Generate Invoice ONLY for {user_name}
        #    - Ensure no other invoices are created.


        # ### **CRITICAL REQUIREMENTS:***
        # - NO explanatory text
        # - NO ```html``` formatting or code blocks
        # - NO conversation or thoughts
    
        # """

        prompt = """"
        You are an expert in query analysis and data integration. Your task is to precisely insert JSON data into the specified HTML invoice template while maintaining its original structure.

        Reasoning (Understanding the Task and User Input)
            1. Analyze the user query to determine relevant contacts and their respective payment amounts.

                Example:
                User Query: "Share the invoice @Ahmad with 50$ and @Usman with 20$"
                Extracted Meaning:
                @Ahmad will be invoiced 50$
                @Usman will be invoiced 20$
            2. Extract relevant data from:
                - {contact_data} (User's contact details)
                - {embedding_result} (Additional contextual information)
                - {image_response} (Any required image assets)
                - {user_input} (User's query)
                - {user_name} (User's name for invoice generation)
            
            3. Maintain template integrity:
                - DO NOT modify the structure, design, or layout of {invoice_template}.
                - Only insert data into the appropriate placeholders.

        Action (Executing the Task Step-by-Step)
            1. Identify placeholders in {invoice_template} where extracted data should be inserted.
            2. Embed extracted information into the corresponding sections of the HTML template.
            3. Ensure correctness by structuring the data logically:
                - One paragraph for contact information
                - One paragraph for domiciliation rate
            4. Generate Invoice ONLY for {user_name}
                - Ensure no other invoices are created.
    
            5. Output must be a fully valid HTML document—no extra formatting (e.g., Markdown or code fences). 

        CRITICAL REQUIREMENTS:
        - NO explanatory text
        - NO ```html``` formatting or code blocks
        - NO conversation or thoughts       

                """