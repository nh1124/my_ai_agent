# tools/pdf_reader.py
import os
from pypdf import PdfReader

DESCRIPTION = """
Reads the text content from a specified PDF file using the pypdf library. This tool is suitable for digitally created (text-based) PDFs.
Args: {"filepath": "The full path to the PDF file to be read."}
"""

def run(filepath: str):
    """
    Opens and reads the text from a PDF file using pypdf.
    """
    if not os.path.exists(filepath):
        return f"Error: The file was not found at the specified path: {filepath}"

    try:
        reader = PdfReader(filepath)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                # Add a separator for clarity between pages
                text += page_text + "\\n\\n--- End of Page ---\\n\\n"
        
        if not text:
            return f"Warning: No text could be extracted from the PDF file '{os.path.basename(filepath)}'. It might be an image-based PDF or have complex formatting."

        return f"Content of PDF '{os.path.basename(filepath)}':\\n---\\n{text}"
    except Exception as e:
        return f"Error: A problem occurred while reading the PDF file '{os.path.basename(filepath)}' - {e}"