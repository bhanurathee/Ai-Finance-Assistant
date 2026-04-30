from flask import Blueprint, request, jsonify, session
from .db import save_document, get_all_documents
from .auth import login_required
import datetime

goals_bp = Blueprint('goals', __name__)

@goals_bp.route('/api/goals', methods=['GET'])
@login_required
def get_goals():
    user_id = session.get('user', {}).get('sub')
    docs = get_all_documents("financial_goals", user_id=user_id)
    return jsonify(docs), 200

@goals_bp.route('/api/goals/evaluate', methods=['POST'])
@login_required
def evaluate_goal():
    user_id = session.get('user', {}).get('sub')
    data = request.json
    if not data or 'goal_amount' not in data or 'target_months' not in data:
        return jsonify({"error": "Please provide goal_amount and target_months"}), 400
        
    try:
        goal_amount = float(data['goal_amount'])
        target_months = int(data['target_months'])
        monthly_income = float(data.get('monthly_income', 0))
        current_savings = float(data.get('current_savings', 0)) # Monthly savings rate
    except ValueError:
        return jsonify({"error": "Invalid input types."}), 400

    if target_months <= 0:
        return jsonify({"error": "Target months must be greater than 0."}), 400

    if goal_amount <= 0:
        return jsonify({"error": "Goal amount must be greater than 0."}), 400

    required_monthly_savings = goal_amount / target_months

    # Evaluate
    if required_monthly_savings <= current_savings:
        status = "On Track"
        recommendation = f"Great job! You need to save ${required_monthly_savings:.2f}/month to reach this goal, which is within your current monthly savings rate (${current_savings:.2f}/month)."
    elif required_monthly_savings <= (monthly_income * 0.5):
        status = "Needs Adjustment"
        deficit = required_monthly_savings - current_savings
        recommendation = f"You are short by ${deficit:.2f} per month. You need to save ${required_monthly_savings:.2f}/month. Consider reviewing your top spending categories to find areas to cut back."
    else:
        status = "Unrealistic"
        recommendation = f"This goal requires saving ${required_monthly_savings:.2f}/month, which seems very high compared to your current income. Consider extending the timeframe."

    goal_doc = {
        "goal_name": data.get('goal_name', 'Untitled Goal'),
        "goal_amount": goal_amount,
        "target_months": target_months,
        "status": status,
        "required_monthly_savings": required_monthly_savings,
        "recommendation": recommendation,
        "created_at": datetime.datetime.now().isoformat()
    }
    save_document("financial_goals", goal_doc, user_id=user_id)

    return jsonify(goal_doc), 200
