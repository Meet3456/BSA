#Importing necessary libraries
import io
from datetime import datetime
from pypdf import PdfReader, PdfWriter

def trim_pdf_bytes(data_bytes, start_page, end_page):
    """   
    Trim PDF bytes to include page 1 and pages from start_page to end_page.
    
    Example:
        If you have a 6-page PDF and want pages 1, 2, 3, 4:
        trimmed_pdf = trim_pdf_bytes(pdf_bytes, 2, 4)
    """

    if type(data_bytes) == str:
        with open(data_bytes, 'rb') as file:
            data_bytes = file.read()

    if start_page is None and end_page is None:
        start_page = 1
        end_page = None
    
    if start_page is None:
        start_page = 1
    
    input_pdf = io.BytesIO(data_bytes)
    reader = PdfReader(input_pdf)
    writer = PdfWriter()

    total_pages = len(reader.pages)

    if end_page is None or end_page > total_pages:
        end_page = total_pages

    if (start_page < 1 or end_page < 1) or (start_page > total_pages) or (start_page > end_page):
        raise ValueError("Invalid page range. Please ensure that start and end pages are within the document and that start page is not greater than end page.")
    
    writer.add_page(reader.pages[0])
    for page_num in range(start_page - 1, end_page):
        # if page_num != 0:
        writer.add_page(reader.pages[page_num])

    output_pdf = io.BytesIO()
    writer.write(output_pdf)
    output_pdf.seek(0)
    print("clock time",datetime.now().strftime("%A, %Y-%m-%d %H:%M:%S"))
    print(f"final_page_count_bank_statments = {len(writer.pages)}")

    trimmed_pdf_bytes = output_pdf.getvalue()
    return trimmed_pdf_bytes