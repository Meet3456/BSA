category_keywords = {
    "ATM": ["ATM", "ATL", "ATW"],
    "IMPS": ["IMPS"],
    "NEFT": ["NEFT"],
    "RTGS": ["RTGS"],
    "UPI": ["UPI", "UPIM"],  # can separate UPIM for UPI Mandates
    "bank_transfer": ["ib transfer"],
}

type_keywords = {
    "billpay": ["BILLPAY", "Autopay"],
    # "emi": ["EMI"],
    # "Auto Transactions": ["ACH", "ECS", "BULK POSTING"],,
    "ECS" : ["ECS", "ACH", "BULK POSTING"],
    "Cash Deposit": ["CASH DEP"],
    "Interest": ["INTEREST"],
    # "Internal Payment" : [],
    "Loan": ["LOAN", "FINEMI", "BAJAJFIN", "HDBFINANCIAL"],
    "Return" : ["RETURN", "Bounce"],
    "Penalty" : ["PENALTY", "RETURN CHARGES"],
    "Charges" : ["CHG", "CHARGE"],
    "salary": ["SALARY", "Salary", "salary"],
    "Cheque": ["CHEQUE", "CHQ"],
    "cc": [],
    "rent": ["Rent"],
    "monthly": ["monthly management fee", "monthly account"],
    "overdraft": ["overdraft service"],
    "fee": ["fee immediate", "fee - instant money"],
    "commodity": ["Fuel Purchase"],

}
negation_keywords = {
    "atm": ["fees", "charges", 'fee'],
}
