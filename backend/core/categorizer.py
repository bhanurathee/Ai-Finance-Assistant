from .nlu_service import analyze_description, init_nlu

def categorize_transactions(df):
    """
    Categorizes descriptions into: Food, Transport, Shopping, Bills, Entertainment, Others
    """
    categories = {
        'Food': ['restaurant', 'cafe', 'mcdonalds', 'kfc', 'starbucks', 'grocery', 'supermarket', 'food', 'pizza', 'burger', 'lunch', 'dinner', 'breakfast'],
        'Transport': ['uber', 'lyft', 'taxi', 'gas', 'fuel', 'shell', 'transit', 'train', 'metro', 'flight', 'airline', 'subway'],
        'Shopping': ['amazon', 'walmart', 'target', 'clothing', 'zara', 'h&m', 'nike', 'apple', 'store', 'mall', 'shoes'],
        'Bills': ['electric', 'water', 'internet', 'comcast', 'verizon', 'att', 'rent', 'mortgage', 'insurance', 'utility', 'phone'],
        'Entertainment': ['netflix', 'spotify', 'movie', 'cinema', 'steam', 'game', 'concert', 'ticket', 'hulu', 'disney']
    }
    
    def fallback_category(desc):
        desc_lower = str(desc).lower()
        for cat, keywords in categories.items():
            if any(keyword in desc_lower for keyword in keywords):
                return cat
        return 'Others'
        
    init_nlu()
    
    # Optimization: Only ask NLU for unique descriptions
    unique_descriptions = df['description'].unique()
    nlu_cache = {}
    
    for desc in unique_descriptions:
        nlu_label = analyze_description(desc)
        if nlu_label:
            label = nlu_label.lower()
            if 'food' in label or 'dining' in label or 'restaurant' in label:
                nlu_cache[desc] = 'Food'
            elif 'travel' in label or 'automotive' in label or 'transport' in label:
                nlu_cache[desc] = 'Transport'
            elif 'shopping' in label or 'style' in label:
                nlu_cache[desc] = 'Shopping'
            elif 'finance' in label or 'energy' in label or 'utilities' in label:
                nlu_cache[desc] = 'Bills'
            elif 'art' in label or 'entertainment' in label or 'sports' in label:
                nlu_cache[desc] = 'Entertainment'
            else:
                nlu_cache[desc] = fallback_category(desc)
        else:
            nlu_cache[desc] = fallback_category(desc)
            
    df['category'] = df['description'].apply(lambda x: nlu_cache.get(x, 'Others'))
    return df
