import pandas as pd

def predict_trends(expense_df, monthly_trend):
    """
    Predict future spending and provide warnings.
    """
    predictions = {
        "end_of_month_spending": 0,
        "savings_trend": "Neutral",
        "warnings": []
    }
    
    if expense_df.empty:
        return predictions
        
    # Estimate end of month
    current_month = expense_df['date'].dt.month.max()
    current_year = expense_df['date'].dt.year.max()
    
    current_month_data = expense_df[(expense_df['date'].dt.month == current_month) & (expense_df['date'].dt.year == current_year)]
    
    if not current_month_data.empty:
        days_in_month = pd.Period(f'{current_year}-{current_month}').days_in_month
        max_date = current_month_data['date'].dt.day.max()
        
        current_spending = current_month_data['amount'].sum()
        
        if max_date > 0 and max_date < days_in_month:
            daily_avg = current_spending / max_date
            projected = daily_avg * days_in_month
            predictions['end_of_month_spending'] = round(projected, 2)
            
            # Simple warning rule: if projected is more than 20% higher than current
            if projected > (current_spending * 1.2) and projected > 100:
                 predictions['warnings'].append(f"Warning: Projected to spend ${projected:.2f} by end of the month based on current run rate.")
        else:
             predictions['end_of_month_spending'] = round(current_spending, 2)
             
    # Savings trend (comparing last two months of spending if available)
    if len(monthly_trend) >= 2:
        months = sorted(list(monthly_trend.keys()))
        last_month_spending = monthly_trend[months[-2]]
        this_month_spending = monthly_trend[months[-1]]
        
        # If spending is lower this month, savings trend is increasing (assuming flat income)
        if this_month_spending < last_month_spending:
            predictions['savings_trend'] = "Increasing"
        elif this_month_spending > last_month_spending:
            predictions['savings_trend'] = "Decreasing"
            
    return predictions
