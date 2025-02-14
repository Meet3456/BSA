# Only shorter keywords (len < 4) are case sensitive


category_keywords = {
    "ATM": ["ATM", "ATL", "ATW"],
    "IMPS": ["IMPS"],
    "NEFT": ["NEFT"],
    "RTGS": ["RTGS"],
    "UPI": ["UPI", "UPIM"],  # can separate UPIM for UPI Mandates
    "bank_transfer": ["ib transfer"],
}

type_keywords = {
    "salary": [
        # Exact matches
        "salary",
        "salaries",
        # Common formats and variations
        r"\bSAL\b",  # Matches standalone "SAL"
        r"\bSALARY\b",  # Matches standalone "SALARY"
        r"\bSALARIES\b",  # Matches standalone "SALARIES"
        r"\bSAL\b\s+-\s+\b[A-Z]+\b",  # Matches "SAL" followed by a hyphen and uppercase letters (e.g., SAL-JAN)
        r"\bSAL\b\s+\w{3,}\b",  # Matches "SAL" followed by three or more characters (e.g., SAL-JANUARY)
        # Common patterns with context
        r"\bSAL(?:ARY)?\b.*\b\w{3,}\b",  # Matches "SAL" or "SALARY" followed by three or more characters (e.g., SAL JANUARY)
        # Specific formats and variations
        r"\bSAL(?:ARY)?\b\s+\d{2}\b",  # Matches "SAL" or "SALARY" followed by two digits (e.g., SALARY 23)
        r"\bSAL(?:ARY)?\b.*\b\d{2}\b",  # Matches "SAL" or "SALARY" followed by two digits (e.g., SALARY 23)
        # Matches "SAL-" followed by any characters
        r"\bSAL-\b.*",  # Matches "SAL-" followed by any characters
    ],
    "billpay": ["BILLPAY", "Autopay"],
    # "emi": ["EMI"],
    # "Auto Transactions": ["ACH", "ECS", "BULK POSTING"],,
    "ECS": ["ECS", "ACH", "BULK POSTING"],
    "Insurance": ["PMSBY", "Insurance"],
    "Cash Deposit": ["CASH DEP"],
    "Interest": ["INTEREST"],
    # "Internal Payment" : [],
    "Loan": [
        "LOAN",
        "FINEMI",
        "BAJAJFIN",
        "HDBFINANCIAL",
        "ln pmt",
        "ln repay",
        "instalment",
        "installment",
        "mortgage",
        "EMI",
    ],
    "Return": ["RETURN"],
    "Bounce": ["Bounce", "NSF"],
    "Penalty": ["PENALTY", "RETURN CHARGES"],
    "Charges": ["CHG", "CHARGE"],
    "POS": ["Mastercard", "VISA"],
    "cc": ["credit card", "CC", "CCB", "card repayment"],
    "rent": ["Rent"],
    "monthly": ["monthly management fee", "monthly account"],
    "overdraft": ["overdraft"],
    "fee": ["fee immediate", "fee - instant money"],
    "commodity": ["Fuel Purchase"],
}
negation_keywords = {
    "ATM": ["fees", "charges", "fee"],
}
