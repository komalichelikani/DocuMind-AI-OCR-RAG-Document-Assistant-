import re

def clean_text(text: str) -> str:
    """
    Cleans raw OCR and native text by removing control characters,
    normalizing spacing, and tidying up newlines.
    """
    if not text:
        return ""
    
    # Normalize line endings
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    
    # Remove control/non-printable characters (keep tabs and newlines)
    text = "".join(ch for ch in text if ord(ch) >= 32 or ch in ['\n', '\t'])
    
    # Collapsing multiple tabs/spaces on lines while maintaining structure
    lines = []
    for line in text.split('\n'):
        # Replace multiple spaces or tabs with a single space
        line = re.sub(r'[ \t]+', ' ', line).strip()
        # Filter out minor artifacts like lone punctuation lines if any,
        # but keep standard text lines
        lines.append(line)
        
    cleaned_text = '\n'.join(lines)
    
    # Remove triple or more consecutive newlines
    cleaned_text = re.sub(r'\n{3,}', '\n\n', cleaned_text)
    
    return cleaned_text.strip()
