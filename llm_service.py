# In llm_service.py

import os # Ensure os is imported
import json
from typing import Optional, Dict, List
from langchain.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import JsonOutputParser
from pydantic import ValidationError

from data_models import ResumeOutput

# 1. Initialize the LLM - CHANGE HERE
# Explicitly pass the API key to prevent the ADC error.
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.1,
    # 💥 CRITICAL CHANGE: Pass the key from the environment 💥
    api_key=os.environ.get("GEMINI_API_KEY")
)

# ... (rest of the file remains the same)

# 2. Define the JSON output parser
parser = JsonOutputParser(pydantic_object=ResumeOutput)

# 3. Define the Prompt Template
prompt = PromptTemplate(
    template="""You are an expert resume parsing engine.
    Your task is to extract all required information from the provided raw resume text into a strict JSON format.
    You MUST adhere strictly to the JSON schema provided in the format instructions.

    --- RESUME CONTENT ---
    {resume_text}
    ---

    {format_instructions}
    """,
    input_variables=["resume_text"],
    partial_variables={"format_instructions": parser.get_format_instructions()},
)

# 4. Define the extraction function
def extract_resume_data(resume_text: str) -> Optional[Dict]:
    """
    Uses the Gemini model to parse resume text into a structured dictionary.
    """
    try:
        # Create the LangChain chain: Prompt -> LLM -> Parser
        chain = prompt | llm | parser

        # Invoke the chain with the resume text
        output = chain.invoke({"resume_text": resume_text})

        # The output from the parser is already a dictionary that matches the Pydantic model structure
        return output

    except ValidationError as e:
        print(f"An error occurred during Pydantic validation: {e}")
        return None
    except Exception as e:
        print(f"An error occurred during LLM processing: {e}")
        return None