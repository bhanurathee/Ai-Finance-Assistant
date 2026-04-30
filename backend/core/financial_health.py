def calculate_health_score(total_spending, total_income, savings_estimate):
    """
    Calculate a simple financial health score (0-100) and label
    """
    score = 50
    label = "Moderate"
    
    if total_income > 0:
        savings_ratio = savings_estimate / total_income
        if savings_ratio >= 0.20:
            score = min(100, int(50 + (savings_ratio * 100)))
            label = "Good"
        elif savings_ratio >= 0.05:
            score = int(40 + (savings_ratio * 100))
            label = "Moderate"
        else:
            score = max(0, int(savings_ratio * 100)) if savings_ratio > 0 else 20
            label = "Risky"
            
        # Overspending check
        if total_spending > total_income:
            score = max(0, score - 30)
            label = "Risky"
            
    else:
        # Default fallback
        score = 50
        label = "Moderate (No income data)"
        
    return {
        "score": score,
        "label": label
    }
