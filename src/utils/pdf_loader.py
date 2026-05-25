import fitz  
from PIL import Image
import pytesseract
import io
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_pdf_text(file_path: str) -> str:
    """
    Extracts text from a PDF file. 
    Uses direct extraction first, falls back to OCR if it is scanned pdfpdf.
    """
    text = ""
    try:
        with fitz.open(file_path) as doc:
            for page_num, page in enumerate(doc):
                page_text = page.get_text()
                
                if page_text.strip():
                    text += page_text
                else:
                    logger.info(f"Page {page_num} of {file_path} appears to be an image. Running OCR...")
                    pix = page.get_pixmap()
                    img = Image.open(io.BytesIO(pix.tobytes()))
                    text += pytesseract.image_to_string(img)
                    
        return text
    except Exception as e:
        logger.error(f"Error processing PDF {file_path}: {e}")
        return ""