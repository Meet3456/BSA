from pymongo import MongoClient
from loguru import logger

client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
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

default_company_keywords_substring =  ["FND"]

# default_company_keywords = ["ABC Finance", "ABF", "ABN Ambro", "Access Commercial Finance", "Aldermore", "Allicia Bank",
#                              "Amazon Lending", "Amicus", "Amigo", "Amplifi Capital", "Asto", "Aurora Capital", "BEF",
#                              "Bizcap UK","Bizcap", "Bizlend", "BNP Paribas", "Boost Capital", "British Business Bank", "Business Loan",
#                              "Capify", "CAPIFYUKLLC", "Capital introduction", "Capital investment", "Capital on Tap", "Card dispute",
#                              "Card fraud refund", "Card Purchase Refund", "Cash Boost", "Cashback", "Catalyst", "Clear Funder", "Clifton",
#                                "Close Bros", "Close Brothers", "Compensate", "Compensation", "Corporation Tax", "Correction", "Credit 4",
#                                  "Credit 4 Business", "Credit Flex", "CREDITFLEXRESERVEDISBURSEMENT", "Crowd Cube", "Crowd2Fund", "Cube Funder",
#                                    "Direct Credit From Nest Pension", "Director loan", "Director loans", "Directors loan", "Dividend", "Donation",
#                                      "Drafty", "DSL Business Finance", "Duplicate", "Edinburgh Alternative Finance Limited", "Equipment Finance",
#                                        "Error", "Ethos", "Evlo Loans", "Excel a Rate", "Expenses", "Fair Business Loans/Fair Finance", "Federal Capital",
#                                          "Ferratum", "Fibr", "Finance", "Finbiz", "FinBri", "First Asset Finance", "Fleximize", "Fleximize Capital",
#                                            "Flexipay", "Float", "From A/C", "Fundable", "Funding 2 Day", "Funding Circle", "Funding Knight",
#                                              "Gable Asset Finance", "Gift", "Go Business Loans", "Got Capital", "Grofast", "Haogen Finance", "Haydock Finance", "Hire purchase", "HMRC", "HMRC COTAX", "HMRC VAT", "In Fund", "Insufficient funds", "Inter Company", "Inter Loan", "Interco loan", "Interest", "Interest Paid After Tax", "Interest Paid Gross", "Investec", "Investment", "Iwoca", "Iwoca Hydrogen", "Iwoca Ozone", "Iwoca Tetra", "JPM Capital", "Just Cash Flow", "Kennet Leasing", "Kingsley", "Kiva", "Kriya", "LBL", "LDF", "Lending Crowd", "Lightspeed", "Liquid Finance", "Little Business Loans", "Loan", "Loan Capital", "Loan repayment", "Lombard", "Love Finance", "MaxCap", "Maximise Capital", "MCL Finance", "Merchant Money", "Momenta", "Money back", "Morley Capital", "Mycashline.co.uk", "Nationwide Finance", "NCF Finance", "New Wave Capital", "Newable", "NON-GBP TRANS FEE", "Nucleus Cash Flow", "OakNorth", "Originations", "Out Fund", "Over payment", "Owed", "Paragon Bank", "Pay off", "PAYE", "Payment in error", "Paypal Funding", "Performance Finance", "Plend", "Portman Commercial Finance", "Quick Capital", "Ratesetter", "Rebate", "Recompense", "Reed Smith", "Refund", "Refunds", "Reimburse", "Reimbursement", "Renaissance", "Repaid", "Repay", "Repayment", "Represented cheque", "Research and Development", "Reserve Account", "Return", "Returned payment", "REWARDS / ref: Monthly Cashback reward", "Salaries", "Salary Account", "Santander Working Capital", "SAPI Group", "Savings Account", "Seedrs", "Sellers Funding", "Share purchase", "Shareholder loan", "Shareholder loans", "Shire Leasing", "Siemens", "Sigma Lending", "Simply Asset Finance", "Simply Business Loans", "Simply Funded", "Skyecap", "Societe General", "Start up loan", "Swiftfund", "Swig Capital", "SWIG Finance", "Swish Fund", "Tenley Capital", "Thames Valley", "The Buyback Service", "This relates to a previous transaction", "Tide Capital", "TIDE PLATFORM LTD", "Time Finance", "TogetherMoney", "Triodos Bank", "Ultimate Finance", "Uncapped", "UNP", "VAT Repay","VAT", "Wage cover", "Wayflyer", "Wesleyan Bank", "White Oak", "Wrong Payment", "Yes Growth","REVERSAL","Liberis",
#                                               "Creditflex","LendingCrowd","Swishfund","creditflexdisbursement","Portman","Nucleus","Playter"]

def refresh_non_true_list():
    db = client["bankStatement"]
    collection_non_true_keywords = db["non_true_keywords_filters"]
    default_company_keywords = list(collection_non_true_keywords.find({}))
    return default_company_keywords

non_true_exception_keywords = [
    "Bibby",
    "Ultimate",
    "Stripe",
    "Advice",
    "Ecapital",
    "YouLend"
]
