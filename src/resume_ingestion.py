"""
Resume Data Ingestion Module
Handles PDF upload, text extraction, and structured data storage.
"""

import PyPDF2
import io
import re
from typing import Dict, Any, Optional

class ResumeIngestion:
    """Class to handle resume PDF processing and text extraction."""
    
    def __init__(self):
        self.extracted_data = {}
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract raw text from PDF resume.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text content
        """
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text += page.extract_text()
                
                return text.strip()
                
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            return ""
    
    def preprocess_text(self, text: str) -> str:
        """
        Clean and preprocess extracted text.
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep essential punctuation
        text = re.sub(r'[^\w\s\.\,\-\@\(\)\+]', ' ', text)
        
        # Normalize common separators
        text = re.sub(r'[\|\•\-\*]', '', text)
        
        return text.strip()
    
    def store_structured_data(self, pdf_path: str) -> Dict[str, Any]:
        """
        Extract and store structured data from resume PDF.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing structured resume data
        """
        # Extract raw text
        raw_text = self.extract_text_from_pdf(pdf_path)
        
        if not raw_text:
            return {"error": "Failed to extract text from PDF"}
        
        # Preprocess text
        processed_text = self.preprocess_text(raw_text)
        
        # Store structured data
        structured_data = {
            "file_path": pdf_path,
            "raw_text": raw_text,
            "processed_text": processed_text,
            "extraction_status": "success",
            "text_length": len(processed_text),
            "word_count": len(processed_text.split())
        }
        
        self.extracted_data[pdf_path] = structured_data
        return structured_data
    
    def get_stored_data(self, pdf_path: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve stored data for a specific PDF.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Stored structured data or None
        """
        return self.extracted_data.get(pdf_path, None)
    
    def get_all_stored_data(self) -> Dict[str, Dict[str, Any]]:
        """
        Get all stored resume data.
        
        Returns:
            Dictionary of all stored resume data
        """
        return self.extracted_data.copy()