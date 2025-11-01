# /OutreachAI/file_parser.py
import fitz  # PyMuPDF
import os

def read_file(file_path: str) -> str:
    """
    Reads text content from a .txt or .pdf file.

    Args:
        file_path: The path to the file.

    Returns:
        The extracted text content as a string.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file format is not supported.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Error: The file '{file_path}' was not found.")

    _, file_extension = os.path.splitext(file_path)

    if file_extension.lower() == ".txt":
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    elif file_extension.lower() == ".pdf":
        try:
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                text += page.get_text()
            return text
        except Exception as e:
            raise IOError(f"Error reading PDF file '{file_path}': {e}")
    else:
        raise ValueError(f"Unsupported file format: '{file_extension}'. Please use .txt or .pdf.")