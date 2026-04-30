import pandas as pd
from .categorizer import categorize_transactions
from .financial_health import calculate_health_score
from .behavior_analyzer import analyze_behavior
from .predictor import predict_trends

def process_csv(filepath):
    """
    Reads the CSV, processes transactions, and returns a compiled insights dictionary.
    Expected CSV columns: Date, Description, Amount
    """
    df = pd.read_csv(filepath)
    
    # Standardize column names
    df.columns = [col.strip().lower() for col in df.columns]
    
    # Required columns check
    required = ['date', 'description', 'amount']
    if not all(col in df.columns for col in required):
        raise ValueError(f"CSV must contain {required} columns. Found: {list(df.columns)}")
        
    # Data cleaning
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
    df = df.dropna(subset=['date', 'description', 'amount'])
    
    if df.empty:
        raise ValueError("No valid data found in CSV.")
    
    # Categorize
    df = categorize_transactions(df)
    
    # Handle income/expense signs
    # Typically, Amount < 0 are expenses, Amount > 0 are income.
    income_df = df[df['amount'] > 0]
    expense_df = df[df['amount'] < 0].copy()
    expense_df['amount'] = expense_df['amount'].abs() # Work with positive amounts for easier grouping

    # If all amounts are positive, user might have just uploaded expenses.
    if expense_df.empty:
        expense_df = df.copy()
        income_df = pd.DataFrame(columns=df.columns)
        
    total_spending = expense_df['amount'].sum()
    total_income = income_df['amount'].sum() if not income_df.empty else 0
    savings_estimate = total_income - total_spending if total_income > 0 else 0
    
    # Chart Data
    category_spending = expense_df.groupby('category')['amount'].sum().round(2).to_dict()
    
    # Monthly trend
    expense_df['month'] = expense_df['date'].dt.to_period('M').astype(str)
    monthly_trend = expense_df.groupby('month')['amount'].sum().round(2).to_dict()
    
    # Daily trend (for bar chart)
    daily_trend = expense_df.groupby(expense_df['date'].dt.date)['amount'].sum().round(2).to_dict()
    # Convert dates to strings
    daily_trend = {str(k): v for k, v in daily_trend.items()}
    
    # Core logic modules
    health_score = calculate_health_score(total_spending, total_income, savings_estimate)
    insights = analyze_behavior(expense_df)
    predictions = predict_trends(expense_df, monthly_trend)
    
    return {
        "dashboard": {
            "total_spending": round(total_spending, 2),
            "savings_estimate": round(savings_estimate, 2),
            "total_income": round(total_income, 2)
        },
        "health_score": health_score,
        "charts": {
            "pie_chart": category_spending,
            "line_chart": monthly_trend,
            "bar_chart": daily_trend
        },
        "insights": insights,
        "predictions": predictions
    }
