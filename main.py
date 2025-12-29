# In main.py
import os
import json
import warnings
from llm_service import extract_resume_data

# Import the PDF library using PyPDF2
from PyPDF2 import PdfReader

from db_service import save_resume_data # <--- NEW IMPORT

# Function to read a PDF file's content
def get_file_content(file_path: str) -> str:
    """
    Reads a PDF file from the local disk and extracts all text content using PyPDF2.
    """
    if not os.path.exists(file_path):
        print(f"Error: File not found at {file_path}")
        return ""

    try:
        # 1. Open the file in binary read mode
        with open(file_path, 'rb') as file:
            # 2. Create the PdfReader object
            reader = PdfReader(file)
            text = ""

            # 3. Iterate over all pages and extract text
            for page in reader.pages:
                text += page.extract_text() + "\n\n"

            # Simple cleanup
            return text.strip()

    except Exception as e:
        print(f"Error reading PDF file: {e}")
        return ""


# --- Main Logic ---
if __name__ == "__main__":
    # --- 1. Define the path to your PDF file ---
    # ⚠️ NOTE: I have used the path from your last traceback output.
    # Make sure this path is 100% correct:
    file_path = r"whatever the location of the filepath is on ur c drive"

    # Check if the API key is set before proceeding
    if 'GEMINI_API_KEY' not in os.environ:
        print("FATAL ERROR: Please set the GEMINI_API_KEY environment variable in your PyCharm Run Configuration.")
    else:
        # --- 2. Get File Content ---
        resume_text = get_file_content(file_path)

        if not resume_text:
            print("Could not read file content. Exiting.")
        else:
            # --- 3. Call the Extractor ---
            print(f"Processing file: {file_path}")

            extracted_data = extract_resume_data(resume_text)

            # --- 4. Print Output ---
            if extracted_data:
                print("\n--- Extracted Resume Data (JSON) ---")
                print(json.dumps(extracted_data, indent=4))
                save_resume_data(extracted_data)
            else:
                print("\nFailed to extract data.")