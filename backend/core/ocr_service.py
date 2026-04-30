import pytesseract
from PIL import Image
import re
from .nlu_service import analyze_description, init_nlu

def scan_receipt(image_path):
    """
    Extracts text from an image, finds the Vendor name and Total amount.
    """
    try:
        # 1. Run OCR
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        if not lines:
            return {"error": "Could not extract any text from the image."}
            
        # 2. Extract Vendor Name (usually the first line that looks like a name)
        vendor = "Unknown Vendor"
        for line in lines:
            if re.search(r'[a-zA-Z]{3,}', line) and len(line) > 3:
                vendor = line
                break
                
        # 3. Extract Total Amount
        total_amount = 0.0
        amounts = []
        
        # Regex to find numbers like 12.34 or $12.34
        amount_pattern = re.compile(r'\$?\s*(\d+\.\d{2})')
        
        for line in lines:
            matches = amount_pattern.findall(line)
            for match in matches:
                try:
                    amounts.append(float(match))
                except ValueError:
                    pass
                    
        if amounts:
            # The total is usually the largest number on the receipt
            total_amount = max(amounts)
            
        # 4. Use NLU to categorize the Vendor
        init_nlu()
        nlu_label = analyze_description(vendor)
        category = 'Others'
        
        if nlu_label:
            label = nlu_label.lower()
            if 'food' in label or 'dining' in label or 'restaurant' in label:
                category = 'Food'
            elif 'travel' in label or 'automotive' in label or 'transport' in label:
                category = 'Transport'
            elif 'shopping' in label or 'style' in label:
                category = 'Shopping'
            elif 'finance' in label or 'energy' in label or 'utilities' in label:
                category = 'Bills'
            elif 'art' in label or 'entertainment' in label or 'sports' in label:
                category = 'Entertainment'
                
        return {
            "vendor": vendor,
            "amount": total_amount,
            "category": category
        }
    except Exception as e:
        return {"error": str(e)}
