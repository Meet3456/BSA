category_keywords = {
    "ATM": ["ATM"],
    "bank transfer": ["bank transfer", "transfer"],
}

type_keywords = {
    "billpay": ["billpay", "autopay"],
    "Cash Deposit": ["cash dep"],
    "Interest": ["interest"],
    "Loan": ["loan"],
    "Return": ["return", "bounce"],
    "Penalty": ["penalty", "return charges"],
    "Charges": ["CHG", "charge"],
    "salary": ["salary", "BACS"],
    "wages": ["wages", "payroll"],
    "Cheque": ["cheque", "CHQ"],
    "cc": ["credit card"],
    "rent": ["rent"],
    "monthly": ["monthly management fee", "monthly account"],
    "overdraft": ["overdraft service"],
    "fee": ["fee"],
    "commodity": ["fuel purchase"],
    "Returned Transaction": [
        "bounced payment",
        "direct debit reversal",
        "internet banking transfer from",
        "returned dd",
        "returned loan",
        "reversal",
        "unpaid",
        "unpaid dd",
        "unpaid direct debit"
    ],
    "Transfer Transaction": [
        "company transfer",
        "funds transfer",
        "internet transfer",
        "optional ft",
        "transfer from",
        "transfer from pot"
    ]
}

negation_keywords = {
    "atm": ["fees", "charges", 'fee'],
    "bank_transfer": ["fee", "charge"],
    "salary": ["deduction", "tax"]
}
