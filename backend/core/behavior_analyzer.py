def analyze_behavior(expense_df):
    """
    Analyzes spending behaviors and extracts insights.
    """
    insights = []
    
    if expense_df.empty:
        return ["No expenses recorded."]
        
    total_spending = expense_df['amount'].sum()
    
    # Weekend spending
    weekend_mask = expense_df['date'].dt.dayofweek >= 5
    weekend_spending = expense_df[weekend_mask]['amount'].sum()
    
    if total_spending > 0 and (weekend_spending / total_spending) > 0.4:
        insights.append(f"Weekend overspending detected: You spent ${(weekend_spending):.2f} ({(weekend_spending/total_spending)*100:.1f}%) on weekends.")
        
    # Frequent small expenses
    small_expenses = expense_df[expense_df['amount'] < 20]
    if len(small_expenses) > 10:
        total_small = small_expenses['amount'].sum()
        insights.append(f"You have {len(small_expenses)} small transactions (under $20) totaling ${total_small:.2f}. Consider consolidating small purchases.")
        
    # Top spending category
    if 'category' in expense_df.columns:
        top_cat = expense_df.groupby('category')['amount'].sum().idxmax()
        top_cat_amount = expense_df.groupby('category')['amount'].sum().max()
        insights.append(f"Your highest spending category is '{top_cat}' at ${top_cat_amount:.2f}.")
        
    if len(insights) <= 1:
        insights.append("Your spending habits appear balanced without major red flags.")
        
    return insights
