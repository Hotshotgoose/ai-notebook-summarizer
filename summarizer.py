import json
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load the API key from your local .env file
load_dotenv()

# Initialize your OpenAI client
client = OpenAI()
def fetch_notebook_contents(filepath):
    """Reads a Jupyter Notebook and extracts just the code and markdown cells."""
    try:
        with open(filepath, 'r', encoding='utf-8') as file:
            notebook = json.load(file)
            
        extracted_text = ""
        # Loop through every cell in the notebook
        for cell in notebook.get('cells', []):
            source = "".join(cell.get('source', []))
            
            # Label it so the AI knows what it's looking at
            if cell.get('cell_type') == 'markdown':
                extracted_text += f"\n--- MARKDOWN NOTE ---\n{source}\n"
            elif cell.get('cell_type') == 'code':
                extracted_text += f"\n--- PYTHON CODE ---\n{source}\n"
                
        return extracted_text
        
    except FileNotFoundError:
        return f"Error: Could not find {filepath}. Check your folder structure!"
    except json.JSONDecodeError:
        return "Error: The file is not a valid JSON/Jupyter Notebook."

def summarize_my_notebook(filepath):
    """Sends the extracted notebook text to OpenAI for a summary."""
    print(f"Reading {filepath}...")
    notebook_content = fetch_notebook_contents(filepath)
    
    if notebook_content.startswith("Error"):
        return notebook_content
        
    # The brain of your summarizer
    system_prompt = """
    You are an expert programming tutor. The user is providing the raw code and markdown from their Jupyter Notebook.
    Analyze what they built or experimented with.
    
    Provide a clean, well-formatted Markdown summary with:
    1. A 1-sentence overview of the primary task.
    2. A bulleted list of the core concepts or libraries they used.
    3. A brief note on what they successfully implemented.
    """
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Here is my notebook content:\n\n{notebook_content}"}
    ]
    
    print("Generating summary...")
    response = client.chat.completions.create(
        model="gpt-4o-mini", 
        messages=messages
    )
    
    return response.choices[0].message.content

my_summary = summarize_my_notebook("day1.ipynb")

print("\n\n=== YOUR DAY 1 RECAP ===\n")
print(my_summary)