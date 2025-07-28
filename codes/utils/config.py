#Arguments for Azure OCR
# # Endpoint URL
endpoint = r"https://arya-bsa-generic.cognitiveservices.azure.com/"
# apim_key = "f5528ef2a6054fef88cc67e9dfa80237"
# post_url = endpoint + "formrecognizer/documentModels/prebuilt-layout:analyze?api-version=2023-07-31&stringIndexType=textElements"
port = 9025
no_of_workers = 2

post_url = "https://arya-bsa-uk-1.cognitiveservices.azure.com/formrecognizer/documentModels/prebuilt-layout:analyze?api-version=2023-07-31&stringIndexType=textElements"
apim_key = "6dyEmHWhqL9mkK3tpvWVkl9egj30xVeutGADzMIV9pPGRvxx3nPWJQQJ99BFACmepeSXJ3w3AAALACOGNoTP"


#Arguments for OpenAI API
openapi_key = "b8a35357dd9548f1b189810f4048dd1e"
# openai.api_base = "https://arya-openai.openai.azure.com/"
# openai.api_type = "azure"
# openai.api_version = "2022-12-01"
# deployment_name = "model_001"

pratik = True
LOCAL = False

if LOCAL:
    KAFKA_BOOTSTRAP_SERVER = '34.147.184.105:9092'
else:
    KAFKA_BOOTSTRAP_SERVER = 'localhost:9092'


headers_date = ['tran date', 'transaction date', 'date', 'txn date']
headers_date_merged = ['# transaction', '# transaction date', 'date mode**']
headers_particulars = ['particulars', 'transaction particulars', 'description', 'narration', 'transaction details', 'remarks',
                       'transaction remarks', 'details', 'transaction description', 'transactions', 'payment type and details', 'transaction']  # removed transaction from date
headers_particulars_merged = ['particulars chq.no.', 'narration chq/ref no']
headers_debit = ['debit', 'withdrawal amt.', 'withdrawal', 'withdrawals', 'withdrawal (dr)', 'withdrawal(dr)',
                 'debit amount', 'debits', 'payments', 'money out £']
headers_credit = ['credit', 'deposit amt.', 'deposit', 'deposits', 'deposit (cr)', 'deposit(cr)',
                  'credit amount', 'credits', 'money in £']
headers_balance = ['balance £', 'balance', 'closing balance']
headers_amt = ['withdrawal (dr)/ deposit (cr)', 'amount', 'paid in(£) withdrawn(£)', 'paid in(€) withdrawn(£)']
headers_indicator = ['dr/cr', 'cr/dr']
reference_indicator = ['reference']

headers = {'date': headers_date,
           'date_merged': headers_date_merged,
           'particulars': headers_particulars,
           'particulars_merged': headers_particulars_merged,
           'debit': headers_debit,
           'credit': headers_credit,
           'balance': headers_balance,
           'amt': headers_amt,
           'indicator': headers_indicator,
           'reference': reference_indicator}

headers_generalised = {'date': ['date'],
                       'particulars': ['particular', 'narration', 'remark', 'detail', 'descript'],
                       'debit': ['debit', 'withdrawal', 'moneyout', 'paidout'],
                       'credit': ['credit', 'deposit', 'moneyin', 'paidin'],
                       'balance': ['balance'],
                       'amt': ['amount'],
                       'indicator': ['type']}

bank_names = ['absa',
              'fnb', 'first national bank',
              'nedbank',
              'standard bank',
              'capitec'
              ]

headers_lookup = {'tran date': 'date', 'transaction date': 'date', 'date': 'date', 'txn date': 'date',
                  '# transaction': 'date_merged', '# transaction date': 'date_merged', 'date mode**': 'date_merged',
                  'particulars': 'particulars', 'transaction particulars': 'particulars', 'description': 'particulars', 'narration': 'particulars', 
                  'transaction details': 'particulars', 'remarks': 'particulars', 'transaction remarks': 'particulars', 'details': 'particulars',
                  'transaction description': 'particulars', 'transactions': 'particulars', 'payment type and details': 'particulars', 'transaction': 'particulars',
 'particulars chq.no.': 'particulars_merged',
 'narration chq/ref no': 'particulars_merged',
 'debit': 'debit',
 'withdrawal amt.': 'debit',
 'withdrawal': 'debit',
 'withdrawals': 'debit',
 'withdrawal (dr)': 'debit',
 'withdrawal(dr)': 'debit',
 'debit amount': 'debit',
 'debits': 'debit',
 'payments': 'debit',
 'money out £': 'debit',
 'credit': 'credit',
 'deposit amt.': 'credit',
 'deposit': 'credit',
 'deposits': 'credit',
 'deposit (cr)': 'credit',
 'deposit(cr)': 'credit',
 'credit amount': 'credit',
 'credits': 'credit',
 'money in £': 'credit',
 'balance £': 'balance',
 'balance': 'balance',
 'closing balance': 'balance',
 'withdrawal (dr)/ deposit (cr)': 'amt',
 'amount': 'amt',
 'paid in(£) withdrawn(£)': 'amt',
 'paid in(€) withdrawn(£)': 'amt',
 'dr/cr': 'indicator',
 'cr/dr': 'indicator',
 'reference': 'reference'}

headers_lookup_generalised = {
    'date': 'date',
    'particular': 'particulars',
    'narration': 'particulars',
    'remark': 'particulars',
    'detail': 'particulars',
    'descript': 'particulars',
    'debit': 'debit',
    'withdrawal': 'debit',
    'moneyout': 'debit',
    'paidout': 'debit',
    'credit': 'credit',
    'deposit': 'credit',
    'moneyin': 'credit',
    'paidin': 'credit',
    'balance': 'balance',
    'amount': 'amt',
    'type': 'indicator'
}
