import io
import pdfplumber
from app.config import logger


def parse_pdf(file_bytes: bytes) -> str:
    """Extracts raw text pages from a PDF byte buffer."""
    if not file_bytes:
        raise ValueError("Received empty file payload.")

    extracted_pages = []

    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            total_pages = len(pdf.pages)
            logger.info("Parsing PDF document (%d pages detected)", total_pages)

            for idx, page in enumerate(pdf.pages, start=1):
                page_text = page.extract_text()
                if page_text:
                    extracted_pages.append(page_text.strip())
                else:
                    logger.warning("Page %d yielded no text (possible image/scan)", idx)

    except Exception as exc:
        logger.error("pdfplumber parser crash: %s", str(exc))
        raise ValueError(f"Corrupted or invalid PDF structure: {str(exc)}") from exc

    full_text = "\n\n".join(extracted_pages).strip()

    if not full_text:
        raise ValueError(
            "No extractable text found. Make sure the PDF contains selectable text, not scanned images."
        )

    return full_text