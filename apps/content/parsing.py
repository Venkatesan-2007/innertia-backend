"""
PPT/PDF parsing service for extracting slide content
"""
import os
from pathlib import Path


class ContentParserService:
    """Service for parsing PPT and PDF files"""

    @staticmethod
    def parse_pptx(file_path):
        """Parse PPTX file and extract text from slides"""
        try:
            from pptx import Presentation
        except ImportError:
            raise ImportError("python-pptx library required for PPT parsing")

        slides_data = []
        try:
            prs = Presentation(file_path)
            for idx, slide in enumerate(prs.slides):
                slide_text = ContentParserService._extract_text_from_slide(slide)
                slides_data.append({
                    'slide_number': idx + 1,
                    'title': f"Slide {idx + 1}",
                    'text_content': slide_text or f"Slide {idx + 1} (no text)"
                })
        except Exception as e:
            raise Exception(f"Error parsing PPTX: {str(e)}")

        return slides_data

    @staticmethod
    def parse_pdf(file_path):
        """Parse PDF file and extract text from pages"""
        try:
            import PyPDF2
        except ImportError:
            raise ImportError("PyPDF2 library required for PDF parsing")

        slides_data = []
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for idx, page in enumerate(reader.pages):
                    text = page.extract_text()
                    slides_data.append({
                        'slide_number': idx + 1,
                        'title': f"Page {idx + 1}",
                        'text_content': text or f"Page {idx + 1} (no text)"
                    })
        except Exception as e:
            raise Exception(f"Error parsing PDF: {str(e)}")

        return slides_data

    @staticmethod
    def _extract_text_from_slide(slide):
        """Extract all text from a slide"""
        text_parts = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text:
                text_parts.append(shape.text)
        return "\n".join(text_parts)

    @staticmethod
    def parse_file(file_path, content_type):
        """Main parsing method"""
        if 'pptx' in content_type or 'powerpoint' in content_type:
            return ContentParserService.parse_pptx(file_path)
        elif 'pdf' in content_type:
            return ContentParserService.parse_pdf(file_path)
        else:
            raise ValueError(f"Unsupported content type: {content_type}")
