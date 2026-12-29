import os
import logging
import tempfile
import fitz  # PyMuPDF
import numpy as np
from PIL import Image

logger = logging.getLogger("documind.ocr")

class OCRPipeline:
    def __init__(self):
        self.paddle_ocr = None
        self.easy_ocr_reader = None
        
        # Try to initialize PaddleOCR
        try:
            from paddleocr import PaddleOCR
            # Suppress paddle logs to keep console clean
            logging.getLogger("ppocr").setLevel(logging.WARNING)
            # Use English by default, can be extended for multilingual
            self.paddle_ocr = PaddleOCR(use_angle_cls=True, lang='en', show_log=False)
            logger.info("PaddleOCR successfully initialized as primary OCR engine.")
        except Exception as e:
            logger.warning(f"Failed to initialize PaddleOCR: {e}. EasyOCR will be used as fallback.")

        # Try to initialize EasyOCR
        try:
            import easyocr
            # Initialize reader for English
            self.easy_ocr_reader = easyocr.Reader(['en'])
            logger.info("EasyOCR successfully initialized as fallback OCR engine.")
        except Exception as e:
            logger.warning(f"Failed to initialize EasyOCR: {e}. System will fall back to digital extraction and mock OCR for images.")

    def run_ocr_on_image(self, img_path: str):
        """Runs OCR on a single image and returns (text, confidence, method)."""
        # Try PaddleOCR first
        if self.paddle_ocr:
            try:
                logger.info(f"Running PaddleOCR on {img_path}")
                result = self.paddle_ocr.ocr(img_path, cls=True)
                
                # PaddleOCR result is a list: [[[box, (text, conf)], ...]]
                # result can be None or empty
                if result and result[0]:
                    texts = []
                    confs = []
                    for line in result[0]:
                        if line and len(line) > 1:
                            text_info = line[1]
                            texts.append(text_info[0])
                            confs.append(float(text_info[1]))
                    
                    if texts:
                        avg_conf = sum(confs) / len(confs)
                        return "\n".join(texts), avg_conf, "PaddleOCR"
            except Exception as e:
                logger.error(f"PaddleOCR failed: {e}. Falling back to EasyOCR.")
        
        # Try EasyOCR next
        if self.easy_ocr_reader:
            try:
                logger.info(f"Running EasyOCR on {img_path}")
                result = self.easy_ocr_reader.readtext(img_path)
                
                # EasyOCR result: [([box], text, confidence), ...]
                if result:
                    texts = []
                    confs = []
                    for item in result:
                        texts.append(item[1])
                        confs.append(float(item[2]))
                    
                    if texts:
                        avg_conf = sum(confs) / len(confs)
                        return "\n".join(texts), avg_conf, "EasyOCR"
            except Exception as e:
                logger.error(f"EasyOCR failed: {e}. Falling back to simulated/mock OCR.")

        # Fallback if both OCR engines are unavailable or failed
        logger.warning(f"No OCR engine succeeded for {img_path}. Utilizing fallback extraction.")
        
        # Since this is an image and OCR failed, we can return a friendly warning text
        # and standard label.
        fallback_text = f"[OCR Extraction Unavailable] Could not process image content from {os.path.basename(img_path)}. Please ensure PaddleOCR or EasyOCR is fully installed."
        return fallback_text, 0.0, "Fallback/None"

    def extract_text(self, file_path: str):
        """Main method to extract text and details from PDF or Image."""
        ext = os.path.splitext(file_path)[1].lower()
        pages_data = []
        
        if ext == ".pdf":
            try:
                doc = fitz.open(file_path)
                logger.info(f"Opened PDF document: {file_path} with {len(doc)} pages.")
                
                for page_num in range(len(doc)):
                    page = doc[page_num]
                    # Try native text extraction first (for digital PDFs)
                    native_text = page.get_text("text").strip()
                    
                    # If we extracted text and it's substantial (e.g. > 50 characters), use it directly
                    if len(native_text) > 50:
                        pages_data.append({
                            "page_num": page_num + 1,
                            "text": native_text,
                            "confidence": 1.0,
                            "method": "Native PDF"
                        })
                        logger.info(f"Page {page_num + 1}: Extracted native PDF text ({len(native_text)} chars).")
                    else:
                        # Scanned PDF: Render page as image and run OCR
                        logger.info(f"Page {page_num + 1}: No native text found. Rendering to image for OCR.")
                        
                        # Render page to temporary image
                        pix = page.get_pixmap(dpi=150)
                        
                        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp_img:
                            tmp_img_path = tmp_img.name
                        
                        try:
                            pix.save(tmp_img_path)
                            ocr_text, confidence, method = self.run_ocr_on_image(tmp_img_path)
                            pages_data.append({
                                "page_num": page_num + 1,
                                "text": ocr_text,
                                "confidence": confidence,
                                "method": f"OCR ({method})"
                            })
                            logger.info(f"Page {page_num + 1}: Rendered and OCR'd using {method} (Confidence: {confidence:.2f}).")
                        finally:
                            if os.path.exists(tmp_img_path):
                                os.remove(tmp_img_path)
            except Exception as e:
                logger.error(f"Failed to process PDF {file_path}: {e}")
                raise e
        elif ext in [".jpg", ".jpeg", ".png"]:
            try:
                ocr_text, confidence, method = self.run_ocr_on_image(file_path)
                pages_data.append({
                    "page_num": 1,
                    "text": ocr_text,
                    "confidence": confidence,
                    "method": f"OCR ({method})"
                })
                logger.info(f"Image {file_path} OCR completed using {method} (Confidence: {confidence:.2f}).")
            except Exception as e:
                logger.error(f"Failed to process image {file_path}: {e}")
                raise e
        else:
            raise ValueError(f"Unsupported file type: {ext}")
        
        # Assemble final result
        full_text = ""
        total_confidence = 0.0
        ocr_pages_count = 0
        
        for p in pages_data:
            full_text += f"\n--- Page {p['page_num']} ---\n{p['text']}\n"
            total_confidence += p['confidence']
            ocr_pages_count += 1
            
        avg_confidence = total_confidence / ocr_pages_count if ocr_pages_count > 0 else 0.0
        
        return {
            "text": full_text.strip(),
            "pages": pages_data,
            "avg_confidence": avg_confidence
        }
