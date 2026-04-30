from flask import Blueprint, request, jsonify

advisor_bp = Blueprint('advisor', __name__)

@advisor_bp.route('/api/advisor', methods=['POST'])
def purchase_advisor():
    data = request.json
    if not data or 'price' not in data:
        return jsonify({"error": "Please provide a price"}), 400
        
    try:
        price = float(data['price'])
        monthly_income = float(data.get('monthly_income', 0))
        current_savings = float(data.get('current_savings', 0))
    except ValueError:
        return jsonify({"error": "Invalid input type. Must be numbers."}), 400
    
    # Logic
    if monthly_income > 0:
        ratio = price / monthly_income
        if ratio > 0.3:
            recommendation = "Not recommended"
            reason = f"This purchase is >30% of your monthly income (${monthly_income:.2f})."
        elif ratio > 0.1:
            recommendation = "Risky"
            reason = "This is a significant purchase >10% of income. Ensure it fits your budget."
        else:
            recommendation = "Recommended"
            reason = "This purchase seems affordable within your income level."
    elif current_savings > 0:
         ratio = price / current_savings
         if ratio > 0.5:
             recommendation = "Not recommended"
             reason = "This would consume more than half your savings."
         else:
             recommendation = "Risky"
             reason = "Since no income was provided, using savings. Ensure you really need this."
    else:
        # Default rules when no context is provided
        if price > 500:
            recommendation = "Risky"
            reason = "Large purchase detected. Consider waiting 24 hours."
        else:
            recommendation = "No clear data"
            reason = "Please provide your income or savings for a better recommendation, but it seems like a moderate purchase."
            
    return jsonify({
        "recommendation": recommendation,
        "reason": reason
    }), 200
