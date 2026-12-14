import logfire
from unstructured.partition.auto import partition


def parse_office(file_path: str):
    """
    Parses an Office Documents (.docx, .pptx, .xlsx) using the unstructured library.
    Unlike PDFs, these formats are structured and lightweight, so they are processed locally.
    """
    with logfire.span(" Office Document Parsing", file_path=file_path):
        try:
            elements = partition(filename=file_path)
            full_text = "\n".join([str(el) for el in elements])

            if not full_text.strip():
                logfire.warning(f"Unstructured returned empty text for file: {file_path}")
            else:
                logfire.info(f"Successfully parsed Office document: {file_path}")

            return full_text
        except Exception as e:
            logfire.error(f"Error parsing Office document: {file_path}. Error: {e}")
            return e



                