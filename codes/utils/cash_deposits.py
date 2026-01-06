import pandas as pd

def calculate_cash_deposit_ratio(df):
    try:
        """
        Calculate ratio of cash deposit credits to total credits.
        
        Parameters:
        df: DataFrame with columns 'par', 'credit'
        
        Returns:
        float: Ratio rounded to 2 decimal places
        """
        # Filter for credit transactions
        credits_df = df[df['credit'].notna()] 
        
        # Get cash deposit credits
        cash_deposit_credits = credits_df[
            credits_df['particulars'].str.contains('cash deposits', case=False, na=False)
        ]['credit'].sum()
        
        # Get total credits
        total_credits = credits_df['credit'].sum()
        
        # Calculate and return ratio
        if total_credits == 0:
            return 0.0
        
        ratio = (cash_deposit_credits / total_credits) * 100
        return round(ratio, 2)
    except Exception as e:
        print(f"Error while calculating cash deposits {e}")
        return 0.0
    
def calculate_negative_days(daily_balances):
    try:
        """
        Calculate number of days with negative OD balance.
        
        Parameters:
        df: DataFrame with 'od_balance' column
        
        Returns:
        int: Number of days where od_balance < 0
        """
        daily_balances_df = pd.DataFrame(daily_balances)
        negative_days = len(daily_balances_df[daily_balances_df['od_balance'] < 0])
        return negative_days
    except Exception as e:
        print(f"Error while calculating negative days")
        return 0
    
def check_single_revenue_source(df):
    try:
        """
        Check if all credit transactions come from a single source.
        
        Parameters:
        df: DataFrame with 'credit' and 'par' columns
        
        Returns:
        bool: True if all credits have the same particular (single revenue source), False otherwise
        """
        # Filter for credit transactions only
        credits = df[df['credit'].notna()]
        
        # Check if there's only 1 unique particular
        return credits['particulars'].nunique() == 1
    except Exception as e:
        print(f"Error while calculating check_single_revenue_source")
        return False
    
