import requests
import sys
import json
from pprint import pprint
import json

def send_request(opening_bal, transactions, port=9050):
    url = f"http://0.0.0.0:{port}/balance_calculator"
    
    req_body = {
        "req_id": "test_request",
        "opening_bal": opening_bal,
        "transactions": transactions,
        "ref_id": "123"
    }

    print("\nSending request with opening balance and transactions...")
    response = None  # <-- Fix here
    try:
        response = requests.post(url, json=req_body)
        response.raise_for_status()
        res_json = response.json()
        pprint(res_json)
    except requests.RequestException as e:
        print(f"Request failed: {e}")
        print("Raw response:", response.text if response is not None else "No response")



if __name__ == "__main__":
    # Example input
    opening_bal = 89071.48

    transactions=[
                        {
                            "date": "15 Jan 2024",
                            "particulars": "DWR CYMRU WELSH WA Transfers / Other",
                            "debit": 36.5,
                            "credit": None,
                            "balance": 10482.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jan 2024",
                            "particulars": "AIR PRODUCTS PLC Supplies > Chemicals and Fuels > Air Products",
                            "debit": 208.98,
                            "credit": None,
                            "balance": 10273.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jan 2024",
                            "particulars": "RENTOKIL INITIAL Pension > Employee Pensions > Rentokil Initial",
                            "debit": 226.2,
                            "credit": None,
                            "balance": 10047.13,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jan 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 370.18,
                            "credit": None,
                            "balance": 9676.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jan 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": 8926.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jan 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 857.99,
                            "credit": None,
                            "balance": 8068.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jan 2024",
                            "particulars": "COSTA - COSTA EXPR Food and Drink > Restaurants and Takeaway > Costa",
                            "debit": 931.6,
                            "credit": None,
                            "balance": 7137.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jan 2024",
                            "particulars": "Dagenham enterprisreturn Transfers / Other",
                            "debit": 1000.0,
                            "credit": None,
                            "balance": 6137.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jan 2024",
                            "particulars": "BCARD1594440110124 Transfers / Other",
                            "debit": None,
                            "credit": 2206.94,
                            "balance": 8344.3,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jan 2024",
                            "particulars": "CASH IN P.O. JAN1553 GABALFA A@12:30465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 4326.71,
                            "balance": 12671.01,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jan 2024",
                            "particulars": "AF Blakemore son l28709 Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 11841.43,
                            "credit": None,
                            "balance": 829.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Jan 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 150.0,
                            "balance": 979.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Jan 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 984.25,
                            "credit": None,
                            "balance": -4.67,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Jan 2024",
                            "particulars": "CASH IN P.O. JAN1653 GABALFA A@13:10465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1205.0,
                            "balance": 1200.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Jan 2024",
                            "particulars": "BCARD1594440140124 Transfers / Other",
                            "debit": None,
                            "credit": 1816.89,
                            "balance": 3017.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Jan 2024",
                            "particulars": "BCARD1594440120124 Transfers / Other",
                            "debit": None,
                            "credit": 2368.69,
                            "balance": 5385.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Jan 2024",
                            "particulars": "BCARD1594440130124",
                            "debit": None,
                            "credit": 3237.99,
                            "balance": 8623.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Jan 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 8620.45,
                            "credit": None,
                            "balance": 3.45,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Jan 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 259.27,
                            "credit": None,
                            "balance": -255.82,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Jan 2024",
                            "particulars": "CASH IN P.O. JAN1753 GABALFA A@11:02465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 775.0,
                            "balance": 519.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Jan 2024",
                            "particulars": "DINVIN INVESTMENT help Investments",
                            "debit": None,
                            "credit": 800.0,
                            "balance": 1319.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Jan 2024",
                            "particulars": "BCARD1594440150124 Transfers / Other",
                            "debit": None,
                            "credit": 1690.86,
                            "balance": 3010.04,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Jan 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2967.56,
                            "credit": None,
                            "balance": 42.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Jan 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 400.0,
                            "credit": None,
                            "balance": -357.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Jan 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": -1107.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Jan 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 975.0,
                            "credit": None,
                            "balance": -2082.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Jan 2024",
                            "particulars": "BCARD1594440160124 Transfers / Other",
                            "debit": None,
                            "credit": 2100.04,
                            "balance": 17.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Jan 2024",
                            "particulars": "BRACES BAKERY LTD Transfers / Other",
                            "debit": 218.74,
                            "credit": None,
                            "balance": -201.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Jan 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 474.96,
                            "credit": None,
                            "balance": -676.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Jan 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 1200.0,
                            "credit": None,
                            "balance": -1876.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Jan 2024",
                            "particulars": "BCARD1594440170124 Transfers / Other",
                            "debit": None,
                            "credit": 1968.6,
                            "balance": 92.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jan 2024",
                            "particulars": "TESCO PAY AT PUMP CARDIFF 3 Travel Expenditures > Fuel > Tesco Fuel",
                            "debit": 50.01,
                            "credit": None,
                            "balance": 42.41,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jan 2024",
                            "particulars": "BT GROUP PLC Utilities > Internet, TV and Phone > BT",
                            "debit": 66.34,
                            "credit": None,
                            "balance": -23.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jan 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 160.0,
                            "credit": None,
                            "balance": -183.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jan 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 691.0,
                            "credit": None,
                            "balance": -874.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jan 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": -1624.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jan 2024",
                            "particulars": "BCARD ************ 0124 Financial Services > Credit Cards > Barclaycard",
                            "debit": None,
                            "credit": 2300.48,
                            "balance": 675.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jan 2024",
                            "particulars": "BRITISH GAS BUSINE Utilities > Energy > British Gas",
                            "debit": 3002.29,
                            "credit": None,
                            "balance": -2326.74,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jan 2024",
                            "particulars": "CASH IN P.O. JAN2253 GABALFA A@11:57465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 4225.0,
                            "balance": 1898.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Jan 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 444.27,
                            "credit": None,
                            "balance": 1453.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Jan 2024",
                            "particulars": "sgd R39403 Transfers / Other",
                            "debit": 774.0,
                            "credit": None,
                            "balance": 679.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Jan 2024",
                            "particulars": "CASH IN P.O. JAN2353 GABALFA A@12:45465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1550.0,
                            "balance": 2229.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Jan 2024",
                            "particulars": "BCARD1594440190124 Transfers / Other",
                            "debit": None,
                            "credit": 2179.6,
                            "balance": 4409.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Jan 2024",
                            "particulars": "BCARD1594440210124 Transfers / Other",
                            "debit": None,
                            "credit": 2673.46,
                            "balance": 7083.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Jan 2024",
                            "particulars": "BCARD1594440200124 Transfers / Other",
                            "debit": None,
                            "credit": 2688.02,
                            "balance": 9771.07,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Jan 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 9284.95,
                            "credit": None,
                            "balance": 486.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Jan 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 679.08,
                            "credit": None,
                            "balance": -192.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Jan 2024",
                            "particulars": "JK CONVENIENCE STOTRANSFER Transfers / Other",
                            "debit": None,
                            "credit": 1000.0,
                            "balance": 807.04,
                            "matched_company": "J&K CONVENIENCE STORE LIMITED",
                            "similarity_score": 70.17,
                            "is_matched": True
                        },
                        {
                            "date": "24 Jan 2024",
                            "particulars": "CASH IN P.O. JAN2453 GABALFA A@10:47465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1400.0,
                            "balance": 2207.04,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Jan 2024",
                            "particulars": "BCARD1594440220124 Transfers / Other",
                            "debit": None,
                            "credit": 2041.73,
                            "balance": 4248.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Jan 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 4120.5,
                            "credit": None,
                            "balance": 128.27,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Jan 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 644.02,
                            "credit": None,
                            "balance": -515.75,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Jan 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": -1265.75,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Jan 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 935.0,
                            "credit": None,
                            "balance": -2200.75,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Jan 2024",
                            "particulars": "BCARD1594440230124 Transfers / Other",
                            "debit": None,
                            "credit": 2336.44,
                            "balance": 135.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Jan 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 616.92,
                            "credit": None,
                            "balance": -481.23,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Jan 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 626.55,
                            "credit": None,
                            "balance": -1107.78,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Jan 2024",
                            "particulars": "CASH IN P.O. JAN2653 GABALFA A@15:39465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1750.0,
                            "balance": 642.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Jan 2024",
                            "particulars": "BCARD1594440240124 Transfers / Other",
                            "debit": None,
                            "credit": 2270.1,
                            "balance": 2912.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Jan 2024",
                            "particulars": "Jk convenience stoRe Transfers / Other",
                            "debit": 2000.0,
                            "credit": None,
                            "balance": 912.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Jan 2024",
                            "particulars": "BCARD COMMERCIAL Financial Services > Credit Cards > Barclaycard",
                            "debit": 160.29,
                            "credit": None,
                            "balance": 752.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Jan 2024",
                            "particulars": "BIFFA WASTE SERVIC Business Services > Cleaning, Maintenance and Exterminating",
                            "debit": 240.24,
                            "credit": None,
                            "balance": 511.79,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Jan 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 242.82,
                            "credit": None,
                            "balance": 268.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Jan 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": -481.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Jan 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 889.93,
                            "credit": None,
                            "balance": -1370.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Jan 2024",
                            "particulars": "BCARD1594440250124 Transfers / Other",
                            "debit": None,
                            "credit": 2783.77,
                            "balance": 1412.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Jan 2024",
                            "particulars": "CHARGE RECALL S/0-D/D Misc Regular Payments",
                            "debit": 2.5,
                            "credit": None,
                            "balance": 1410.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Jan 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 953.0,
                            "credit": None,
                            "balance": 457.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Jan 2024",
                            "particulars": "BCARD ************ 0124 Financial Services > Credit Cards > Barclaycard",
                            "debit": None,
                            "credit": 2671.72,
                            "balance": 3129.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Jan 2024",
                            "particulars": "BCARD1594440280124 Transfers / Other",
                            "debit": None,
                            "credit": 2935.39,
                            "balance": 6064.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Jan 2024",
                            "particulars": "BCARD1594440270124 Transfers / Other",
                            "debit": None,
                            "credit": 3118.93,
                            "balance": 9183.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Jan 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 17112.52,
                            "credit": None,
                            "balance": -7929.17,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Jan 2024",
                            "particulars": "REVERSAL OF 30-01 AF BLAKEMORE CRED Returned Payments",
                            "debit": None,
                            "credit": 17112.52,
                            "balance": 9183.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Jan 2024",
                            "particulars": "CASH IN HSBC JAN31 CARDIFF ALB @13:10465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 300.0,
                            "balance": 9483.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Jan 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 509.97,
                            "credit": None,
                            "balance": 8973.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Jan 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 1516.96,
                            "credit": None,
                            "balance": 7456.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Jan 2024",
                            "particulars": "CASH IN HSBC JAN31 CARDIFF ALB @13:08465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 1700.0,
                            "balance": 9156.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Jan 2024",
                            "particulars": "BCARD1594440290124 Transfers / Other",
                            "debit": None,
                            "credit": 2522.05,
                            "balance": 11678.47,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Jan 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2526.31,
                            "credit": None,
                            "balance": 9152.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Jan 2024",
                            "particulars": "CASH IN HSBC JAN31 CARDIFF ALB @13:04465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 4000.0,
                            "balance": 13152.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Feb 2024",
                            "particulars": "SHIRE LEASING PLC Financial Services > Equipment Finance > Shire Leasing",
                            "debit": 231.98,
                            "credit": None,
                            "balance": 12920.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 733.69,
                            "credit": None,
                            "balance": 12186.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Feb 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": 11436.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Feb 2024",
                            "particulars": "BCARD1594440300124 Transfers / Other",
                            "debit": None,
                            "credit": 1739.11,
                            "balance": 13175.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Feb 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 219.72,
                            "credit": None,
                            "balance": 12955.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 612.0,
                            "credit": None,
                            "balance": 12343.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Feb 2024",
                            "particulars": "BCARD1594440310124 Transfers / Other",
                            "debit": None,
                            "credit": 2225.52,
                            "balance": 14569.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Feb 2024",
                            "particulars": "CASH IN P.O. FEB0253 GABALFA A@10:55465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 2907.0,
                            "balance": 17476.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Feb 2024",
                            "particulars": "AF Blakemore son l28709 Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 17112.52,
                            "credit": None,
                            "balance": 363.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Feb 2024",
                            "particulars": "TOTAL CHARGES TO 12JAN2024 Transfers / Other",
                            "debit": 241.31,
                            "credit": None,
                            "balance": 122.57,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Feb 2024",
                            "particulars": "UK FUELS LTD Travel Expenditures > Fuel > UK Fuels",
                            "debit": 3.6,
                            "credit": None,
                            "balance": 118.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Feb 2024",
                            "particulars": "Miss Libbie GunsteMiss Libbie Gunste Transfers / Other",
                            "debit": 174.24,
                            "credit": None,
                            "balance": -55.27,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Feb 2024",
                            "particulars": "Miss Z Loderick Wages Wages and Salaries > Wages",
                            "debit": 232.32,
                            "credit": None,
                            "balance": -287.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Feb 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 500.0,
                            "balance": 212.41,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Feb 2024",
                            "particulars": "Tara Driscoll wages Wages and Salaries > Wages",
                            "debit": 666.88,
                            "credit": None,
                            "balance": -454.47,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Feb 2024",
                            "particulars": "Janene Williams wages Wages and Salaries > Wages",
                            "debit": 691.81,
                            "credit": None,
                            "balance": -1146.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Feb 2024",
                            "particulars": "Bernadette driscolwages Transfers / Other",
                            "debit": 708.58,
                            "credit": None,
                            "balance": -1854.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Feb 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": -2604.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Feb 2024",
                            "particulars": "S creedy wages Wages and Salaries > Wages",
                            "debit": 771.08,
                            "credit": None,
                            "balance": -3375.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Feb 2024",
                            "particulars": "Miss E l pursey wages Wages and Salaries > Wages",
                            "debit": 821.05,
                            "credit": None,
                            "balance": -4196.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Feb 2024",
                            "particulars": "LD Mapstone wages Wages and Salaries > Wages",
                            "debit": 841.08,
                            "credit": None,
                            "balance": -5038.07,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 903.24,
                            "credit": None,
                            "balance": -5941.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Feb 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 1000.0,
                            "balance": -4941.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Feb 2024",
                            "particulars": "BCARD1594440010224 Transfers / Other",
                            "debit": None,
                            "credit": 2435.0,
                            "balance": -2506.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Feb 2024",
                            "particulars": "CASH IN P.O. FEB0553 GABALFA A@11:20465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 2603.51,
                            "balance": 97.2,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Feb 2024",
                            "particulars": "CHARGE RECALL S/0-D/D Misc Regular Payments",
                            "debit": 2.5,
                            "credit": None,
                            "balance": 94.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Feb 2024",
                            "particulars": "Mr Timothy D DeansWages Transfers / Other",
                            "debit": 821.05,
                            "credit": None,
                            "balance": -726.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1073.43,
                            "credit": None,
                            "balance": -1799.78,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Feb 2024",
                            "particulars": "Elisha Danielle Dewages Transfers / Other",
                            "debit": 1763.08,
                            "credit": None,
                            "balance": -3562.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Feb 2024",
                            "particulars": "BCARD1594440030224 Transfers / Other",
                            "debit": None,
                            "credit": 2832.6,
                            "balance": -730.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Feb 2024",
                            "particulars": "BCARD1594440040224 Transfers / Other",
                            "debit": None,
                            "credit": 2853.39,
                            "balance": 2123.13,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Feb 2024",
                            "particulars": "BCARD1594440020224 Transfers / Other",
                            "debit": None,
                            "credit": 2981.3,
                            "balance": 5104.43,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Feb 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 13315.67,
                            "credit": None,
                            "balance": -8211.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Feb 2024",
                            "particulars": "REVERSAL OF 06-02 AF BLAKEMORE CRED Returned Payments",
                            "debit": None,
                            "credit": 13315.67,
                            "balance": 5104.43,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Feb 2024",
                            "particulars": "SUBWAY 64617 MembuLambourne Hu Food and Drink > Restaurants and Takeaway > Subway",
                            "debit": 15.78,
                            "credit": None,
                            "balance": 5088.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Feb 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 514.85,
                            "credit": None,
                            "balance": 4573.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Feb 2024",
                            "particulars": "Rajender singh lone Transfers / Other",
                            "debit": 983.87,
                            "credit": None,
                            "balance": 3589.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Feb 2024",
                            "particulars": "BCARD1594440050224 Transfers / Other",
                            "debit": None,
                            "credit": 1848.84,
                            "balance": 5438.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2551.77,
                            "credit": None,
                            "balance": 2887.0,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Feb 2024",
                            "particulars": "NEST Pension > Employee Pensions > NEST",
                            "debit": 214.89,
                            "credit": None,
                            "balance": 2672.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Feb 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 650.0,
                            "credit": None,
                            "balance": 2022.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Feb 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": 1272.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 753.57,
                            "credit": None,
                            "balance": 518.54,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Feb 2024",
                            "particulars": "BCARD1594440060224 Transfers / Other",
                            "debit": None,
                            "credit": 2115.11,
                            "balance": 2633.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Feb 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 232.21,
                            "credit": None,
                            "balance": 2401.44,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1243.12,
                            "credit": None,
                            "balance": 1158.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Feb 2024",
                            "particulars": "BCARD1594440070224 Transfers / Other",
                            "debit": None,
                            "credit": 2656.2,
                            "balance": 3814.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Feb 2024",
                            "particulars": "CASH IN P.O. FEB09133 STATION @13:15465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 3760.0,
                            "balance": 7574.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Feb 2024",
                            "particulars": "DojoAccessoriesStoLondon Transfers / Other",
                            "debit": 18.0,
                            "credit": None,
                            "balance": 7556.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Feb 2024",
                            "particulars": "BARCLAYCARD Financial Services > Credit Cards > Barclaycard",
                            "debit": 227.82,
                            "credit": None,
                            "balance": 7328.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Feb 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": 6578.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1544.96,
                            "credit": None,
                            "balance": 5033.74,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Feb 2024",
                            "particulars": "BCARD1594440080224 Transfers / Other",
                            "debit": None,
                            "credit": 2558.44,
                            "balance": 7592.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Feb 2024",
                            "particulars": "LENDINGCROWD Transfers / Other",
                            "debit": 2691.37,
                            "credit": None,
                            "balance": 4900.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Feb 2024",
                            "particulars": "CASH IN P.O. FEB12133 STATION @11:44465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 3162.47,
                            "balance": 8063.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Feb 2024",
                            "particulars": "HMRC E VAT Tax > VAT > HMRC VAT",
                            "debit": 4892.3,
                            "credit": None,
                            "balance": 3170.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 525.08,
                            "credit": None,
                            "balance": 2645.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Feb 2024",
                            "particulars": "JK CONVENIENCE STOTRANSFER Transfers / Other",
                            "debit": None,
                            "credit": 1000.0,
                            "balance": 3645.9,
                            "matched_company": "J&K CONVENIENCE STORE LIMITED",
                            "similarity_score": 70.17,
                            "is_matched": True
                        },
                        {
                            "date": "13 Feb 2024",
                            "particulars": "CASH IN P.O. FEB1353 GABALFA A@14:26465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 2325.0,
                            "balance": 5970.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Feb 2024",
                            "particulars": "BCARD ************ 0224 Financial Services > Credit Cards > Barclaycard",
                            "debit": None,
                            "credit": 2378.01,
                            "balance": 8348.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Feb 2024",
                            "particulars": "BCARD1594440110224 Transfers / Other",
                            "debit": None,
                            "credit": 2482.48,
                            "balance": 10831.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Feb 2024",
                            "particulars": "BCARD1594440100224 Transfers / Other",
                            "debit": None,
                            "credit": 3003.73,
                            "balance": 13835.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Feb 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 13575.69,
                            "credit": None,
                            "balance": 259.43,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Feb 2024",
                            "particulars": "CHARGE RECALL S/0-D/D Misc Regular Payments",
                            "debit": 2.5,
                            "credit": None,
                            "balance": 256.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Feb 2024",
                            "particulars": "DWR CYMRU WELSH WA Transfers / Other",
                            "debit": 36.5,
                            "credit": None,
                            "balance": 220.43,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Feb 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 134.11,
                            "credit": None,
                            "balance": 86.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Feb 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 379.19,
                            "credit": None,
                            "balance": -292.87,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Feb 2024",
                            "particulars": "REVERSAL OF 14-02 COSTA - COSTA EXPR Food and Drink > Restaurants and Takeaway > Costa",
                            "debit": None,
                            "credit": 796.37,
                            "balance": 503.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Feb 2024",
                            "particulars": "COSTA - COSTA EXPR Food and Drink > Restaurants and Takeaway > Costa",
                            "debit": 796.37,
                            "credit": None,
                            "balance": -292.87,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Feb 2024",
                            "particulars": "DINVIN INVESTMENT help Investments",
                            "debit": None,
                            "credit": 1100.0,
                            "balance": 807.13,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Feb 2024",
                            "particulars": "BCARD1594440120224 Transfers / Other",
                            "debit": None,
                            "credit": 1782.0,
                            "balance": 2589.13,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1854.94,
                            "credit": None,
                            "balance": 734.19,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Feb 2024",
                            "particulars": "AIR PRODUCTS PLC Supplies > Chemicals and Fuels > Air Products",
                            "debit": 64.73,
                            "credit": None,
                            "balance": 669.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Feb 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 681.17,
                            "credit": None,
                            "balance": -11.71,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Feb 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": -761.71,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 836.05,
                            "credit": None,
                            "balance": -1597.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Feb 2024",
                            "particulars": "BCARD1594440130224 Transfers / Other",
                            "debit": None,
                            "credit": 1782.96,
                            "balance": 185.2,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Feb 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 222.24,
                            "credit": None,
                            "balance": -37.04,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Feb 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 261.86,
                            "credit": None,
                            "balance": -298.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Feb 2024",
                            "particulars": "DINVIN INVESTMENT help Investments",
                            "debit": None,
                            "credit": 500.0,
                            "balance": 201.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 539.96,
                            "credit": None,
                            "balance": -338.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Feb 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 1300.0,
                            "credit": None,
                            "balance": -1638.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Feb 2024",
                            "particulars": "BCARD1594440140224 Transfers / Other",
                            "debit": None,
                            "credit": 1903.48,
                            "balance": 264.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Feb 2024",
                            "particulars": "WELCOME BREAK KFC MEMBURY SOUTH Food and Drink > Restaurants and Takeaway > Welcome Break",
                            "debit": 18.96,
                            "credit": None,
                            "balance": 245.66,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 451.91,
                            "credit": None,
                            "balance": -206.25,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Feb 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": -956.25,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Feb 2024",
                            "particulars": "BCARD1594440150224 Transfers / Other",
                            "debit": None,
                            "credit": 1709.31,
                            "balance": 753.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Feb 2024",
                            "particulars": "PAYPOINT HEAD OFFI Payment Services > PayPoint",
                            "debit": None,
                            "credit": 9.3,
                            "balance": 762.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Feb 2024",
                            "particulars": "BT GROUP PLC Utilities > Internet, TV and Phone > BT",
                            "debit": 65.94,
                            "credit": None,
                            "balance": 696.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Feb 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 160.0,
                            "credit": None,
                            "balance": 536.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Feb 2024",
                            "particulars": "BCARD1594440160224 Transfers / Other",
                            "debit": None,
                            "credit": 1743.18,
                            "balance": 2279.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Feb 2024",
                            "particulars": "BCARD1594440180224 Transfers / Other",
                            "debit": None,
                            "credit": 1840.54,
                            "balance": 4120.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Feb 2024",
                            "particulars": "BCARD ************ 0224 Financial Services > Credit Cards > Barclaycard",
                            "debit": None,
                            "credit": 2769.14,
                            "balance": 6889.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Feb 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 4038.7,
                            "credit": None,
                            "balance": 2850.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Feb 2024",
                            "particulars": "WELCOME BREAK KFC MEMBURY SOUTH Food and Drink > Restaurants and Takeaway > Welcome Break",
                            "debit": 15.58,
                            "credit": None,
                            "balance": 2835.0,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Feb 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 144.33,
                            "credit": None,
                            "balance": 2690.67,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Feb 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 528.72,
                            "credit": None,
                            "balance": 2161.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Feb 2024",
                            "particulars": "CASH IN P.O. FEB2153 GABALFA A@12:49465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1535.0,
                            "balance": 3696.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Feb 2024",
                            "particulars": "BCARD1594440190224 Transfers / Other",
                            "debit": None,
                            "credit": 2247.23,
                            "balance": 5944.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2355.12,
                            "credit": None,
                            "balance": 3589.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Feb 2024",
                            "particulars": "BESTWAY WHOLESALE SOUTHALL Supplies > Food, Drink and Catering > Bestway",
                            "debit": 2763.16,
                            "credit": None,
                            "balance": 825.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Feb 2024",
                            "particulars": "CHARGE RECALL S/0-D/D Misc Regular Payments",
                            "debit": 2.5,
                            "credit": None,
                            "balance": 823.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Feb 2024",
                            "particulars": "CLOSE-SHIELD INS Insurance > General Insurance",
                            "debit": 254.1,
                            "credit": None,
                            "balance": 569.3,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Feb 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": -180.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 978.67,
                            "credit": None,
                            "balance": -1159.37,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Feb 2024",
                            "particulars": "BCARD1594440200224 Transfers / Other",
                            "debit": None,
                            "credit": 1807.22,
                            "balance": 647.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Feb 2024",
                            "particulars": "BRITISH GAS BUSINE Utilities > Energy > British Gas",
                            "debit": 3100.21,
                            "credit": None,
                            "balance": -2452.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Feb 2024",
                            "particulars": "REVERSAL OF 22-02 BRITISH GAS BUSINE Returned Payments",
                            "debit": None,
                            "credit": 3100.21,
                            "balance": 647.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Feb 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 224.29,
                            "credit": None,
                            "balance": 423.56,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1128.28,
                            "credit": None,
                            "balance": -704.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Feb 2024",
                            "particulars": "CASH IN P.O. FEB2353 GABALFA A@11:44465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1500.0,
                            "balance": 795.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Feb 2024",
                            "particulars": "BCARD1594440210224 Transfers / Other",
                            "debit": None,
                            "credit": 2390.97,
                            "balance": 3186.25,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Feb 2024",
                            "particulars": "EG GREGGS STOCK BLACKBURN Food and Drink > Restaurants and Takeaway > Greggs",
                            "debit": 10.55,
                            "credit": None,
                            "balance": 3175.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Feb 2024",
                            "particulars": "BIFFA WASTE SERVIC Business Services > Cleaning, Maintenance and Exterminating",
                            "debit": 240.24,
                            "credit": None,
                            "balance": 2935.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Feb 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": 2185.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1510.1,
                            "credit": None,
                            "balance": 675.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Feb 2024",
                            "particulars": "CASH IN P.O. FEB2653 GABALFA A@12:08465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1727.0,
                            "balance": 2402.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Feb 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 1800.0,
                            "credit": None,
                            "balance": 602.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Feb 2024",
                            "particulars": "BCARD1594440220224 Transfers / Other",
                            "debit": None,
                            "credit": 2636.3,
                            "balance": 3238.66,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Feb 2024",
                            "particulars": "BESTWAY WHOLESALE SOUTHALL Supplies > Food, Drink and Catering > Bestway",
                            "debit": 3150.0,
                            "credit": None,
                            "balance": 88.66,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Feb 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 200.0,
                            "credit": None,
                            "balance": -111.34,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 391.45,
                            "credit": None,
                            "balance": -502.79,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Feb 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 735.88,
                            "credit": None,
                            "balance": -1238.67,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Feb 2024",
                            "particulars": "sgd Cl22667 Transfers / Other",
                            "debit": 820.35,
                            "credit": None,
                            "balance": -2059.02,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Feb 2024",
                            "particulars": "CASH IN P.O. FEB2753 GABALFA A@14:24465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 1300.0,
                            "balance": -759.02,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Feb 2024",
                            "particulars": "BCARD1594440230224 Transfers / Other",
                            "debit": None,
                            "credit": 1852.57,
                            "balance": 1093.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Feb 2024",
                            "particulars": "BCARD ************ 0224 Financial Services > Credit Cards > Barclaycard",
                            "debit": None,
                            "credit": 2621.59,
                            "balance": 3715.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Feb 2024",
                            "particulars": "BCARD1594440240224 Transfers / Other",
                            "debit": None,
                            "credit": 2791.03,
                            "balance": 6506.17,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Feb 2024",
                            "particulars": "SUBWAY 64617 MembuLambourne Hu Food and Drink > Restaurants and Takeaway > Subway",
                            "debit": 15.48,
                            "credit": None,
                            "balance": 6490.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Feb 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 200.0,
                            "credit": None,
                            "balance": 6290.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Feb 2024",
                            "particulars": "FAIR DEAL CASH & CSOUTHALL Transfers / Other",
                            "debit": 322.92,
                            "credit": None,
                            "balance": 5967.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Feb 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 542.05,
                            "credit": None,
                            "balance": 5425.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Feb 2024",
                            "particulars": "CASH IN P.O. FEB2853 GABALFA A@13:09465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 917.0,
                            "balance": 6342.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Feb 2024",
                            "particulars": "BCARD1594440260224 Transfers / Other",
                            "debit": None,
                            "credit": 2028.24,
                            "balance": 8370.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Feb 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 2400.0,
                            "credit": None,
                            "balance": 5970.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2487.58,
                            "credit": None,
                            "balance": 3483.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Feb 2024",
                            "particulars": "BESTWAY WHOLESALE SOUTHALL Supplies > Food, Drink and Catering > Bestway",
                            "debit": 3454.05,
                            "credit": None,
                            "balance": 29.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Feb 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 50.0,
                            "balance": 79.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Feb 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": -670.67,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Feb 2024",
                            "particulars": "CASH IN P.O. FEB2953 GABALFA A@11:58465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 971.5,
                            "balance": 300.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Feb 2024",
                            "particulars": "BCARD COMMERCIAL Financial Services > Credit Cards > Barclaycard",
                            "debit": 1301.66,
                            "credit": None,
                            "balance": -1000.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Feb 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1626.48,
                            "credit": None,
                            "balance": -2627.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Feb 2024",
                            "particulars": "BCARD1594440270224 Transfers / Other",
                            "debit": None,
                            "credit": 2645.02,
                            "balance": 17.71,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Mar 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 165.79,
                            "credit": None,
                            "balance": -148.08,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Mar 2024",
                            "particulars": "SHIRE LEASING PLC Financial Services > Equipment Finance > Shire Leasing",
                            "debit": 231.98,
                            "credit": None,
                            "balance": -380.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 794.39,
                            "credit": None,
                            "balance": -1174.45,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Mar 2024",
                            "particulars": "BCARD1594440280224 Transfers / Other",
                            "debit": None,
                            "credit": 2233.41,
                            "balance": 1058.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Mar 2024",
                            "particulars": "CASH IN P.O. MAR0253 GABALFA A@10:14465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 2424.75,
                            "balance": 3483.71,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Mar 2024",
                            "particulars": "UK FUELS LTD Travel Expenditures > Fuel > UK Fuels",
                            "debit": 3.6,
                            "credit": None,
                            "balance": 3480.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Mar 2024",
                            "particulars": "FAIR DEAL CASH & CSOUTHALL Transfers / Other",
                            "debit": 229.01,
                            "credit": None,
                            "balance": 3251.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 487.5,
                            "credit": None,
                            "balance": 2763.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Mar 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": 2013.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Mar 2024",
                            "particulars": "BCARD1594440290224 Transfers / Other",
                            "debit": None,
                            "credit": 2262.77,
                            "balance": 4276.37,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Mar 2024",
                            "particulars": "BRITISH GAS BUSINE Utilities > Energy > British Gas",
                            "debit": 3100.21,
                            "credit": None,
                            "balance": 1176.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Mar 2024",
                            "particulars": "BESTWAY WHOLESALE SOUTHALL Supplies > Food, Drink and Catering > Bestway",
                            "debit": 3231.63,
                            "credit": None,
                            "balance": -2055.47,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "PAYPOINT HEAD OFFI Payment Services > PayPoint",
                            "debit": None,
                            "credit": 14.33,
                            "balance": -2041.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "Miss Libbie GunsteMiss Libbie Gunste Transfers / Other",
                            "debit": 137.2,
                            "credit": None,
                            "balance": -2178.34,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "TOTAL CHARGES TO 12FEB2024 Transfers / Other",
                            "debit": 158.82,
                            "credit": None,
                            "balance": -2337.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "Miss Z Loderick Wages Wages and Salaries > Wages",
                            "debit": 216.4,
                            "credit": None,
                            "balance": -2553.56,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 366.3,
                            "credit": None,
                            "balance": -2919.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "CASH IN P.O. MAR0553 GABALFA A@14:18465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 670.0,
                            "balance": -2249.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "Mr Timothy D DeansWages Transfers / Other",
                            "debit": 671.0,
                            "credit": None,
                            "balance": -2920.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "Janene Williams wages Wages and Salaries > Wages",
                            "debit": 701.01,
                            "credit": None,
                            "balance": -3621.87,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "S creedy wages Wages and Salaries > Wages",
                            "debit": 708.56,
                            "credit": None,
                            "balance": -4330.43,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "Bernadette driscolwages Transfers / Other",
                            "debit": 708.56,
                            "credit": None,
                            "balance": -5038.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "LD Mapstone wages Wages and Salaries > Wages",
                            "debit": 811.05,
                            "credit": None,
                            "balance": -5850.04,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "Miss E l pursey wages Wages and Salaries > Wages",
                            "debit": 821.05,
                            "credit": None,
                            "balance": -6671.09,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "Elisha Danielle Dewages Transfers / Other",
                            "debit": 1763.28,
                            "credit": None,
                            "balance": -8434.37,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "CASH IN P.O. MAR0553 GABALFA A@10:04465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1971.28,
                            "balance": -6463.09,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "BCARD1594440030324 Transfers / Other",
                            "debit": None,
                            "credit": 2267.14,
                            "balance": -4195.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "BCARD1594440010324 Transfers / Other",
                            "debit": None,
                            "credit": 2411.06,
                            "balance": -1784.89,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Mar 2024",
                            "particulars": "BCARD1594440020324 Transfers / Other",
                            "debit": None,
                            "credit": 2864.59,
                            "balance": 1079.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Mar 2024",
                            "particulars": "SUBWAY 64617 MembuLambourne Hu Food and Drink > Restaurants and Takeaway > Subway",
                            "debit": 14.88,
                            "credit": None,
                            "balance": 1064.82,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Mar 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 517.43,
                            "credit": None,
                            "balance": 547.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Mar 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 546.15,
                            "credit": None,
                            "balance": 1.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Mar 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 883.3,
                            "credit": None,
                            "balance": -882.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Mar 2024",
                            "particulars": "CASH IN P.O. MAR0653 GABALFA A@13:26465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1362.83,
                            "balance": 480.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Mar 2024",
                            "particulars": "BCARD1594440040324 Transfers / Other",
                            "debit": None,
                            "credit": 2036.92,
                            "balance": 2517.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2233.02,
                            "credit": None,
                            "balance": 284.67,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Mar 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 450.0,
                            "balance": 734.67,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Mar 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": -15.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1197.0,
                            "credit": None,
                            "balance": -1212.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Mar 2024",
                            "particulars": "BCARD1594440050324 Transfers / Other",
                            "debit": None,
                            "credit": 1235.63,
                            "balance": 23.3,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Mar 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 205.42,
                            "credit": None,
                            "balance": -182.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Mar 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 450.0,
                            "credit": None,
                            "balance": -632.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1341.27,
                            "credit": None,
                            "balance": -1973.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Mar 2024",
                            "particulars": "BCARD1594440060324 Transfers / Other",
                            "debit": None,
                            "credit": 2231.89,
                            "balance": 258.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Mar 2024",
                            "particulars": "NEST Pension > Employee Pensions > NEST",
                            "debit": 202.49,
                            "credit": None,
                            "balance": 56.01,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Mar 2024",
                            "particulars": "BARCLAYCARD Financial Services > Credit Cards > Barclaycard",
                            "debit": 215.3,
                            "credit": None,
                            "balance": -159.29,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Mar 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": -909.29,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Mar 2024",
                            "particulars": "Rajender singh l Transfers / Other",
                            "debit": 838.67,
                            "credit": None,
                            "balance": -1747.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1059.96,
                            "credit": None,
                            "balance": -2807.92,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Mar 2024",
                            "particulars": "BCARD1594440070324 Transfers / Other",
                            "debit": None,
                            "credit": 2373.21,
                            "balance": -434.71,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Mar 2024",
                            "particulars": "LENDINGCROWD Transfers / Other",
                            "debit": 2691.37,
                            "credit": None,
                            "balance": -3126.08,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Mar 2024",
                            "particulars": "CASH IN P.O. MAR1153 GABALFA A@10:07465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 4100.0,
                            "balance": 973.92,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Mar 2024",
                            "particulars": "WELCOME BREAK-MEMBMEMORY SOUTH Food and Drink > Restaurants and Takeaway > Welcome Break",
                            "debit": 19.75,
                            "credit": None,
                            "balance": 954.17,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Mar 2024",
                            "particulars": "WELCOME BREAK-MEMBLAMBOURNE Food and Drink > Restaurants and Takeaway > Welcome Break",
                            "debit": 20.78,
                            "credit": None,
                            "balance": 933.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Mar 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 320.39,
                            "credit": None,
                            "balance": 613.0,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1039.74,
                            "credit": None,
                            "balance": -426.74,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Mar 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 1605.04,
                            "credit": None,
                            "balance": -2031.78,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Mar 2024",
                            "particulars": "BCARD1594440100324 Transfers / Other",
                            "debit": None,
                            "credit": 2098.8,
                            "balance": 67.02,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Mar 2024",
                            "particulars": "BCARD ************ 0324 Financial Services > Credit Cards > Barclaycard",
                            "debit": None,
                            "credit": 2141.22,
                            "balance": 2208.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Mar 2024",
                            "particulars": "BCARD1594440090324 Transfers / Other",
                            "debit": None,
                            "credit": 2771.64,
                            "balance": 4979.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Mar 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 517.09,
                            "credit": None,
                            "balance": 4462.79,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Mar 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 650.59,
                            "credit": None,
                            "balance": 3812.2,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Mar 2024",
                            "particulars": "BCARD1594440110324 Transfers / Other",
                            "debit": None,
                            "credit": 2015.61,
                            "balance": 5827.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2370.62,
                            "credit": None,
                            "balance": 3457.19,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Mar 2024",
                            "particulars": "DWR CYMRU WELSH WA Transfers / Other",
                            "debit": 36.5,
                            "credit": None,
                            "balance": 3420.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Mar 2024",
                            "particulars": "CLOSE-SHIELD INS Insurance > General Insurance",
                            "debit": 254.1,
                            "credit": None,
                            "balance": 3166.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Mar 2024",
                            "particulars": "COSTA - COSTA EXPR Food and Drink > Restaurants and Takeaway > Costa",
                            "debit": 735.3,
                            "credit": None,
                            "balance": 2431.29,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Mar 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": 1681.29,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 983.37,
                            "credit": None,
                            "balance": 697.92,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Mar 2024",
                            "particulars": "BCARD1594440120324 Transfers / Other",
                            "debit": None,
                            "credit": 1965.43,
                            "balance": 2663.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Mar 2024",
                            "particulars": "CASH IN P.O. MAR1453 GABALFA A@11:19465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 2620.0,
                            "balance": 5283.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Mar 2024",
                            "particulars": "AIR PRODUCTS PLC Supplies > Chemicals and Fuels > Air Products",
                            "debit": 209.03,
                            "credit": None,
                            "balance": 5074.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Mar 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 223.37,
                            "credit": None,
                            "balance": 4850.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 683.04,
                            "credit": None,
                            "balance": 4167.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Mar 2024",
                            "particulars": "CASH IN P.O. MAR1553 GABALFA A@11:02465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1344.0,
                            "balance": 5511.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Mar 2024",
                            "particulars": "BCARD1594440130324 Transfers / Other",
                            "debit": None,
                            "credit": 2196.86,
                            "balance": 7708.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Mar 2024",
                            "particulars": "EG GREGGS STOCK BLACKBURN Food and Drink > Restaurants and Takeaway > Greggs",
                            "debit": 1.8,
                            "credit": None,
                            "balance": 7706.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Mar 2024",
                            "particulars": "EG GREGGS STOCK BLACKBURN Food and Drink > Restaurants and Takeaway > Greggs",
                            "debit": 7.1,
                            "credit": None,
                            "balance": 7699.87,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Mar 2024",
                            "particulars": "WELCOME BREAK KFC MEMBURY NORTH Food and Drink > Restaurants and Takeaway > Welcome Break",
                            "debit": 19.56,
                            "credit": None,
                            "balance": 7680.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Mar 2024",
                            "particulars": "ESSO HEATHROW NORTLONDON Travel Expenditures > Fuel > Esso",
                            "debit": 80.05,
                            "credit": None,
                            "balance": 7600.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Mar 2024",
                            "particulars": "FAIR DEAL CASH & CSOUTHALL Transfers / Other",
                            "debit": 632.23,
                            "credit": None,
                            "balance": 6968.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Mar 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": 6218.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Mar 2024",
                            "particulars": "ALL DRINKS CASH CAHARROW Transfers / Other",
                            "debit": 844.55,
                            "credit": None,
                            "balance": 5373.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1039.72,
                            "credit": None,
                            "balance": 4333.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Mar 2024",
                            "particulars": "BCARD1594440140324 Transfers / Other",
                            "debit": None,
                            "credit": 2139.62,
                            "balance": 6473.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Mar 2024",
                            "particulars": "BESTWAY WHOLESALE SOUTHALL Supplies > Food, Drink and Catering > Bestway",
                            "debit": 2430.48,
                            "credit": None,
                            "balance": 4042.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Mar 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 3258.74,
                            "credit": None,
                            "balance": 784.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 402.35,
                            "credit": None,
                            "balance": 381.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Mar 2024",
                            "particulars": "BCARD1594440150324 Transfers / Other",
                            "debit": None,
                            "credit": 1865.63,
                            "balance": 2247.44,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Mar 2024",
                            "particulars": "BCARD1594440170324 Transfers / Other",
                            "debit": None,
                            "credit": 2738.11,
                            "balance": 4985.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Mar 2024",
                            "particulars": "BCARD ************ 0324 Financial Services > Credit Cards > Barclaycard",
                            "debit": None,
                            "credit": 2949.9,
                            "balance": 7935.45,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Mar 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 7507.03,
                            "credit": None,
                            "balance": 428.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Mar 2024",
                            "particulars": "LEIGH DELAMERE S/WWILTSHIRE Transfers / Other",
                            "debit": 7.1,
                            "credit": None,
                            "balance": 421.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Mar 2024",
                            "particulars": "BT GROUP PLC Utilities > Internet, TV and Phone > BT",
                            "debit": 65.94,
                            "credit": None,
                            "balance": 355.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Mar 2024",
                            "particulars": "ESSO HEATHROW NORTLONDON Travel Expenditures > Fuel > Esso",
                            "debit": 82.06,
                            "credit": None,
                            "balance": 273.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Mar 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 160.0,
                            "credit": None,
                            "balance": 113.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Mar 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 200.0,
                            "credit": None,
                            "balance": -86.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Mar 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 335.63,
                            "credit": None,
                            "balance": -422.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Mar 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 432.41,
                            "credit": None,
                            "balance": -854.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Mar 2024",
                            "particulars": "CASH IN P.O. MAR2053 GABALFA A@11:02465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1238.1,
                            "balance": 383.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Mar 2024",
                            "particulars": "BCARD1594440180324 Transfers / Other",
                            "debit": None,
                            "credit": 1737.35,
                            "balance": 2120.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2095.55,
                            "credit": None,
                            "balance": 25.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Mar 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 482.0,
                            "credit": None,
                            "balance": -456.82,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Mar 2024",
                            "particulars": "GOCARDLESS Payment Services > GoCardless",
                            "debit": 750.0,
                            "credit": None,
                            "balance": -1206.82,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Mar 2024",
                            "particulars": "CASH IN P.O. MAR2153 GABALFA A@11:03465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1132.15,
                            "balance": -74.67,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1166.46,
                            "credit": None,
                            "balance": -1241.13,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Mar 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1564.68,
                            "balance": 323.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Mar 2024",
                            "particulars": "LUTHRA + SINGH RAJ Transfers / Other",
                            "debit": None,
                            "credit": 100.0,
                            "balance": 423.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Mar 2024",
                            "particulars": "Rajender singh Re Transfers / Other",
                            "debit": 100.0,
                            "credit": None,
                            "balance": 323.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Mar 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 214.86,
                            "credit": None,
                            "balance": 108.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 580.75,
                            "credit": None,
                            "balance": -472.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Mar 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1778.78,
                            "balance": 1306.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Mar 2024",
                            "particulars": "CASH IN P.O. MAR2253 GABALFA A@12:26465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1802.55,
                            "balance": 3109.27,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Mar 2024",
                            "particulars": "BRITISH GAS BUSINE Utilities > Energy > British Gas",
                            "debit": 2766.93,
                            "credit": None,
                            "balance": 342.34,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Mar 2024",
                            "particulars": "AF Blakemore son l28709 Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 13315.67,
                            "credit": None,
                            "balance": -12973.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Mar 2024",
                            "particulars": "365 BUSINESS FINAN Financial Services > Loans > 365 Business Finance",
                            "debit": None,
                            "credit": 55000.0,
                            "balance": 42026.67,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Mar 2024",
                            "particulars": "Costa express 64058 Food and Drink > Restaurants and Takeaway > Costa",
                            "debit": 796.37,
                            "credit": None,
                            "balance": 41230.3,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Mar 2024",
                            "particulars": "AK MALHOTRA Family Transfers / Other",
                            "debit": 19500.0,
                            "credit": None,
                            "balance": 21730.3,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Mar 2024",
                            "particulars": "EG GREGGS STOCK BLACKBURN Food and Drink > Restaurants and Takeaway > Greggs",
                            "debit": 8.3,
                            "credit": None,
                            "balance": 21722.0,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Mar 2024",
                            "particulars": "MCDONALDS CALDICOT Food and Drink > Restaurants and Takeaway > McDonalds",
                            "debit": 15.4,
                            "credit": None,
                            "balance": 21706.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Mar 2024",
                            "particulars": "ESSO HEATHROW NORTLONDON Travel Expenditures > Fuel > Esso",
                            "debit": 81.52,
                            "credit": None,
                            "balance": 21625.08,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Mar 2024",
                            "particulars": "RIGHT PRICE (WHOLEHAYES Equipment > Office and Commercial Furniture > Right Price Furniture",
                            "debit": 138.6,
                            "credit": None,
                            "balance": 21486.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Mar 2024",
                            "particulars": "BIFFA WASTE SERVIC Business Services > Cleaning, Maintenance and Exterminating",
                            "debit": 300.3,
                            "credit": None,
                            "balance": 21186.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Mar 2024",
                            "particulars": "S.G.D. SECURITY LTCARDIFF Business Services > Security Services",
                            "debit": 393.6,
                            "credit": None,
                            "balance": 20792.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Mar 2024",
                            "particulars": "RIGHT PRICE (WHOLEHAYES Equipment > Office and Commercial Furniture > Right Price Furniture",
                            "debit": 778.9,
                            "credit": None,
                            "balance": 20013.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 793.75,
                            "credit": None,
                            "balance": 19219.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Mar 2024",
                            "particulars": "GREEN LION DISTRIBHAYES Transfers / Other",
                            "debit": 1108.99,
                            "credit": None,
                            "balance": 18110.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Mar 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1969.09,
                            "balance": 20080.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Mar 2024",
                            "particulars": "DinVin investment Help back Investments",
                            "debit": 2400.0,
                            "credit": None,
                            "balance": 17680.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Mar 2024",
                            "particulars": "DHAMECHA CASH & CAHAYES Transfers / Other",
                            "debit": 8825.3,
                            "credit": None,
                            "balance": 8854.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Mar 2024",
                            "particulars": "SHELL NORTHOLT RUISLIP Travel Expenditures > Fuel > Shell",
                            "debit": 14.5,
                            "credit": None,
                            "balance": 8840.23,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 598.84,
                            "credit": None,
                            "balance": 8241.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Mar 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 630.32,
                            "credit": None,
                            "balance": 7611.07,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Mar 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1832.25,
                            "balance": 9443.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Mar 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1862.39,
                            "balance": 11305.71,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Mar 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2402.77,
                            "balance": 13708.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Mar 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 706.35,
                            "credit": None,
                            "balance": 13002.13,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Mar 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 1315.85,
                            "credit": None,
                            "balance": 11686.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Mar 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1742.52,
                            "balance": 13428.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2029.13,
                            "credit": None,
                            "balance": 11399.67,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Mar 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1149.57,
                            "credit": None,
                            "balance": 10250.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Mar 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1528.51,
                            "balance": 11778.61,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Apr 2024",
                            "particulars": "SUBWAY 64617 MembuLambourne Hu Food and Drink > Restaurants and Takeaway > Subway",
                            "debit": 8.59,
                            "credit": None,
                            "balance": 11770.02,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Apr 2024",
                            "particulars": "EG GREGGS STOCK BLACKBURN Food and Drink > Restaurants and Takeaway > Greggs",
                            "debit": 8.9,
                            "credit": None,
                            "balance": 11761.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Apr 2024",
                            "particulars": "QUINTON LOW FUEL PQUINTON Travel Expenditures > Fuel",
                            "debit": 66.15,
                            "credit": None,
                            "balance": 11694.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Apr 2024",
                            "particulars": "MOUNT NEMRUT RESTASMETHWICK Transfers / Other",
                            "debit": 199.45,
                            "credit": None,
                            "balance": 11495.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Apr 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 208.83,
                            "credit": None,
                            "balance": 11286.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Apr 2024",
                            "particulars": "SHIRE LEASING PLC Financial Services > Equipment Finance > Shire Leasing",
                            "debit": 231.98,
                            "credit": None,
                            "balance": 11054.71,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Apr 2024",
                            "particulars": "RIGHT PRICE (WHOLEHAYES Equipment > Office and Commercial Furniture > Right Price Furniture",
                            "debit": 300.35,
                            "credit": None,
                            "balance": 10754.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Apr 2024",
                            "particulars": "GREEN LION DISTRIBHAYES Transfers / Other",
                            "debit": 615.79,
                            "credit": None,
                            "balance": 10138.57,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 937.96,
                            "credit": None,
                            "balance": 9200.61,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Apr 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 966.6,
                            "credit": None,
                            "balance": 8234.01,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Apr 2024",
                            "particulars": "BCARD COMMERCIAL Financial Services > Credit Cards > Barclaycard",
                            "debit": 1450.78,
                            "credit": None,
                            "balance": 6783.23,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1750.67,
                            "balance": 8533.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Apr 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 1777.89,
                            "credit": None,
                            "balance": 6756.01,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Apr 2024",
                            "particulars": "DHAMECHA FOODS LTDHAYES Food and Drink > Supermarket",
                            "debit": 2994.16,
                            "credit": None,
                            "balance": 3761.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Apr 2024",
                            "particulars": "DEBIT INTEREST TO 12MAR2024 Bank Charges > Interest Charge",
                            "debit": 1.1,
                            "credit": None,
                            "balance": 3760.75,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Apr 2024",
                            "particulars": "TOTAL CHARGES TO 12MAR2024 Transfers / Other",
                            "debit": 94.52,
                            "credit": None,
                            "balance": 3666.23,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Apr 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 473.35,
                            "credit": None,
                            "balance": 3192.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 575.0,
                            "credit": None,
                            "balance": 2617.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1796.05,
                            "balance": 4413.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1963.93,
                            "balance": 6377.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2127.52,
                            "balance": 8505.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2299.27,
                            "balance": 10804.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2361.18,
                            "balance": 13165.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Apr 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 208.79,
                            "credit": None,
                            "balance": 12957.04,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1397.79,
                            "balance": 14354.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 5178.35,
                            "credit": None,
                            "balance": 9176.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Apr 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 213.54,
                            "credit": None,
                            "balance": 8962.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Apr 2024",
                            "particulars": "Miss Libbie GunsteMiss Libbie Gunste Transfers / Other",
                            "debit": 300.96,
                            "credit": None,
                            "balance": 8661.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Apr 2024",
                            "particulars": "Miss Z Loderick Wages Wages and Salaries > Wages",
                            "debit": 311.52,
                            "credit": None,
                            "balance": 8350.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Apr 2024",
                            "particulars": "HMRC PAYE/NIC CUMB120PN025793922412 Tax > PAYE > HMRC PAYE",
                            "debit": 360.63,
                            "credit": None,
                            "balance": 7989.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Apr 2024",
                            "particulars": "Bernadette driscolwages Transfers / Other",
                            "debit": 614.78,
                            "credit": None,
                            "balance": 7375.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 620.0,
                            "credit": None,
                            "balance": 6755.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Apr 2024",
                            "particulars": "S creedy wages Wages and Salaries > Wages",
                            "debit": 666.88,
                            "credit": None,
                            "balance": 6088.17,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Apr 2024",
                            "particulars": "Janene Williams wages Wages and Salaries > Wages",
                            "debit": 701.01,
                            "credit": None,
                            "balance": 5387.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Apr 2024",
                            "particulars": "Mr Timothy D DeansWages Transfers / Other",
                            "debit": 721.02,
                            "credit": None,
                            "balance": 4666.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Apr 2024",
                            "particulars": "Miss E l pursey wages Wages and Salaries > Wages",
                            "debit": 821.05,
                            "credit": None,
                            "balance": 3845.09,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Apr 2024",
                            "particulars": "LD Mapstone wages Wages and Salaries > Wages",
                            "debit": 841.06,
                            "credit": None,
                            "balance": 3004.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Apr 2024",
                            "particulars": "Elisha Danielle Dewages Transfers / Other",
                            "debit": 1763.28,
                            "credit": None,
                            "balance": 1240.75,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1799.3,
                            "balance": 3040.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Apr 2024",
                            "particulars": "UK FUELS LTD Travel Expenditures > Fuel > UK Fuels",
                            "debit": 3.6,
                            "credit": None,
                            "balance": 3036.45,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Apr 2024",
                            "particulars": "DELIVEROO LONDON Food and Drink > Restaurants and Takeaway > Deliveroo",
                            "debit": 21.14,
                            "credit": None,
                            "balance": 3015.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Apr 2024",
                            "particulars": "ESSO HEATHROW NORTLONDON Travel Expenditures > Fuel > Esso",
                            "debit": 82.63,
                            "credit": None,
                            "balance": 2932.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 758.87,
                            "credit": None,
                            "balance": 2173.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1929.47,
                            "balance": 4103.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Apr 2024",
                            "particulars": "Taste of AfghanistUxbridge Transfers / Other",
                            "debit": 29.0,
                            "credit": None,
                            "balance": 4074.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 346.75,
                            "credit": None,
                            "balance": 3727.53,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1450.12,
                            "balance": 5177.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1742.98,
                            "balance": 6920.63,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Apr 2024",
                            "particulars": "CASH IN P.O. APR0953 GABALFA A@12:48465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 2000.0,
                            "balance": 8920.63,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Apr 2024",
                            "particulars": "CASH IN P.O. APR0953 GABALFA A@12:47465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 2000.0,
                            "balance": 10920.63,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2427.19,
                            "balance": 13347.82,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Apr 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 5000.0,
                            "credit": None,
                            "balance": 8347.82,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Apr 2024",
                            "particulars": "CASH IN P.O. APR093 PARK PARAD@11:33465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 5000.0,
                            "balance": 13347.82,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Apr 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 11985.03,
                            "credit": None,
                            "balance": 1362.79,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Apr 2024",
                            "particulars": "BARCLAYCARD Financial Services > Credit Cards > Barclaycard",
                            "debit": 221.44,
                            "credit": None,
                            "balance": 1141.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Apr 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 589.8,
                            "credit": None,
                            "balance": 551.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Apr 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 1213.27,
                            "credit": None,
                            "balance": -661.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1673.89,
                            "balance": 1012.17,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Apr 2024",
                            "particulars": "CASH IN P.O. APR1053 GABALFA A@15:24465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 1840.0,
                            "balance": 2852.17,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2007.85,
                            "credit": None,
                            "balance": 844.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Apr 2024",
                            "particulars": "TESCO PAY AT PUMP CARDIFF 3 Travel Expenditures > Fuel > Tesco Fuel",
                            "debit": 83.83,
                            "credit": None,
                            "balance": 760.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Apr 2024",
                            "particulars": "NEST Pension > Employee Pensions > NEST",
                            "debit": 208.33,
                            "credit": None,
                            "balance": 552.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 805.02,
                            "credit": None,
                            "balance": -252.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Apr 2024",
                            "particulars": "CASH IN P.O. APR1153 GABALFA A@12:09465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1656.0,
                            "balance": 1403.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2103.83,
                            "balance": 3506.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Apr 2024",
                            "particulars": "LENDINGCROWD Transfers / Other",
                            "debit": 2691.37,
                            "credit": None,
                            "balance": 815.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Apr 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 218.34,
                            "credit": None,
                            "balance": 597.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 755.31,
                            "credit": None,
                            "balance": -158.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1912.85,
                            "balance": 1754.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Apr 2024",
                            "particulars": "DWR CYMRU WELSH WA Transfers / Other",
                            "debit": 36.5,
                            "credit": None,
                            "balance": 1718.3,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Apr 2024",
                            "particulars": "RENTOKIL INITIAL Pension > Employee Pensions > Rentokil Initial",
                            "debit": 226.2,
                            "credit": None,
                            "balance": 1492.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Apr 2024",
                            "particulars": "CLOSE-SHIELD INS Insurance > General Insurance",
                            "debit": 254.1,
                            "credit": None,
                            "balance": 1238.0,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 885.1,
                            "credit": None,
                            "balance": 352.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2144.32,
                            "balance": 2497.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Apr 2024",
                            "particulars": "AIR PRODUCTS PLC Supplies > Chemicals and Fuels > Air Products",
                            "debit": 60.55,
                            "credit": None,
                            "balance": 2436.67,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 204.95,
                            "credit": None,
                            "balance": 2231.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Apr 2024",
                            "particulars": "CASH IN P.O. APR16133 STATION @12:30465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1000.0,
                            "balance": 3231.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Apr 2024",
                            "particulars": "CASH IN P.O. APR16133 STATION @12:28465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 2000.0,
                            "balance": 5231.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2037.82,
                            "balance": 7269.54,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2040.24,
                            "balance": 9309.78,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2827.09,
                            "balance": 12136.87,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Apr 2024",
                            "particulars": "CASH IN P.O. APR16133 STATION @12:27465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 3000.0,
                            "balance": 15136.87,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Apr 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 11973.66,
                            "credit": None,
                            "balance": 3163.21,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Apr 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 630.71,
                            "credit": None,
                            "balance": 2532.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Apr 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 1119.48,
                            "credit": None,
                            "balance": 1413.02,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1539.4,
                            "credit": None,
                            "balance": -126.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1706.89,
                            "balance": 1580.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 497.73,
                            "credit": None,
                            "balance": 1082.78,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2084.15,
                            "balance": 3166.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 27.05,
                            "credit": None,
                            "balance": 3139.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Apr 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 223.24,
                            "credit": None,
                            "balance": 2916.64,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Apr 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 1250.0,
                            "credit": None,
                            "balance": 1666.64,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2105.45,
                            "balance": 3772.09,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Apr 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 1250.0,
                            "balance": 5022.09,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Apr 2024",
                            "particulars": "BT GROUP PLC Utilities > Internet, TV and Phone > BT",
                            "debit": 71.16,
                            "credit": None,
                            "balance": 4950.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Apr 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 160.0,
                            "credit": None,
                            "balance": 4790.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 323.85,
                            "credit": None,
                            "balance": 4467.08,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Apr 2024",
                            "particulars": "BPO COLLECTIONS HMARDROSSAN Transfers / Other",
                            "debit": 548.78,
                            "credit": None,
                            "balance": 3918.3,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1740.77,
                            "balance": 5659.07,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Apr 2024",
                            "particulars": "BRITISH GAS BUSINE Utilities > Energy > British Gas",
                            "debit": 2894.37,
                            "credit": None,
                            "balance": 2764.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 92.07,
                            "credit": None,
                            "balance": 2672.63,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Apr 2024",
                            "particulars": "CASH IN P.O. APR2353 GABALFA A@11:33465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 966.2,
                            "balance": 3638.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1743.55,
                            "balance": 5382.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Apr 2024",
                            "particulars": "CASH IN P.O. APR2353 GABALFA A@11:29465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 2000.0,
                            "balance": 7382.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2069.76,
                            "balance": 9452.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Apr 2024",
                            "particulars": "CASH IN P.O. APR233 PARK PARAD@11:38465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 2700.0,
                            "balance": 12152.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Apr 2024",
                            "particulars": "CASH IN P.O. APR2353 GABALFA A@11:28465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 3000.0,
                            "balance": 15152.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 3156.79,
                            "balance": 18308.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Apr 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 18267.27,
                            "credit": None,
                            "balance": 41.66,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Apr 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 599.27,
                            "credit": None,
                            "balance": -557.61,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Apr 2024",
                            "particulars": "JK CONVENIENCE STOTRANSFER Transfers / Other",
                            "debit": None,
                            "credit": 1700.0,
                            "balance": 1142.39,
                            "matched_company": "J&K CONVENIENCE STORE LIMITED",
                            "similarity_score": 70.17,
                            "is_matched": True
                        },
                        {
                            "date": "24 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1867.71,
                            "balance": 3010.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2192.4,
                            "credit": None,
                            "balance": 817.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Apr 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 431.08,
                            "credit": None,
                            "balance": 386.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Apr 2024",
                            "particulars": "DHAMECHA FOODS LTDHAYES Food and Drink > Supermarket",
                            "debit": 666.03,
                            "credit": None,
                            "balance": -279.41,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 727.73,
                            "credit": None,
                            "balance": -1007.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1728.28,
                            "balance": 721.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Apr 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 212.34,
                            "credit": None,
                            "balance": 508.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 437.79,
                            "credit": None,
                            "balance": 71.01,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1991.86,
                            "balance": 2062.87,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Apr 2024",
                            "particulars": "BCARD COMMERCIAL Financial Services > Credit Cards > Barclaycard",
                            "debit": 23.11,
                            "credit": None,
                            "balance": 2039.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Apr 2024",
                            "particulars": "BIFFA WASTE SERVIC Business Services > Cleaning, Maintenance and Exterminating",
                            "debit": 240.24,
                            "credit": None,
                            "balance": 1799.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 967.83,
                            "credit": None,
                            "balance": 831.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2368.8,
                            "balance": 3200.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Apr 2024",
                            "particulars": "CASH IN P.O. APR2953 GABALFA A@14:16465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 6000.0,
                            "balance": 9200.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Apr 2024",
                            "particulars": "EG GREGGS STOCK BLACKBURN Food and Drink > Restaurants and Takeaway > Greggs",
                            "debit": 3.55,
                            "credit": None,
                            "balance": 9196.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Apr 2024",
                            "particulars": "TESCO PAY AT PUMP CARDIFF 3 Travel Expenditures > Fuel > Tesco Fuel",
                            "debit": 68.67,
                            "credit": None,
                            "balance": 9128.27,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Apr 2024",
                            "particulars": "RIGHT PRICE (WHOLEHAYES Equipment > Office and Commercial Furniture > Right Price Furniture",
                            "debit": 220.21,
                            "credit": None,
                            "balance": 8908.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Apr 2024",
                            "particulars": "GREEN LION DISTRIBHAYES Transfers / Other",
                            "debit": 619.8,
                            "credit": None,
                            "balance": 8288.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Apr 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 678.12,
                            "credit": None,
                            "balance": 7610.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Apr 2024",
                            "particulars": "DHAMECHA FOODS LTDHAYES Food and Drink > Supermarket",
                            "debit": 1009.53,
                            "credit": None,
                            "balance": 6600.61,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1964.35,
                            "balance": 8564.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2390.32,
                            "balance": 10955.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Apr 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2802.01,
                            "balance": 13757.29,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Apr 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 11206.7,
                            "credit": None,
                            "balance": 2550.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 May 2024",
                            "particulars": "SHIRE LEASING PLC Financial Services > Equipment Finance > Shire Leasing",
                            "debit": 231.98,
                            "credit": None,
                            "balance": 2318.61,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 May 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 443.88,
                            "credit": None,
                            "balance": 1874.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 May 2024",
                            "particulars": "Rajender singh lone Transfers / Other",
                            "debit": 1000.0,
                            "credit": None,
                            "balance": 874.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 May 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 1127.47,
                            "credit": None,
                            "balance": -252.74,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1387.09,
                            "credit": None,
                            "balance": -1639.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1742.45,
                            "balance": 102.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 May 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 2000.0,
                            "credit": None,
                            "balance": -1897.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 May 2024",
                            "particulars": "CASH IN P.O. MAY0153 GABALFA A@13:46465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 3330.0,
                            "balance": 1432.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 890.0,
                            "credit": None,
                            "balance": 542.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1850.3,
                            "balance": 2392.92,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 May 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 203.81,
                            "credit": None,
                            "balance": 2189.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 817.1,
                            "credit": None,
                            "balance": 1372.01,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2213.5,
                            "balance": 3585.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 May 2024",
                            "particulars": "CASH IN P.O. MAY0353 GABALFA A@15:15465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 3800.6,
                            "balance": 7386.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 May 2024",
                            "particulars": "TOTAL CHARGES TO 12APR2024 Transfers / Other",
                            "debit": 93.66,
                            "credit": None,
                            "balance": 7292.45,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 May 2024",
                            "particulars": "Miss Libbie GunsteMiss Libbie Gunste Transfers / Other",
                            "debit": 185.6,
                            "credit": None,
                            "balance": 7106.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 May 2024",
                            "particulars": "Miss Z Loderick Wages Wages and Salaries > Wages",
                            "debit": 300.8,
                            "credit": None,
                            "balance": 6806.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 May 2024",
                            "particulars": "HMRC PAYE/NIC CUMB120PN025793922501 Tax > PAYE > HMRC PAYE",
                            "debit": 324.83,
                            "credit": None,
                            "balance": 6481.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 May 2024",
                            "particulars": "Mr Timothy D DeansWages Transfers / Other",
                            "debit": 679.74,
                            "credit": None,
                            "balance": 5801.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 May 2024",
                            "particulars": "Janene Williams wages Wages and Salaries > Wages",
                            "debit": 767.6,
                            "credit": None,
                            "balance": 5033.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 May 2024",
                            "particulars": "Bernadette driscolwages Transfers / Other",
                            "debit": 777.92,
                            "credit": None,
                            "balance": 4255.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 May 2024",
                            "particulars": "S creedy wages Wages and Salaries > Wages",
                            "debit": 777.92,
                            "credit": None,
                            "balance": 3478.04,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 May 2024",
                            "particulars": "Miss E l pursey wages Wages and Salaries > Wages",
                            "debit": 899.39,
                            "credit": None,
                            "balance": 2578.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 May 2024",
                            "particulars": "LD Mapstone wages Wages and Salaries > Wages",
                            "debit": 965.28,
                            "credit": None,
                            "balance": 1613.37,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 May 2024",
                            "particulars": "Elisha Danielle Dewages Transfers / Other",
                            "debit": 1799.08,
                            "credit": None,
                            "balance": -185.71,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 May 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 2000.0,
                            "balance": 1814.29,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 May 2024",
                            "particulars": "LUTHRA + SINGH RAJ Transfers / Other",
                            "debit": None,
                            "credit": 1000.0,
                            "balance": 2814.29,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 May 2024",
                            "particulars": "CHARGE RECALL S/0-D/D Misc Regular Payments",
                            "debit": 2.5,
                            "credit": None,
                            "balance": 2811.79,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 May 2024",
                            "particulars": "UK FUELS LTD Travel Expenditures > Fuel > UK Fuels",
                            "debit": 3.6,
                            "credit": None,
                            "balance": 2808.19,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 May 2024",
                            "particulars": "SUBWAY 64617 MembuLambourne Hu Food and Drink > Restaurants and Takeaway > Subway",
                            "debit": 16.08,
                            "credit": None,
                            "balance": 2792.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 May 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 17.46,
                            "credit": None,
                            "balance": 2774.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 May 2024",
                            "particulars": "RIGHT PRICE (WHOLEHAYES Equipment > Office and Commercial Furniture > Right Price Furniture",
                            "debit": 86.22,
                            "credit": None,
                            "balance": 2688.43,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 May 2024",
                            "particulars": "GREEN LION DISTRIBHAYES Transfers / Other",
                            "debit": 540.56,
                            "credit": None,
                            "balance": 2147.87,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 May 2024",
                            "particulars": "RIGHT PRICE (WHOLEHAYES Equipment > Office and Commercial Furniture > Right Price Furniture",
                            "debit": 662.11,
                            "credit": None,
                            "balance": 1485.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 881.52,
                            "credit": None,
                            "balance": 604.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 May 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 933.19,
                            "credit": None,
                            "balance": -328.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 May 2024",
                            "particulars": "CASH IN P.O. MAY0728 THE MALL @10:27465941XXXXXX9156 Cash Deposit",
                            "debit": None,
                            "credit": 1500.0,
                            "balance": 1171.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2258.05,
                            "balance": 3429.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 May 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 12763.33,
                            "credit": None,
                            "balance": -9334.23,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 May 2024",
                            "particulars": "REVERSAL OF 07-05 AF BLAKEMORE CRED Returned Payments",
                            "debit": None,
                            "credit": 12763.33,
                            "balance": 3429.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 May 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 579.58,
                            "credit": None,
                            "balance": 2849.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 854.17,
                            "credit": None,
                            "balance": 1995.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 May 2024",
                            "particulars": "CASH IN P.O. MAY0853 GABALFA A@12:45465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 2002.0,
                            "balance": 3997.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2003.18,
                            "balance": 6000.53,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2062.49,
                            "balance": 8063.02,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2391.47,
                            "balance": 10454.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 3510.48,
                            "balance": 13964.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 May 2024",
                            "particulars": "AF Blakemore son l28709 Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 12763.33,
                            "credit": None,
                            "balance": 1201.64,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 May 2024",
                            "particulars": "CASH IN P.O. MAY0953 GABALFA A@13:16465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1090.0,
                            "balance": 2291.64,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1446.52,
                            "balance": 3738.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 3250.06,
                            "credit": None,
                            "balance": 488.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 May 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 217.59,
                            "credit": None,
                            "balance": 270.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 May 2024",
                            "particulars": "NEST Pension > Employee Pensions > NEST",
                            "debit": 224.94,
                            "credit": None,
                            "balance": 45.57,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 May 2024",
                            "particulars": "BARCLAYCARD Financial Services > Credit Cards > Barclaycard",
                            "debit": 226.17,
                            "credit": None,
                            "balance": -180.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 465.0,
                            "credit": None,
                            "balance": -645.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 May 2024",
                            "particulars": "CASH IN P.O. MAY1053 GABALFA A@12:39465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1036.8,
                            "balance": 391.2,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 May 2024",
                            "particulars": "JK CONVENIENCE STOTRANSFER Transfers / Other",
                            "debit": None,
                            "credit": 1600.0,
                            "balance": 1991.2,
                            "matched_company": "J&K CONVENIENCE STORE LIMITED",
                            "similarity_score": 70.17,
                            "is_matched": True
                        },
                        {
                            "date": "10 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1998.53,
                            "balance": 3989.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 May 2024",
                            "particulars": "HMRC E VAT Tax > VAT > HMRC VAT",
                            "debit": 3949.47,
                            "credit": None,
                            "balance": 40.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 620.25,
                            "credit": None,
                            "balance": -579.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 May 2024",
                            "particulars": "LENDINGCROWD Transfers / Other",
                            "debit": 2691.37,
                            "credit": None,
                            "balance": -3271.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2767.85,
                            "balance": -503.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 May 2024",
                            "particulars": "CASH IN P.O. MAY1353 GABALFA A@12:45465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 4810.0,
                            "balance": 4306.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 May 2024",
                            "particulars": "DWR CYMRU WELSH WA Transfers / Other",
                            "debit": 36.5,
                            "credit": None,
                            "balance": 4269.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 May 2024",
                            "particulars": "LUTHRA + SINGH RAJ Transfers / Other",
                            "debit": None,
                            "credit": 170.0,
                            "balance": 4439.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 May 2024",
                            "particulars": "CLOSE-SHIELD INS Insurance > General Insurance",
                            "debit": 254.1,
                            "credit": None,
                            "balance": 4185.89,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 May 2024",
                            "particulars": "COSTA - COSTA EXPR Food and Drink > Restaurants and Takeaway > Costa",
                            "debit": 567.27,
                            "credit": None,
                            "balance": 3618.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1038.06,
                            "credit": None,
                            "balance": 2580.56,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 May 2024",
                            "particulars": "CASH IN P.O. MAY1453 GABALFA A@11:59465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1670.0,
                            "balance": 4250.56,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2189.98,
                            "balance": 6440.54,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2801.38,
                            "balance": 9241.92,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2932.71,
                            "balance": 12174.63,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 May 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 12168.06,
                            "credit": None,
                            "balance": 6.57,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 May 2024",
                            "particulars": "AIR PRODUCTS PLC Supplies > Chemicals and Fuels > Air Products",
                            "debit": 208.67,
                            "credit": None,
                            "balance": -202.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 May 2024",
                            "particulars": "CARDIFF CO Tax > Council Payments > Cardiff Council",
                            "debit": 609.7,
                            "credit": None,
                            "balance": -811.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 May 2024",
                            "particulars": "CASH IN P.O. MAY1553 GABALFA A@13:41465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 650.0,
                            "balance": -161.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 May 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 847.17,
                            "credit": None,
                            "balance": -1008.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 May 2024",
                            "particulars": "DAGENHAM ENTERPRISHELP Transfers / Other",
                            "debit": None,
                            "credit": 1000.0,
                            "balance": -8.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1626.39,
                            "credit": None,
                            "balance": -1635.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1794.5,
                            "balance": 159.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 May 2024",
                            "particulars": "Rajender singh Re Transfers / Other",
                            "debit": 170.0,
                            "credit": None,
                            "balance": -10.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 701.73,
                            "credit": None,
                            "balance": -712.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 May 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 929.7,
                            "credit": None,
                            "balance": -1642.29,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1939.88,
                            "balance": 297.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 May 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 212.09,
                            "credit": None,
                            "balance": 85.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 575.78,
                            "credit": None,
                            "balance": -490.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 May 2024",
                            "particulars": "Jk convenience stoRe Transfers / Other",
                            "debit": 1600.0,
                            "credit": None,
                            "balance": -2090.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2236.6,
                            "balance": 146.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 May 2024",
                            "particulars": "BT GROUP PLC Utilities > Internet, TV and Phone > BT",
                            "debit": 71.16,
                            "credit": None,
                            "balance": 75.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 May 2024",
                            "particulars": "ASDA PETROL 4376 BIRMINGHAM Travel Expenditures > Fuel > Asda (Petrol)",
                            "debit": 99.0,
                            "credit": None,
                            "balance": -23.84,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 May 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 160.0,
                            "credit": None,
                            "balance": -183.84,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 770.68,
                            "credit": None,
                            "balance": -954.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2569.11,
                            "balance": 1614.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 370.39,
                            "credit": None,
                            "balance": 1244.2,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 May 2024",
                            "particulars": "JK CONVENIENCE STOTRANSFER Transfers / Other",
                            "debit": None,
                            "credit": 523.23,
                            "balance": 1767.43,
                            "matched_company": "J&K CONVENIENCE STORE LIMITED",
                            "similarity_score": 70.17,
                            "is_matched": True
                        },
                        {
                            "date": "21 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1936.8,
                            "balance": 3704.23,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2012.09,
                            "balance": 5716.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2605.15,
                            "balance": 8321.47,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 May 2024",
                            "particulars": "CASH IN P.O. MAY2153 GABALFA A@11:09465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 5000.0,
                            "balance": 13321.47,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 May 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 12745.54,
                            "credit": None,
                            "balance": 575.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 May 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 464.14,
                            "credit": None,
                            "balance": 111.79,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 May 2024",
                            "particulars": "SAMSON CASH AND CACARDIFF Transfers / Other",
                            "debit": 523.23,
                            "credit": None,
                            "balance": -411.44,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 May 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 654.76,
                            "credit": None,
                            "balance": -1066.2,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 May 2024",
                            "particulars": "CASH IN P.O. MAY2253 GABALFA A@12:28465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1004.0,
                            "balance": -62.2,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1387.24,
                            "credit": None,
                            "balance": -1449.44,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1998.62,
                            "balance": 549.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 674.45,
                            "credit": None,
                            "balance": -125.27,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 May 2024",
                            "particulars": "CASH IN P.O. MAY2353 GABALFA A@12:21465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 955.0,
                            "balance": 829.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2100.33,
                            "balance": 2930.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 May 2024",
                            "particulars": "BRITISH GAS BUSINE Utilities > Energy > British Gas",
                            "debit": 2651.6,
                            "credit": None,
                            "balance": 278.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 May 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 201.52,
                            "credit": None,
                            "balance": 76.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 371.84,
                            "credit": None,
                            "balance": -294.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2134.73,
                            "balance": 1839.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 May 2024",
                            "particulars": "CHARGE RECALL S/0-D/D Misc Regular Payments",
                            "debit": 2.5,
                            "credit": None,
                            "balance": 1837.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 May 2024",
                            "particulars": "BIFFA WASTE SERVIC Business Services > Cleaning, Maintenance and Exterminating",
                            "debit": 258.55,
                            "credit": None,
                            "balance": 1578.78,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 731.02,
                            "credit": None,
                            "balance": 847.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 May 2024",
                            "particulars": "CASH IN P.O. MAY2853 GABALFA A@12:48465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1370.0,
                            "balance": 2217.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2126.85,
                            "balance": 4344.61,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 May 2024",
                            "particulars": "CASH IN P.O. MAY2828 THE MALL @10:46465941XXXXXX9156 Cash Deposit",
                            "debit": None,
                            "credit": 2734.0,
                            "balance": 7078.61,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 May 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 16878.3,
                            "credit": None,
                            "balance": -9799.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 May 2024",
                            "particulars": "REVERSAL OF 28-05 AF BLAKEMORE CRED Returned Payments",
                            "debit": None,
                            "credit": 16878.3,
                            "balance": 7078.61,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 May 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 516.0,
                            "credit": None,
                            "balance": 6562.61,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 527.68,
                            "credit": None,
                            "balance": 6034.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 May 2024",
                            "particulars": "BCARD COMMERCIAL Financial Services > Credit Cards > Barclaycard",
                            "debit": 1396.88,
                            "credit": None,
                            "balance": 4638.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 May 2024",
                            "particulars": "CASH IN P.O. MAY2953 GABALFA A@14:45465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1884.5,
                            "balance": 6522.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2084.6,
                            "balance": 8607.15,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2206.37,
                            "balance": 10813.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2214.76,
                            "balance": 13028.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 3011.11,
                            "balance": 16039.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 May 2024",
                            "particulars": "LUTHRA + SINGH RAJ Transfers / Other",
                            "debit": None,
                            "credit": 200.0,
                            "balance": 16239.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 May 2024",
                            "particulars": "CASH IN P.O. MAY3053 GABALFA A@11:50465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1048.0,
                            "balance": 17287.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1910.58,
                            "balance": 19197.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2294.75,
                            "credit": None,
                            "balance": 16903.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 May 2024",
                            "particulars": "AF Blakemore son l28709 Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 16878.3,
                            "credit": None,
                            "balance": 24.92,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 May 2024",
                            "particulars": "Rajender singh Re Transfers / Other",
                            "debit": 200.0,
                            "credit": None,
                            "balance": -175.08,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 May 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 210.34,
                            "credit": None,
                            "balance": -385.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 May 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 886.98,
                            "credit": None,
                            "balance": -1272.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 May 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1551.62,
                            "balance": 279.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jun 2024",
                            "particulars": "UK FUELS LTD Travel Expenditures > Fuel > UK Fuels",
                            "debit": 3.6,
                            "credit": None,
                            "balance": 275.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jun 2024",
                            "particulars": "TOTAL CHARGES TO 12MAY2024 Transfers / Other",
                            "debit": 157.63,
                            "credit": None,
                            "balance": 117.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jun 2024",
                            "particulars": "SHIRE LEASING PLC Financial Services > Equipment Finance > Shire Leasing",
                            "debit": 231.98,
                            "credit": None,
                            "balance": -113.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 594.11,
                            "credit": None,
                            "balance": -708.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1851.26,
                            "balance": 1143.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 664.92,
                            "credit": None,
                            "balance": 478.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1788.93,
                            "balance": 2267.17,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1837.61,
                            "balance": 4104.78,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1852.25,
                            "balance": 5957.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Jun 2024",
                            "particulars": "CASH IN P.O. JUN0453 GABALFA A@11:45465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 5802.0,
                            "balance": 11759.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Jun 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 8714.53,
                            "credit": None,
                            "balance": 3044.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jun 2024",
                            "particulars": "Miss Libbie GunsteMiss Libbie Gunste Transfers / Other",
                            "debit": 140.8,
                            "credit": None,
                            "balance": 2903.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jun 2024",
                            "particulars": "Miss Z Loderick Wages Wages and Salaries > Wages",
                            "debit": 256.0,
                            "credit": None,
                            "balance": 2647.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jun 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 436.08,
                            "credit": None,
                            "balance": 2211.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jun 2024",
                            "particulars": "Mr Timothy D DeansWages Transfers / Other",
                            "debit": 745.63,
                            "credit": None,
                            "balance": 1465.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jun 2024",
                            "particulars": "Janene Williams wages Wages and Salaries > Wages",
                            "debit": 756.62,
                            "credit": None,
                            "balance": 709.37,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jun 2024",
                            "particulars": "Bernadette driscolwages Transfers / Other",
                            "debit": 766.48,
                            "credit": None,
                            "balance": -57.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jun 2024",
                            "particulars": "S creedy wages Wages and Salaries > Wages",
                            "debit": 766.49,
                            "credit": None,
                            "balance": -823.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jun 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 800.0,
                            "balance": -23.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jun 2024",
                            "particulars": "Miss E l pursey wages Wages and Salaries > Wages",
                            "debit": 899.39,
                            "credit": None,
                            "balance": -922.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jun 2024",
                            "particulars": "LD Mapstone wages Wages and Salaries > Wages",
                            "debit": 959.79,
                            "credit": None,
                            "balance": -1882.78,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jun 2024",
                            "particulars": "CASH IN P.O. JUN0553 GABALFA A@12:31465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1000.0,
                            "balance": -882.78,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1279.5,
                            "credit": None,
                            "balance": -2162.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jun 2024",
                            "particulars": "Elisha Danielle Dewages Transfers / Other",
                            "debit": 1799.08,
                            "credit": None,
                            "balance": -3961.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jun 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 2000.0,
                            "balance": -1961.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2136.38,
                            "balance": 175.02,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 304.23,
                            "credit": None,
                            "balance": -129.21,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1738.54,
                            "balance": 1609.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jun 2024",
                            "particulars": "ESSO HEATHROW NORTLONDON Travel Expenditures > Fuel > Esso",
                            "debit": 2.2,
                            "credit": None,
                            "balance": 1607.13,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jun 2024",
                            "particulars": "SCREWFIX DIR LTD CARDIFF1665 Equipment > Tools > Screwfix",
                            "debit": 68.95,
                            "credit": None,
                            "balance": 1538.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jun 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 215.69,
                            "credit": None,
                            "balance": 1322.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jun 2024",
                            "particulars": "GREEN LION DISTRIBHAYES Transfers / Other",
                            "debit": 443.1,
                            "credit": None,
                            "balance": 879.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jun 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 490.43,
                            "credit": None,
                            "balance": 388.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jun 2024",
                            "particulars": "DHAMECHA FOODS LTDHAYES Food and Drink > Supermarket",
                            "debit": 591.64,
                            "credit": None,
                            "balance": -202.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 740.35,
                            "credit": None,
                            "balance": -943.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jun 2024",
                            "particulars": "CASH IN P.O. JUN0753 GABALFA A@12:47465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1037.0,
                            "balance": 93.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jun 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 2000.0,
                            "credit": None,
                            "balance": -1906.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2270.95,
                            "balance": 364.92,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Jun 2024",
                            "particulars": "BARCLAYCARD Financial Services > Credit Cards > Barclaycard",
                            "debit": 257.46,
                            "credit": None,
                            "balance": 107.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 711.39,
                            "credit": None,
                            "balance": -603.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2338.66,
                            "balance": 1734.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Jun 2024",
                            "particulars": "DELIVEROO LONDON Food and Drink > Restaurants and Takeaway > Deliveroo",
                            "debit": 35.38,
                            "credit": None,
                            "balance": 1699.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Jun 2024",
                            "particulars": "WEIGHT CARE CENTERCARDIFF CF11 Other Services > Healthcare Services",
                            "debit": 48.0,
                            "credit": None,
                            "balance": 1651.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 127.46,
                            "credit": None,
                            "balance": 1523.89,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1803.58,
                            "balance": 3327.47,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2280.27,
                            "balance": 5607.74,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2467.09,
                            "balance": 8074.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Jun 2024",
                            "particulars": "LENDINGCROWD Transfers / Other",
                            "debit": 2691.37,
                            "credit": None,
                            "balance": 5383.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Jun 2024",
                            "particulars": "CASH IN P.O. JUN1153 GABALFA A@13:08465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 3620.0,
                            "balance": 9003.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Jun 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 8894.11,
                            "credit": None,
                            "balance": 109.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Jun 2024",
                            "particulars": "DELIVEROO LONDON Food and Drink > Restaurants and Takeaway > Deliveroo",
                            "debit": 22.72,
                            "credit": None,
                            "balance": 86.63,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Jun 2024",
                            "particulars": "NEST Pension > Employee Pensions > NEST",
                            "debit": 228.55,
                            "credit": None,
                            "balance": -141.92,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Jun 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 525.66,
                            "credit": None,
                            "balance": -667.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Jun 2024",
                            "particulars": "CASH IN P.O. JUN123 PARK PARAD@11:53465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 950.0,
                            "balance": 282.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1712.26,
                            "balance": 1994.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1877.87,
                            "credit": None,
                            "balance": 116.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Jun 2024",
                            "particulars": "WELCOME BREAK WHS MEMBURY NORTH Food and Drink > Restaurants and Takeaway > Welcome Break",
                            "debit": 6.9,
                            "credit": None,
                            "balance": 109.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Jun 2024",
                            "particulars": "PERI PERI KING EXPUXBRIDGE Transfers / Other",
                            "debit": 9.95,
                            "credit": None,
                            "balance": 99.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 396.23,
                            "credit": None,
                            "balance": -296.27,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Jun 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 1514.31,
                            "credit": None,
                            "balance": -1810.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2083.78,
                            "balance": 273.2,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Jun 2024",
                            "particulars": "DWR CYMRU WELSH WA Transfers / Other",
                            "debit": 36.5,
                            "credit": None,
                            "balance": 236.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 145.01,
                            "credit": None,
                            "balance": 91.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Jun 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 215.09,
                            "credit": None,
                            "balance": -123.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Jun 2024",
                            "particulars": "CLOSE-SHIELD INS Insurance > General Insurance",
                            "debit": 254.1,
                            "credit": None,
                            "balance": -377.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Jun 2024",
                            "particulars": "COSTA - COSTA EXPR Food and Drink > Restaurants and Takeaway > Costa",
                            "debit": 580.63,
                            "credit": None,
                            "balance": -958.13,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1743.12,
                            "balance": 784.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 284.31,
                            "credit": None,
                            "balance": 500.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Jun 2024",
                            "particulars": "AIR PRODUCTS PLC Supplies > Chemicals and Fuels > Air Products",
                            "debit": 365.16,
                            "credit": None,
                            "balance": 135.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Jun 2024",
                            "particulars": "CARDIFF CO Tax > Council Payments > Cardiff Council",
                            "debit": 605.0,
                            "credit": None,
                            "balance": -469.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1952.06,
                            "balance": 1482.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Jun 2024",
                            "particulars": "CASH IN P.O. JUN1753 GABALFA A@11:36465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 6199.05,
                            "balance": 7681.63,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 799.86,
                            "credit": None,
                            "balance": 6881.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Jun 2024",
                            "particulars": "CASH IN P.O. JUN1853 GABALFA A@10:31465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1515.0,
                            "balance": 8396.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1933.81,
                            "balance": 10330.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2124.8,
                            "balance": 12455.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2752.07,
                            "balance": 15207.45,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Jun 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 14170.01,
                            "credit": None,
                            "balance": 1037.44,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Jun 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 482.06,
                            "credit": None,
                            "balance": 555.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Jun 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 651.52,
                            "credit": None,
                            "balance": -96.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Jun 2024",
                            "particulars": "CASH IN P.O. JUN1953 GABALFA A@12:57465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 907.5,
                            "balance": 811.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1901.02,
                            "balance": 2712.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2006.79,
                            "credit": None,
                            "balance": 705.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Jun 2024",
                            "particulars": "BT GROUP PLC Utilities > Internet, TV and Phone > BT",
                            "debit": 71.16,
                            "credit": None,
                            "balance": 634.43,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Jun 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 160.0,
                            "credit": None,
                            "balance": 474.43,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 807.05,
                            "credit": None,
                            "balance": -332.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Jun 2024",
                            "particulars": "DFL APP QR PaymentPRQ0005C3XMFHXB Transfers / Other",
                            "debit": 1700.0,
                            "credit": None,
                            "balance": -2032.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2098.97,
                            "balance": 66.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Jun 2024",
                            "particulars": "CHARGE RECALL S/0-D/D Misc Regular Payments",
                            "debit": 2.5,
                            "credit": None,
                            "balance": 63.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Jun 2024",
                            "particulars": "EG GREGGS STOCK BLACKBURN Food and Drink > Restaurants and Takeaway > Greggs",
                            "debit": 8.9,
                            "credit": None,
                            "balance": 54.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Jun 2024",
                            "particulars": "SUBWAY 64617 MembuLambourne Hu Food and Drink > Restaurants and Takeaway > Subway",
                            "debit": 15.78,
                            "credit": None,
                            "balance": 39.17,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Jun 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 213.23,
                            "credit": None,
                            "balance": -174.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 489.29,
                            "credit": None,
                            "balance": -663.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2231.95,
                            "balance": 1568.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Jun 2024",
                            "particulars": "BRITISH GAS BUSINE Utilities > Energy > British Gas",
                            "debit": 2709.69,
                            "credit": None,
                            "balance": -1141.09,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Jun 2024",
                            "particulars": "REVERSAL OF 21-06 BRITISH GAS BUSINE Returned Payments",
                            "debit": None,
                            "credit": 2709.69,
                            "balance": 1568.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jun 2024",
                            "particulars": "Dagenham enterprisre Transfers / Other",
                            "debit": 1000.0,
                            "credit": None,
                            "balance": 568.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Jun 2024",
                            "particulars": "BIFFA WASTE SERVIC Business Services > Cleaning, Maintenance and Exterminating",
                            "debit": 300.3,
                            "credit": None,
                            "balance": 268.3,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 468.83,
                            "credit": None,
                            "balance": -200.53,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2095.04,
                            "balance": 1894.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 357.12,
                            "credit": None,
                            "balance": 1537.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1995.94,
                            "balance": 3533.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2039.81,
                            "balance": 5573.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2979.45,
                            "balance": 8552.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Jun 2024",
                            "particulars": "CASH IN P.O. JUN2553 GABALFA A@10:33465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 6205.0,
                            "balance": 14757.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Jun 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 13396.22,
                            "credit": None,
                            "balance": 1361.37,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Jun 2024",
                            "particulars": "ASDA PETROL 4376 BIRMINGHAM Travel Expenditures > Fuel > Asda (Petrol)",
                            "debit": 83.56,
                            "credit": None,
                            "balance": 1277.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Jun 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 444.9,
                            "credit": None,
                            "balance": 832.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Jun 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 742.97,
                            "credit": None,
                            "balance": 89.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1776.64,
                            "credit": None,
                            "balance": -1686.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1880.58,
                            "balance": 193.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 903.73,
                            "credit": None,
                            "balance": -709.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Jun 2024",
                            "particulars": "DFL APP QR PaymentPRQ0005DMR2E6NF Transfers / Other",
                            "debit": 1000.0,
                            "credit": None,
                            "balance": -1709.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2501.42,
                            "balance": 791.57,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Jun 2024",
                            "particulars": "CHIEVELEY WH SMITHTHATCHAM BER Transfers / Other",
                            "debit": 5.0,
                            "credit": None,
                            "balance": 786.57,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Jun 2024",
                            "particulars": "SQ *SARAY LOUNGE LCardiff Transfers / Other",
                            "debit": 33.0,
                            "credit": None,
                            "balance": 753.57,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Jun 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 213.68,
                            "credit": None,
                            "balance": 539.89,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Jun 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 741.71,
                            "credit": None,
                            "balance": -201.82,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Jun 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2263.1,
                            "balance": 2061.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Jul 2024",
                            "particulars": "BCARD COMMERCIAL Financial Services > Credit Cards > Barclaycard",
                            "debit": 55.08,
                            "credit": None,
                            "balance": 2006.2,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Jul 2024",
                            "particulars": "SHIRE LEASING PLC Financial Services > Equipment Finance > Shire Leasing",
                            "debit": 231.98,
                            "credit": None,
                            "balance": 1774.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 986.25,
                            "credit": None,
                            "balance": 787.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2413.95,
                            "balance": 3201.92,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 576.34,
                            "credit": None,
                            "balance": 2625.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1971.4,
                            "balance": 4596.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2447.04,
                            "balance": 7044.02,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2615.06,
                            "balance": 9659.08,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Jul 2024",
                            "particulars": "CASH IN P.O. JUL0253 GABALFA A@10:18465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 6480.5,
                            "balance": 16139.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Jul 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 13866.53,
                            "credit": None,
                            "balance": 2273.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jul 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 413.43,
                            "credit": None,
                            "balance": 1859.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jul 2024",
                            "particulars": "CASH IN P.O. JUL0353 GABALFA A@12:01465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1130.0,
                            "balance": 2989.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1294.52,
                            "credit": None,
                            "balance": 1695.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1677.68,
                            "balance": 3372.78,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jul 2024",
                            "particulars": "BRITISH GAS BUSINE Utilities > Energy > British Gas",
                            "debit": 2709.69,
                            "credit": None,
                            "balance": 663.09,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Jul 2024",
                            "particulars": "ADC FIRE SYSTEM LTSPARGABA Transfers / Other",
                            "debit": 57.6,
                            "credit": None,
                            "balance": 605.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Jul 2024",
                            "particulars": "TOTAL CHARGES TO 12JUN2024 Transfers / Other",
                            "debit": 158.17,
                            "credit": None,
                            "balance": 447.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 543.23,
                            "credit": None,
                            "balance": -95.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1678.77,
                            "balance": 1582.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "SUBWAY 64617 MembuLambourne Hu Food and Drink > Restaurants and Takeaway > Subway",
                            "debit": 16.38,
                            "credit": None,
                            "balance": 1566.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 215.68,
                            "credit": None,
                            "balance": 1350.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "Miss Libbie GunsteWages Transfers / Other",
                            "debit": 262.4,
                            "credit": None,
                            "balance": 1088.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "Miss Z Loderick Wages Wages and Salaries > Wages",
                            "debit": 345.6,
                            "credit": None,
                            "balance": 742.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "Janene Williams wages Wages and Salaries > Wages",
                            "debit": 767.6,
                            "credit": None,
                            "balance": -24.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "Bernadette driscolwages Transfers / Other",
                            "debit": 777.92,
                            "credit": None,
                            "balance": -802.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "S creedy wages Wages and Salaries > Wages",
                            "debit": 777.92,
                            "credit": None,
                            "balance": -1580.64,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "Mr Timothy D DeansWages Transfers / Other",
                            "debit": 844.48,
                            "credit": None,
                            "balance": -2425.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "Miss E l pursey wages Wages and Salaries > Wages",
                            "debit": 899.39,
                            "credit": None,
                            "balance": -3324.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "LD Mapstone wages Wages and Salaries > Wages",
                            "debit": 899.39,
                            "credit": None,
                            "balance": -4223.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 960.0,
                            "credit": None,
                            "balance": -5183.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "DAGENHAM ENTERPRISHELP Transfers / Other",
                            "debit": None,
                            "credit": 1500.0,
                            "balance": -3683.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "CASH IN P.O. JUL0553 GABALFA A@09:58465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1630.0,
                            "balance": -2053.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "CASH IN P.O. JUL0528 THE MALL @08:58465941XXXXXX9156 Cash Deposit",
                            "debit": None,
                            "credit": 1755.0,
                            "balance": -298.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "Elisha Danielle Dewages Transfers / Other",
                            "debit": 1799.08,
                            "credit": None,
                            "balance": -2097.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2322.24,
                            "balance": 224.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Jul 2024",
                            "particulars": "LEIGH DELAMERE S/WWILTSHIRE Transfers / Other",
                            "debit": 9.0,
                            "credit": None,
                            "balance": 215.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 980.13,
                            "credit": None,
                            "balance": -764.87,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2017.19,
                            "balance": 1252.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Jul 2024",
                            "particulars": "CASH IN P.O. JUL0853 GABALFA A@12:09465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 2320.7,
                            "balance": 3573.02,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Jul 2024",
                            "particulars": "LUTHRA + SINGH RAJ Transfers / Other",
                            "debit": None,
                            "credit": 810.0,
                            "balance": 4383.02,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1038.4,
                            "credit": None,
                            "balance": 3344.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Jul 2024",
                            "particulars": "CASH IN P.O. JUL0953 GABALFA A@12:09465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1140.0,
                            "balance": 4484.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1816.06,
                            "balance": 6300.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2491.05,
                            "balance": 8791.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 3153.1,
                            "balance": 11944.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Jul 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 11942.68,
                            "credit": None,
                            "balance": 2.15,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Jul 2024",
                            "particulars": "LUTHRA + SINGH RAJ Transfers / Other",
                            "debit": None,
                            "credit": 40.0,
                            "balance": 42.15,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Jul 2024",
                            "particulars": "BARCLAYCARD Financial Services > Credit Cards > Barclaycard",
                            "debit": 245.07,
                            "credit": None,
                            "balance": -202.92,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Jul 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 555.76,
                            "credit": None,
                            "balance": -758.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Jul 2024",
                            "particulars": "CASH IN P.O. JUL1053 GABALFA A@11:45465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1305.0,
                            "balance": 546.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1709.53,
                            "balance": 2255.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2248.0,
                            "credit": None,
                            "balance": 7.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Jul 2024",
                            "particulars": "NEST Pension > Employee Pensions > NEST",
                            "debit": 232.13,
                            "credit": None,
                            "balance": -224.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 866.73,
                            "credit": None,
                            "balance": -1091.01,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Jul 2024",
                            "particulars": "CASH IN P.O. JUL1153 GABALFA A@11:10465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1224.5,
                            "balance": 133.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1820.65,
                            "balance": 1954.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Jul 2024",
                            "particulars": "DAGENHAM ENTERPRISHELP Transfers / Other",
                            "debit": None,
                            "credit": 2000.0,
                            "balance": 3954.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Jul 2024",
                            "particulars": "LENDINGCROWD Transfers / Other",
                            "debit": 2691.37,
                            "credit": None,
                            "balance": 1262.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Jul 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 142.81,
                            "credit": None,
                            "balance": 1119.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 654.05,
                            "credit": None,
                            "balance": 465.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1795.7,
                            "balance": 2261.61,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jul 2024",
                            "particulars": "DWR CYMRU WELSH WA Transfers / Other",
                            "debit": 36.5,
                            "credit": None,
                            "balance": 2225.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jul 2024",
                            "particulars": "AIR PRODUCTS PLC Supplies > Chemicals and Fuels > Air Products",
                            "debit": 223.66,
                            "credit": None,
                            "balance": 2001.45,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jul 2024",
                            "particulars": "RENTOKIL INITIAL Pension > Employee Pensions > Rentokil Initial",
                            "debit": 226.2,
                            "credit": None,
                            "balance": 1775.25,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jul 2024",
                            "particulars": "CLOSE-SHIELD INS Insurance > General Insurance",
                            "debit": 254.1,
                            "credit": None,
                            "balance": 1521.15,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jul 2024",
                            "particulars": "COSTA EXPRESS LTD Food and Drink > Restaurants and Takeaway > Costa",
                            "debit": 454.45,
                            "credit": None,
                            "balance": 1066.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jul 2024",
                            "particulars": "CARDIFF CO Tax > Council Payments > Cardiff Council",
                            "debit": 605.0,
                            "credit": None,
                            "balance": 461.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 899.2,
                            "credit": None,
                            "balance": -437.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jul 2024",
                            "particulars": "Dagenham enterprisHelp back Transfers / Other",
                            "debit": 1500.0,
                            "credit": None,
                            "balance": -1937.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2342.18,
                            "balance": 404.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 230.57,
                            "credit": None,
                            "balance": 174.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2165.05,
                            "balance": 2339.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2185.35,
                            "balance": 4524.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2295.6,
                            "balance": 6820.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Jul 2024",
                            "particulars": "CASH IN P.O. JUL1653 GABALFA A@13:36465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 6335.0,
                            "balance": 13155.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Jul 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 12853.59,
                            "credit": None,
                            "balance": 301.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Jul 2024",
                            "particulars": "DAGENHAM ENTERPRISHELP Transfers / Other",
                            "debit": None,
                            "credit": 50.0,
                            "balance": 351.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Jul 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 432.35,
                            "credit": None,
                            "balance": -80.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1721.07,
                            "credit": None,
                            "balance": -1801.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1825.85,
                            "balance": 23.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1191.73,
                            "credit": None,
                            "balance": -1167.78,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2281.82,
                            "balance": 1114.04,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Jul 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 220.69,
                            "credit": None,
                            "balance": 893.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Jul 2024",
                            "particulars": "SIEMENS FINANCIAL FIRST PAYMENT Financial Services > General Financial Services > Siemens Financial Services",
                            "debit": 268.25,
                            "credit": None,
                            "balance": 625.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Jul 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 719.37,
                            "credit": None,
                            "balance": -94.27,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 765.26,
                            "credit": None,
                            "balance": -859.53,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Jul 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 1050.17,
                            "credit": None,
                            "balance": -1909.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2196.69,
                            "balance": 286.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jul 2024",
                            "particulars": "eBay O*08-11839-35LONDON Shopping > Online Shopping > Ebay",
                            "debit": 49.95,
                            "credit": None,
                            "balance": 237.04,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jul 2024",
                            "particulars": "BT GROUP PLC Utilities > Internet, TV and Phone > BT",
                            "debit": 71.16,
                            "credit": None,
                            "balance": 165.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jul 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 160.0,
                            "credit": None,
                            "balance": 5.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 982.49,
                            "credit": None,
                            "balance": -976.61,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2484.96,
                            "balance": 1508.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jul 2024",
                            "particulars": "BRITISH GAS BUSINE Utilities > Energy > British Gas",
                            "debit": 2708.68,
                            "credit": None,
                            "balance": -1200.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Jul 2024",
                            "particulars": "CASH IN P.O. JUL2253 GABALFA A@11:22465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 7095.0,
                            "balance": 5894.67,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Jul 2024",
                            "particulars": "LUTHRA + SINGH RAJ Transfers / Other",
                            "debit": None,
                            "credit": 200.0,
                            "balance": 6094.67,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 394.82,
                            "credit": None,
                            "balance": 5699.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Jul 2024",
                            "particulars": "CASH IN P.O. JUL2353 GABALFA A@12:49465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1575.0,
                            "balance": 7274.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1841.88,
                            "balance": 9116.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2206.26,
                            "balance": 11322.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Jul 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 11290.78,
                            "credit": None,
                            "balance": 32.21,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Jul 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 210.0,
                            "balance": 242.21,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Jul 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 575.47,
                            "credit": None,
                            "balance": -333.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1546.68,
                            "credit": None,
                            "balance": -1879.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1880.36,
                            "balance": 0.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Jul 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 200.0,
                            "credit": None,
                            "balance": -199.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Jul 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 210.0,
                            "credit": None,
                            "balance": -409.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1486.98,
                            "credit": None,
                            "balance": -1896.56,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2378.59,
                            "balance": 482.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Jul 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 213.06,
                            "credit": None,
                            "balance": 268.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 709.51,
                            "credit": None,
                            "balance": -440.54,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1822.82,
                            "balance": 1382.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 209.94,
                            "credit": None,
                            "balance": 1172.34,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Jul 2024",
                            "particulars": "BIFFA WASTE SERVIC Business Services > Cleaning, Maintenance and Exterminating",
                            "debit": 240.24,
                            "credit": None,
                            "balance": 932.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Jul 2024",
                            "particulars": "Jk convenience stoRe Transfers / Other",
                            "debit": 1000.0,
                            "credit": None,
                            "balance": -67.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Jul 2024",
                            "particulars": "BCARD COMMERCIAL Financial Services > Credit Cards > Barclaycard",
                            "debit": 1295.9,
                            "credit": None,
                            "balance": -1363.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1619.41,
                            "balance": 255.61,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Jul 2024",
                            "particulars": "LUTHRA + SINGH RAJ Transfers / Other",
                            "debit": None,
                            "credit": 150.0,
                            "balance": 405.61,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 379.86,
                            "credit": None,
                            "balance": 25.75,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1673.42,
                            "balance": 1699.17,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1864.81,
                            "balance": 3563.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2369.12,
                            "balance": 5933.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Jul 2024",
                            "particulars": "CASH IN P.O. JUL3053 GABALFA A@11:40465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 6208.0,
                            "balance": 12141.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Jul 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 12108.48,
                            "credit": None,
                            "balance": 32.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Jul 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 507.4,
                            "credit": None,
                            "balance": -474.78,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Jul 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1133.22,
                            "credit": None,
                            "balance": -1608.0,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Jul 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1704.72,
                            "balance": 96.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Aug 2024",
                            "particulars": "Rajender singh lone Transfers / Other",
                            "debit": 150.0,
                            "credit": None,
                            "balance": -53.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Aug 2024",
                            "particulars": "SHIRE LEASING PLC Financial Services > Equipment Finance > Shire Leasing",
                            "debit": 231.98,
                            "credit": None,
                            "balance": -285.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Aug 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 534.04,
                            "credit": None,
                            "balance": -819.3,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 921.95,
                            "credit": None,
                            "balance": -1741.25,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1900.11,
                            "balance": 158.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Aug 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 217.34,
                            "credit": None,
                            "balance": -58.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 705.38,
                            "credit": None,
                            "balance": -763.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2061.67,
                            "balance": 1297.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2389.65,
                            "balance": 3687.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Aug 2024",
                            "particulars": "TOTAL CHARGES TO 12JUL2024 Transfers / Other",
                            "debit": 149.56,
                            "credit": None,
                            "balance": 3537.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Aug 2024",
                            "particulars": "Miss Libbie GunsteMiss Libbie Gunste Transfers / Other",
                            "debit": 256.0,
                            "credit": None,
                            "balance": 3281.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Aug 2024",
                            "particulars": "Miss Z Loderick Wages Wages and Salaries > Wages",
                            "debit": 352.0,
                            "credit": None,
                            "balance": 2929.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 653.59,
                            "credit": None,
                            "balance": 2276.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Aug 2024",
                            "particulars": "Mr Timothy D DeansWages Transfers / Other",
                            "debit": 668.76,
                            "credit": None,
                            "balance": 1607.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Aug 2024",
                            "particulars": "Janene Williams wages Wages and Salaries > Wages",
                            "debit": 767.6,
                            "credit": None,
                            "balance": 839.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Aug 2024",
                            "particulars": "Bernadette driscolwages Transfers / Other",
                            "debit": 877.42,
                            "credit": None,
                            "balance": -37.47,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Aug 2024",
                            "particulars": "S creedy wages Wages and Salaries > Wages",
                            "debit": 877.42,
                            "credit": None,
                            "balance": -914.89,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Aug 2024",
                            "particulars": "Miss E l pursey wages Wages and Salaries > Wages",
                            "debit": 899.39,
                            "credit": None,
                            "balance": -1814.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Aug 2024",
                            "particulars": "LD Mapstone wages Wages and Salaries > Wages",
                            "debit": 998.23,
                            "credit": None,
                            "balance": -2812.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1771.39,
                            "balance": -1041.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Aug 2024",
                            "particulars": "Elisha Danielle Dewages Transfers / Other",
                            "debit": 1799.08,
                            "credit": None,
                            "balance": -2840.2,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2277.24,
                            "balance": -562.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2511.1,
                            "balance": 1948.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Aug 2024",
                            "particulars": "CASH IN P.O. AUG0553 GABALFA A@11:08465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 3460.0,
                            "balance": 5408.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 734.59,
                            "credit": None,
                            "balance": 4673.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Aug 2024",
                            "particulars": "CASH IN P.O. AUG0653 GABALFA A@10:29465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1423.0,
                            "balance": 6096.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1510.0,
                            "balance": 7606.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Aug 2024",
                            "particulars": "LUTHRA + SINGH RAJ Transfers / Other",
                            "debit": None,
                            "credit": 2350.0,
                            "balance": 9956.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Aug 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 9927.8,
                            "credit": None,
                            "balance": 28.75,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Aug 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 445.15,
                            "credit": None,
                            "balance": -416.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Aug 2024",
                            "particulars": "Rajender singh lone Transfers / Other",
                            "debit": 550.0,
                            "credit": None,
                            "balance": -966.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Aug 2024",
                            "particulars": "CASH IN P.O. AUG0753 GABALFA A@11:45465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1480.0,
                            "balance": 513.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1977.02,
                            "balance": 2490.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2468.71,
                            "credit": None,
                            "balance": 21.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 974.56,
                            "credit": None,
                            "balance": -952.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Aug 2024",
                            "particulars": "Rajender singh lone Transfers / Other",
                            "debit": 1000.0,
                            "credit": None,
                            "balance": -1952.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1954.02,
                            "balance": 1.37,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Aug 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 205.08,
                            "credit": None,
                            "balance": -203.71,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 569.99,
                            "credit": None,
                            "balance": -773.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Aug 2024",
                            "particulars": "Rajender singh lone Transfers / Other",
                            "debit": 1000.0,
                            "credit": None,
                            "balance": -1773.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1898.94,
                            "balance": 125.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Aug 2024",
                            "particulars": "BARCLAYCARD Financial Services > Credit Cards > Barclaycard",
                            "debit": 237.63,
                            "credit": None,
                            "balance": -112.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 538.82,
                            "credit": None,
                            "balance": -651.21,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1551.54,
                            "balance": 900.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1905.74,
                            "balance": 2806.07,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2007.15,
                            "balance": 4813.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Aug 2024",
                            "particulars": "LENDINGCROWD Transfers / Other",
                            "debit": 2691.37,
                            "credit": None,
                            "balance": 2121.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Aug 2024",
                            "particulars": "HMRC E VAT Tax > VAT > HMRC VAT",
                            "debit": 3783.34,
                            "credit": None,
                            "balance": -1661.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Aug 2024",
                            "particulars": "CASH IN P.O. AUG1253 GABALFA A@12:27465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 4730.0,
                            "balance": 3068.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Aug 2024",
                            "particulars": "SIEMENS FINANCIAL Financial Services > General Financial Services > Siemens Financial Services",
                            "debit": 88.25,
                            "credit": None,
                            "balance": 2980.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 254.66,
                            "credit": None,
                            "balance": 2725.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Aug 2024",
                            "particulars": "CASH IN P.O. AUG1353 GABALFA A@10:56465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1170.0,
                            "balance": 3895.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1666.5,
                            "balance": 5562.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Aug 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 2000.0,
                            "balance": 7562.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Aug 2024",
                            "particulars": "DAGENHAM ENTERPRISHELP Transfers / Other",
                            "debit": None,
                            "credit": 3000.0,
                            "balance": 10562.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Aug 2024",
                            "particulars": "JK CONVENIENCE STOTRANSFER Transfers / Other",
                            "debit": None,
                            "credit": 3000.0,
                            "balance": 13562.1,
                            "matched_company": "J&K CONVENIENCE STORE LIMITED",
                            "similarity_score": 70.17,
                            "is_matched": True
                        },
                        {
                            "date": "13 Aug 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 13367.55,
                            "credit": None,
                            "balance": 194.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Aug 2024",
                            "particulars": "DWR CYMRU WELSH WA Transfers / Other",
                            "debit": 36.5,
                            "credit": None,
                            "balance": 158.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Aug 2024",
                            "particulars": "CLOSE-SHIELD INS Insurance > General Insurance",
                            "debit": 254.1,
                            "credit": None,
                            "balance": -96.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Aug 2024",
                            "particulars": "NEST Pension > Employee Pensions > NEST",
                            "debit": 278.67,
                            "credit": None,
                            "balance": -374.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Aug 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 300.0,
                            "balance": -74.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Aug 2024",
                            "particulars": "COSTA EXPRESS LTD Food and Drink > Restaurants and Takeaway > Costa",
                            "debit": 399.78,
                            "credit": None,
                            "balance": -474.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Aug 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 469.63,
                            "credit": None,
                            "balance": -944.13,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Aug 2024",
                            "particulars": "CASH IN P.O. AUG1453 GABALFA A@12:25465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 744.0,
                            "balance": -200.13,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1705.32,
                            "credit": None,
                            "balance": -1905.45,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1942.38,
                            "balance": 36.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Aug 2024",
                            "particulars": "AIR PRODUCTS PLC Supplies > Chemicals and Fuels > Air Products",
                            "debit": 65.88,
                            "credit": None,
                            "balance": -28.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Aug 2024",
                            "particulars": "Rajender singh Re Transfers / Other",
                            "debit": 300.0,
                            "credit": None,
                            "balance": -328.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 538.39,
                            "credit": None,
                            "balance": -867.34,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Aug 2024",
                            "particulars": "CARDIFF CO Tax > Council Payments > Cardiff Council",
                            "debit": 605.0,
                            "credit": None,
                            "balance": -1472.34,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1589.86,
                            "balance": 117.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Aug 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 216.03,
                            "credit": None,
                            "balance": -98.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 455.19,
                            "credit": None,
                            "balance": -553.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1774.51,
                            "balance": 1220.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 262.54,
                            "credit": None,
                            "balance": 958.27,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Aug 2024",
                            "particulars": "Jk convenience stoRe Transfers / Other",
                            "debit": 1500.0,
                            "credit": None,
                            "balance": -541.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1562.35,
                            "balance": 1020.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1891.4,
                            "balance": 2912.02,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2092.5,
                            "balance": 5004.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Aug 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 160.0,
                            "credit": None,
                            "balance": 4844.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Aug 2024",
                            "particulars": "DINVIN INVESTMENT help Investments",
                            "debit": None,
                            "credit": 500.0,
                            "balance": 5344.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Aug 2024",
                            "particulars": "DAGENHAM ENTERPRISHELP Transfers / Other",
                            "debit": None,
                            "credit": 500.0,
                            "balance": 5844.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 632.57,
                            "credit": None,
                            "balance": 5211.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Aug 2024",
                            "particulars": "CASH IN P.O. AUG20234 UPPER RI@13:31465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 1000.0,
                            "balance": 6211.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Aug 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 1800.0,
                            "balance": 8011.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1838.27,
                            "balance": 9850.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Aug 2024",
                            "particulars": "CASH IN P.O. AUG2053 GABALFA A@11:46465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 3678.5,
                            "balance": 13528.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Aug 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 13376.48,
                            "credit": None,
                            "balance": 152.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Aug 2024",
                            "particulars": "BT GROUP PLC Utilities > Internet, TV and Phone > BT",
                            "debit": 71.16,
                            "credit": None,
                            "balance": 81.08,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Aug 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 535.65,
                            "credit": None,
                            "balance": -454.57,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Aug 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 937.15,
                            "credit": None,
                            "balance": -1391.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Aug 2024",
                            "particulars": "CASH IN P.O. AUG2153 GABALFA A@11:05465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1149.0,
                            "balance": -242.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1274.94,
                            "credit": None,
                            "balance": -1517.66,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1951.49,
                            "balance": 433.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Aug 2024",
                            "particulars": "DinVin investment Help back Investments",
                            "debit": 500.0,
                            "credit": None,
                            "balance": -66.17,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1136.99,
                            "credit": None,
                            "balance": -1203.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1684.93,
                            "balance": 481.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Aug 2024",
                            "particulars": "Jk convenience stoRe Transfers / Other",
                            "debit": 2200.0,
                            "credit": None,
                            "balance": -1718.23,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Aug 2024",
                            "particulars": "BRITISH GAS BUSINE Utilities > Energy > British Gas",
                            "debit": 2703.01,
                            "credit": None,
                            "balance": -4421.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Aug 2024",
                            "particulars": "Dagenham enterprisre Transfers / Other",
                            "debit": 5500.0,
                            "credit": None,
                            "balance": -9921.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Aug 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 15000.0,
                            "credit": None,
                            "balance": -24921.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Aug 2024",
                            "particulars": "365 Business Finan Financial Services > Loans > 365 Business Finance",
                            "debit": None,
                            "credit": 50000.0,
                            "balance": 25078.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Aug 2024",
                            "particulars": "SUBWAY 64617 MembuLambourne Hu Food and Drink > Restaurants and Takeaway > Subway",
                            "debit": 15.78,
                            "credit": None,
                            "balance": 25062.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Aug 2024",
                            "particulars": "TESCO PAY AT PUMP CARDIFF 3 Travel Expenditures > Fuel > Tesco Fuel",
                            "debit": 73.75,
                            "credit": None,
                            "balance": 24989.23,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Aug 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 93.83,
                            "credit": None,
                            "balance": 24895.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Aug 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 418.67,
                            "credit": None,
                            "balance": 24476.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 453.91,
                            "credit": None,
                            "balance": 24022.82,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Aug 2024",
                            "particulars": "SAMSON CASH AND CACARDIFF Transfers / Other",
                            "debit": 467.17,
                            "credit": None,
                            "balance": 23555.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Aug 2024",
                            "particulars": "SAMSON CASH AND CACARDIFF Transfers / Other",
                            "debit": 783.8,
                            "credit": None,
                            "balance": 22771.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1996.73,
                            "balance": 24768.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Aug 2024",
                            "particulars": "BIFFA WASTE SERVIC Business Services > Cleaning, Maintenance and Exterminating",
                            "debit": 240.24,
                            "credit": None,
                            "balance": 24528.34,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 807.98,
                            "credit": None,
                            "balance": 23720.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Aug 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 1500.0,
                            "credit": None,
                            "balance": 22220.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1868.5,
                            "balance": 24088.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1870.33,
                            "balance": 25959.19,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2036.68,
                            "balance": 27995.87,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2126.97,
                            "balance": 30122.84,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Aug 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 11022.61,
                            "credit": None,
                            "balance": 19100.23,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Aug 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 325.8,
                            "credit": None,
                            "balance": 18774.43,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 602.25,
                            "credit": None,
                            "balance": 18172.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Aug 2024",
                            "particulars": "Rajender singh lone Transfers / Other",
                            "debit": 1100.0,
                            "credit": None,
                            "balance": 17072.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1649.62,
                            "balance": 18721.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Aug 2024",
                            "particulars": "BOOKING.COM LONDON Travel Expenditures > Airports and Flights > Booking.com",
                            "debit": 52.65,
                            "credit": None,
                            "balance": 18669.15,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Aug 2024",
                            "particulars": "BCARD COMMERCIAL Financial Services > Credit Cards > Barclaycard",
                            "debit": 100.42,
                            "credit": None,
                            "balance": 18568.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Aug 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 417.82,
                            "credit": None,
                            "balance": 18150.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Aug 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 550.0,
                            "credit": None,
                            "balance": 17600.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1547.85,
                            "balance": 19148.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2072.35,
                            "credit": None,
                            "balance": 17076.41,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Aug 2024",
                            "particulars": "FRANKLEY S/W BK BIRMINGHAM Transfers / Other",
                            "debit": 23.23,
                            "credit": None,
                            "balance": 17053.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Aug 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 210.72,
                            "credit": None,
                            "balance": 16842.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Aug 2024",
                            "particulars": "MOORCROFT GROUP 0161 4772222 Financial Services > Debt Collection > Moorcroft Debt Recovery",
                            "debit": 721.46,
                            "credit": None,
                            "balance": 16121.0,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Aug 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1369.16,
                            "credit": None,
                            "balance": 14751.84,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Aug 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2019.26,
                            "balance": 16771.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Sep 2024",
                            "particulars": "SHIRE LEASING PLC Financial Services > Equipment Finance > Shire Leasing",
                            "debit": 231.98,
                            "credit": None,
                            "balance": 16539.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Sep 2024",
                            "particulars": "CENTRAL BILLING FIRST PAYMENT Transfers / Other",
                            "debit": 449.0,
                            "credit": None,
                            "balance": 16090.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1017.65,
                            "credit": None,
                            "balance": 15072.47,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1680.84,
                            "balance": 16753.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1693.64,
                            "balance": 18446.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2447.37,
                            "balance": 20894.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Sep 2024",
                            "particulars": "Rajender singh lone Transfers / Other",
                            "debit": 4000.0,
                            "credit": None,
                            "balance": 16894.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 365.88,
                            "credit": None,
                            "balance": 16528.44,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Sep 2024",
                            "particulars": "TOTAL CHARGES TO 12AUG2024 Transfers / Other",
                            "debit": 504.59,
                            "credit": None,
                            "balance": 16023.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1839.66,
                            "balance": 17863.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Sep 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 3000.0,
                            "balance": 20863.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Sep 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 9570.96,
                            "credit": None,
                            "balance": 11292.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Sep 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 432.45,
                            "credit": None,
                            "balance": 10860.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 527.02,
                            "credit": None,
                            "balance": 10333.08,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Sep 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 1263.97,
                            "credit": None,
                            "balance": 9069.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1644.17,
                            "balance": 10713.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 270.23,
                            "credit": None,
                            "balance": 10443.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Sep 2024",
                            "particulars": "Miss Libbie GunsteWages Transfers / Other",
                            "debit": 300.8,
                            "credit": None,
                            "balance": 10142.25,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Sep 2024",
                            "particulars": "Miss Z Loderick Wages Wages and Salaries > Wages",
                            "debit": 332.8,
                            "credit": None,
                            "balance": 9809.45,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Sep 2024",
                            "particulars": "Janene Williams wages Wages and Salaries > Wages",
                            "debit": 767.6,
                            "credit": None,
                            "balance": 9041.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Sep 2024",
                            "particulars": "Mr Timothy D DeansWages Transfers / Other",
                            "debit": 833.49,
                            "credit": None,
                            "balance": 8208.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Sep 2024",
                            "particulars": "Bernadette driscolwages Transfers / Other",
                            "debit": 877.42,
                            "credit": None,
                            "balance": 7330.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Sep 2024",
                            "particulars": "S creedy wages Wages and Salaries > Wages",
                            "debit": 877.42,
                            "credit": None,
                            "balance": 6453.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Sep 2024",
                            "particulars": "Miss E l pursey wages Wages and Salaries > Wages",
                            "debit": 899.39,
                            "credit": None,
                            "balance": 5554.13,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Sep 2024",
                            "particulars": "LD Mapstone wages Wages and Salaries > Wages",
                            "debit": 976.26,
                            "credit": None,
                            "balance": 4577.87,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Sep 2024",
                            "particulars": "Elisha Danielle Dewages Transfers / Other",
                            "debit": 1799.08,
                            "credit": None,
                            "balance": 2778.79,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2275.41,
                            "balance": 5054.2,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Sep 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 214.94,
                            "credit": None,
                            "balance": 4839.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1107.47,
                            "credit": None,
                            "balance": 3731.79,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2022.72,
                            "balance": 5754.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Sep 2024",
                            "particulars": "HMRC PAYE/NIC CUMB120PN025793922505 Tax > PAYE > HMRC PAYE",
                            "debit": 324.83,
                            "credit": None,
                            "balance": 5429.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Sep 2024",
                            "particulars": "DFL APP QR PaymentPRQ0005ZMPZH36Z Transfers / Other",
                            "debit": 1517.87,
                            "credit": None,
                            "balance": 3911.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Sep 2024",
                            "particulars": "SUBWAY 64617 MembuLambourne Hu Food and Drink > Restaurants and Takeaway > Subway",
                            "debit": 15.78,
                            "credit": None,
                            "balance": 3896.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Sep 2024",
                            "particulars": "ESSO HEATHROW NORTLONDON Travel Expenditures > Fuel > Esso",
                            "debit": 77.34,
                            "credit": None,
                            "balance": 3818.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Sep 2024",
                            "particulars": "PAYPOINT HEAD OFFI Payment Services > PayPoint",
                            "debit": None,
                            "credit": 147.28,
                            "balance": 3965.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Sep 2024",
                            "particulars": "CENTRAL BILLING Transfers / Other",
                            "debit": 453.53,
                            "credit": None,
                            "balance": 3512.44,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Sep 2024",
                            "particulars": "BIG MIX WHOLESALE HAYES Supplies",
                            "debit": 650.25,
                            "credit": None,
                            "balance": 2862.19,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Sep 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 690.4,
                            "credit": None,
                            "balance": 2171.79,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1879.07,
                            "balance": 4050.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2053.65,
                            "balance": 6104.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2067.99,
                            "balance": 8172.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Sep 2024",
                            "particulars": "BARCLAYCARD Financial Services > Credit Cards > Barclaycard",
                            "debit": 223.73,
                            "credit": None,
                            "balance": 7948.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Sep 2024",
                            "particulars": "NEST Pension > Employee Pensions > NEST",
                            "debit": 289.09,
                            "credit": None,
                            "balance": 7659.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 623.79,
                            "credit": None,
                            "balance": 7035.89,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Sep 2024",
                            "particulars": "LUTHRA + SINGH RAJ Transfers / Other",
                            "debit": None,
                            "credit": 1000.0,
                            "balance": 8035.89,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Sep 2024",
                            "particulars": "CASH IN P.O. SEP1030 ST PAULS @13:10465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 1300.0,
                            "balance": 9335.89,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1613.88,
                            "balance": 10949.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Sep 2024",
                            "particulars": "CASH IN P.O. SEP1053 GABALFA A@11:42465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 3665.0,
                            "balance": 14614.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Sep 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 14593.92,
                            "credit": None,
                            "balance": 20.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Sep 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 338.28,
                            "credit": None,
                            "balance": -317.43,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Sep 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 524.3,
                            "credit": None,
                            "balance": -841.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Sep 2024",
                            "particulars": "PAYPOINT HEAD OFFI Payment Services > PayPoint",
                            "debit": None,
                            "credit": 911.13,
                            "balance": 69.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Sep 2024",
                            "particulars": "CASH IN P.O. SEP1153 GABALFA A@11:52465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1285.0,
                            "balance": 1354.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1784.19,
                            "balance": 3138.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Sep 2024",
                            "particulars": "LENDINGCROWD Transfers / Other",
                            "debit": 2691.37,
                            "credit": None,
                            "balance": 447.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Sep 2024",
                            "particulars": "SIEMENS FINANCIAL Financial Services > General Financial Services > Siemens Financial Services",
                            "debit": 88.25,
                            "credit": None,
                            "balance": 358.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 415.91,
                            "credit": None,
                            "balance": -56.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Sep 2024",
                            "particulars": "CASH IN P.O. SEP1253 GABALFA A@12:33465941XXXXXX9156 Cash Deposit",
                            "debit": None,
                            "credit": 430.0,
                            "balance": 373.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1759.96,
                            "balance": 2133.02,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Sep 2024",
                            "particulars": "BRITISH GAS BUSINE Utilities > Energy > British Gas",
                            "debit": 2119.04,
                            "credit": None,
                            "balance": 13.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Sep 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 214.66,
                            "credit": None,
                            "balance": -200.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Sep 2024",
                            "particulars": "PAYPOINT HEAD OFFI Payment Services > PayPoint",
                            "debit": None,
                            "credit": 353.5,
                            "balance": 152.82,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2353.6,
                            "balance": 2506.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Sep 2024",
                            "particulars": "DWR CYMRU WELSH WA Transfers / Other",
                            "debit": 36.5,
                            "credit": None,
                            "balance": 2469.92,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Sep 2024",
                            "particulars": "AIR PRODUCTS PLC Supplies > Chemicals and Fuels > Air Products",
                            "debit": 68.08,
                            "credit": None,
                            "balance": 2401.84,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Sep 2024",
                            "particulars": "CLOSE-SHIELD INS Insurance > General Insurance",
                            "debit": 254.1,
                            "credit": None,
                            "balance": 2147.74,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Sep 2024",
                            "particulars": "CENTRAL BILLING Transfers / Other",
                            "debit": 286.71,
                            "credit": None,
                            "balance": 1861.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Sep 2024",
                            "particulars": "ADC FIRE SYSTEM LTSPARGABA Transfers / Other",
                            "debit": 302.4,
                            "credit": None,
                            "balance": 1558.63,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Sep 2024",
                            "particulars": "COSTA EXPRESS LTD Food and Drink > Restaurants and Takeaway > Costa",
                            "debit": 306.18,
                            "credit": None,
                            "balance": 1252.45,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Sep 2024",
                            "particulars": "CARDIFF CO Tax > Council Payments > Cardiff Council",
                            "debit": 605.0,
                            "credit": None,
                            "balance": 647.45,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Sep 2024",
                            "particulars": "PAYPOINT HEAD OFFI Payment Services > PayPoint",
                            "debit": None,
                            "credit": 817.66,
                            "balance": 1465.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2152.8,
                            "balance": 3617.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2315.76,
                            "balance": 5933.67,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2857.63,
                            "balance": 8791.3,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 380.71,
                            "credit": None,
                            "balance": 8410.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1884.6,
                            "balance": 10295.19,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Sep 2024",
                            "particulars": "CASH IN P.O. SEP1753 GABALFA A@11:46465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 5210.0,
                            "balance": 15505.19,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Sep 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 12225.96,
                            "credit": None,
                            "balance": 3279.23,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Sep 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 503.31,
                            "credit": None,
                            "balance": 2775.92,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Sep 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 721.12,
                            "credit": None,
                            "balance": 2054.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 772.15,
                            "credit": None,
                            "balance": 1282.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1755.72,
                            "balance": 3038.37,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 555.25,
                            "credit": None,
                            "balance": 2483.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Sep 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 1600.0,
                            "balance": 4083.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Sep 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 1600.0,
                            "credit": None,
                            "balance": 2483.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2207.49,
                            "balance": 4690.61,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Sep 2024",
                            "particulars": "BT GROUP PLC Utilities > Internet, TV and Phone > BT",
                            "debit": 71.16,
                            "credit": None,
                            "balance": 4619.45,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Sep 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 160.0,
                            "credit": None,
                            "balance": 4459.45,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Sep 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 172.33,
                            "credit": None,
                            "balance": 4287.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 444.01,
                            "credit": None,
                            "balance": 3843.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Sep 2024",
                            "particulars": "E.ON NEXT LTD FIRST PAYMENT Utilities > Energy > E.ON",
                            "debit": 691.1,
                            "credit": None,
                            "balance": 3152.01,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Sep 2024",
                            "particulars": "Rajender singh lone Transfers / Other",
                            "debit": 1250.0,
                            "credit": None,
                            "balance": 1902.01,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1761.03,
                            "balance": 3663.04,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Sep 2024",
                            "particulars": "eBay O*03-12107-88LONDON Shopping > Online Shopping > Ebay",
                            "debit": 8.99,
                            "credit": None,
                            "balance": 3654.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Sep 2024",
                            "particulars": "CARDIFF WEST BK MID GLAMORGAN Transfers / Other",
                            "debit": 25.53,
                            "credit": None,
                            "balance": 3628.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Sep 2024",
                            "particulars": "BIFFA WASTE SERVIC Business Services > Cleaning, Maintenance and Exterminating",
                            "debit": 300.3,
                            "credit": None,
                            "balance": 3328.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Sep 2024",
                            "particulars": "Vikenias Cl10602060 Transfers / Other",
                            "debit": 373.24,
                            "credit": None,
                            "balance": 2954.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 380.52,
                            "credit": None,
                            "balance": 2574.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1732.93,
                            "balance": 4307.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1991.53,
                            "balance": 6298.92,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2407.21,
                            "balance": 8706.13,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 592.18,
                            "credit": None,
                            "balance": 8113.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1574.57,
                            "balance": 9688.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Sep 2024",
                            "particulars": "CASH IN P.O. SEP2453 GABALFA A@10:42465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 5515.0,
                            "balance": 15203.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Sep 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 11488.32,
                            "credit": None,
                            "balance": 3715.2,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 230.22,
                            "credit": None,
                            "balance": 3484.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Sep 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 470.1,
                            "credit": None,
                            "balance": 3014.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Sep 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 1210.6,
                            "credit": None,
                            "balance": 1804.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1835.22,
                            "balance": 3639.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Sep 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 2000.0,
                            "balance": 5639.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Sep 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 2000.0,
                            "credit": None,
                            "balance": 3639.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 166.18,
                            "credit": None,
                            "balance": 3473.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2083.74,
                            "balance": 5557.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Sep 2024",
                            "particulars": "Catshill Tran Transfers / Other",
                            "debit": 3000.0,
                            "credit": None,
                            "balance": 2557.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Sep 2024",
                            "particulars": "DELIVEROO LONDON Food and Drink > Restaurants and Takeaway > Deliveroo",
                            "debit": 20.27,
                            "credit": None,
                            "balance": 2536.79,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Sep 2024",
                            "particulars": "ESSO HEATHROW NORTLONDON Travel Expenditures > Fuel > Esso",
                            "debit": 57.86,
                            "credit": None,
                            "balance": 2478.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Sep 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 200.0,
                            "credit": None,
                            "balance": 2278.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Sep 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 218.4,
                            "credit": None,
                            "balance": 2060.53,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Sep 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 450.0,
                            "credit": None,
                            "balance": 1610.53,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 516.42,
                            "credit": None,
                            "balance": 1094.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Sep 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 650.0,
                            "balance": 1744.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2109.33,
                            "balance": 3853.44,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Sep 2024",
                            "particulars": "CENTRAL BILLING Transfers / Other",
                            "debit": 208.87,
                            "credit": None,
                            "balance": 3644.57,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Sep 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 912.88,
                            "credit": None,
                            "balance": 2731.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Sep 2024",
                            "particulars": "BCARD COMMERCIAL Financial Services > Credit Cards > Barclaycard",
                            "debit": 1283.82,
                            "credit": None,
                            "balance": 1447.87,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1884.07,
                            "balance": 3331.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2440.7,
                            "balance": 5772.64,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Sep 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2526.78,
                            "balance": 8299.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Oct 2024",
                            "particulars": "SHIRE LEASING PLC Financial Services > Equipment Finance > Shire Leasing",
                            "debit": 231.98,
                            "credit": None,
                            "balance": 8067.44,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 785.38,
                            "credit": None,
                            "balance": 7282.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Oct 2024",
                            "particulars": "CATSHILL FOOD & WIhelp back bal 2k Transfers / Other",
                            "debit": None,
                            "credit": 1000.0,
                            "balance": 8282.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2051.13,
                            "balance": 10333.19,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Oct 2024",
                            "particulars": "CASH IN P.O. OCT0153 GABALFA A@13:40465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 6561.0,
                            "balance": 16894.19,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Oct 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 12370.06,
                            "credit": None,
                            "balance": 4524.13,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Oct 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 560.36,
                            "credit": None,
                            "balance": 3963.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Oct 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 982.45,
                            "credit": None,
                            "balance": 2981.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2003.4,
                            "balance": 4984.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2435.76,
                            "credit": None,
                            "balance": 2548.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Oct 2024",
                            "particulars": "Hotel at Booking.cCambridge Travel Expenditures > Hotels and Other Accomodation",
                            "debit": 87.0,
                            "credit": None,
                            "balance": 2461.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1192.77,
                            "credit": None,
                            "balance": 1269.19,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1978.52,
                            "balance": 3247.71,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 193.2,
                            "credit": None,
                            "balance": 3054.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "TOTAL CHARGES TO 12SEP2024 Transfers / Other",
                            "debit": 237.82,
                            "credit": None,
                            "balance": 2816.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "Miss Libbie GunsteMiss Libbie Gunste Transfers / Other",
                            "debit": 281.6,
                            "credit": None,
                            "balance": 2535.09,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "Miss Z Loderick Wages Wages and Salaries > Wages",
                            "debit": 332.8,
                            "credit": None,
                            "balance": 2202.29,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "Aimee Edwards Wages Wages and Salaries > Wages",
                            "debit": 600.6,
                            "credit": None,
                            "balance": 1601.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "Miss E l pursey wages Wages and Salaries > Wages",
                            "debit": 750.7,
                            "credit": None,
                            "balance": 850.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "Janene Williams wages Wages and Salaries > Wages",
                            "debit": 767.6,
                            "credit": None,
                            "balance": 83.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "Bernadette driscolwages Transfers / Other",
                            "debit": 866.44,
                            "credit": None,
                            "balance": -783.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "S creedy wages Wages and Salaries > Wages",
                            "debit": 877.42,
                            "credit": None,
                            "balance": -1660.47,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "LD Mapstone wages Wages and Salaries > Wages",
                            "debit": 888.4,
                            "credit": None,
                            "balance": -2548.87,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "Mr Timothy D DeansWages Transfers / Other",
                            "debit": 943.32,
                            "credit": None,
                            "balance": -3492.19,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1193.66,
                            "credit": None,
                            "balance": -4685.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "Elisha Danielle Dewages Transfers / Other",
                            "debit": 1799.08,
                            "credit": None,
                            "balance": -6484.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "CATSHILL FOOD & WIHELP BACK BAL nil Transfers / Other",
                            "debit": None,
                            "credit": 2000.0,
                            "balance": -4484.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2015.1,
                            "balance": -2469.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Oct 2024",
                            "particulars": "CASH IN P.O. OCT0453 GABALFA A@12:32465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 2600.0,
                            "balance": 130.17,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Oct 2024",
                            "particulars": "VMS ROADCHEF RESTBMagor Food and Drink > Restaurants and Takeaway > Roadchef",
                            "debit": 15.98,
                            "credit": None,
                            "balance": 114.19,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 274.94,
                            "credit": None,
                            "balance": -160.75,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Oct 2024",
                            "particulars": "NEST Pension > Employee Pensions > NEST",
                            "debit": 279.05,
                            "credit": None,
                            "balance": -439.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Oct 2024",
                            "particulars": "CENTRAL BILLING Transfers / Other",
                            "debit": 384.03,
                            "credit": None,
                            "balance": -823.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1713.42,
                            "balance": 889.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1905.73,
                            "balance": 2795.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2553.96,
                            "balance": 5349.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 465.06,
                            "credit": None,
                            "balance": 4884.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1871.08,
                            "balance": 6755.3,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Oct 2024",
                            "particulars": "CASH IN P.O. OCT0853 GABALFA A@13:05465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 5723.0,
                            "balance": 12478.3,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Oct 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 12369.4,
                            "credit": None,
                            "balance": 108.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Oct 2024",
                            "particulars": "LUTHRA + SINGH RAJ Transfers / Other",
                            "debit": None,
                            "credit": 55.0,
                            "balance": 163.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Oct 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 469.59,
                            "credit": None,
                            "balance": -305.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Oct 2024",
                            "particulars": "CASH IN P.O. OCT0953 GABALFA A@13:40465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1400.0,
                            "balance": 1094.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1873.41,
                            "balance": 2967.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2964.14,
                            "credit": None,
                            "balance": 3.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Oct 2024",
                            "particulars": "Rajender singh lone Transfers / Other",
                            "debit": 55.0,
                            "credit": None,
                            "balance": -51.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Oct 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 139.08,
                            "credit": None,
                            "balance": -190.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Oct 2024",
                            "particulars": "BARCLAYCARD Financial Services > Credit Cards > Barclaycard",
                            "debit": 233.2,
                            "credit": None,
                            "balance": -423.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Oct 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 500.0,
                            "credit": None,
                            "balance": -923.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 742.23,
                            "credit": None,
                            "balance": -1665.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1739.93,
                            "balance": 74.0,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Oct 2024",
                            "particulars": "CHARGE RECALL S/0-D/D Misc Regular Payments",
                            "debit": 2.5,
                            "credit": None,
                            "balance": 71.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Oct 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 217.39,
                            "credit": None,
                            "balance": -145.89,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 323.66,
                            "credit": None,
                            "balance": -469.55,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Oct 2024",
                            "particulars": "CASH IN P.O. OCT1153 GABALFA A@13:35465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1030.0,
                            "balance": 560.45,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2089.31,
                            "balance": 2649.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Oct 2024",
                            "particulars": "REVERSAL OF 11-10 LENDINGCROWD Returned Payments",
                            "debit": None,
                            "credit": 2691.37,
                            "balance": 5341.13,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Oct 2024",
                            "particulars": "LENDINGCROWD Transfers / Other",
                            "debit": 2691.37,
                            "credit": None,
                            "balance": 2649.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Oct 2024",
                            "particulars": "JD supplier Gobalfa Transfers / Other",
                            "debit": 145.35,
                            "credit": None,
                            "balance": 2504.41,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Oct 2024",
                            "particulars": "DWR CYMRU WELSH WA Transfers / Other",
                            "debit": 36.5,
                            "credit": None,
                            "balance": 2467.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Oct 2024",
                            "particulars": "SIEMENS FINANCIAL Financial Services > General Financial Services > Siemens Financial Services",
                            "debit": 88.25,
                            "credit": None,
                            "balance": 2379.66,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Oct 2024",
                            "particulars": "RENTOKIL INITIAL Pension > Employee Pensions > Rentokil Initial",
                            "debit": 226.2,
                            "credit": None,
                            "balance": 2153.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Oct 2024",
                            "particulars": "CLOSE-SHIELD INS Insurance > General Insurance",
                            "debit": 254.1,
                            "credit": None,
                            "balance": 1899.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Oct 2024",
                            "particulars": "CENTRAL BILLING Transfers / Other",
                            "debit": 303.72,
                            "credit": None,
                            "balance": 1595.64,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Oct 2024",
                            "particulars": "COSTA EXPRESS LTD Food and Drink > Restaurants and Takeaway > Costa",
                            "debit": 540.76,
                            "credit": None,
                            "balance": 1054.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1024.25,
                            "credit": None,
                            "balance": 30.63,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1666.77,
                            "balance": 1697.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1836.91,
                            "balance": 3534.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2196.35,
                            "balance": 5730.66,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Oct 2024",
                            "particulars": "AIR PRODUCTS PLC Supplies > Chemicals and Fuels > Air Products",
                            "debit": 226.42,
                            "credit": None,
                            "balance": 5504.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 408.99,
                            "credit": None,
                            "balance": 5095.25,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Oct 2024",
                            "particulars": "CARDIFF CO Tax > Council Payments > Cardiff Council",
                            "debit": 605.0,
                            "credit": None,
                            "balance": 4490.25,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1644.21,
                            "balance": 6134.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Oct 2024",
                            "particulars": "CASH IN P.O. OCT1553 GABALFA A@10:57465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 6150.0,
                            "balance": 12284.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Oct 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 11661.76,
                            "credit": None,
                            "balance": 622.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Oct 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 360.0,
                            "balance": 982.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Oct 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 506.82,
                            "credit": None,
                            "balance": 475.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Oct 2024",
                            "particulars": "CASH IN P.O. OCT1653 GABALFA A@11:55465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1525.0,
                            "balance": 2000.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1873.63,
                            "credit": None,
                            "balance": 127.25,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2255.69,
                            "balance": 2382.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Oct 2024",
                            "particulars": "E.ON NEXT LTD Utilities > Energy > E.ON",
                            "debit": 2377.84,
                            "credit": None,
                            "balance": 5.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Oct 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 360.0,
                            "credit": None,
                            "balance": -354.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1648.9,
                            "credit": None,
                            "balance": -2003.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2220.8,
                            "balance": 217.0,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Oct 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 175.4,
                            "credit": None,
                            "balance": 41.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Oct 2024",
                            "particulars": "SINGH A HELP Transfers / Other",
                            "debit": None,
                            "credit": 200.0,
                            "balance": 241.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Oct 2024",
                            "particulars": "Dhamecha Foods LtdGOD48M0KJHJ1QUN5RF Food and Drink > Supermarket",
                            "debit": 1000.0,
                            "credit": None,
                            "balance": -758.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Oct 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 1035.17,
                            "credit": None,
                            "balance": -1793.57,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1113.17,
                            "credit": None,
                            "balance": -2906.74,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Oct 2024",
                            "particulars": "CASH IN P.O. OCT1853 GABALFA A@14:28465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 1275.0,
                            "balance": -1631.74,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1894.71,
                            "balance": 262.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Oct 2024",
                            "particulars": "BT GROUP PLC Utilities > Internet, TV and Phone > BT",
                            "debit": 71.16,
                            "credit": None,
                            "balance": 191.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Oct 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 160.0,
                            "credit": None,
                            "balance": 31.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 475.41,
                            "credit": None,
                            "balance": -443.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1762.98,
                            "balance": 1319.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2150.95,
                            "balance": 3470.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2438.96,
                            "balance": 5909.29,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Oct 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 246.4,
                            "credit": None,
                            "balance": 5662.89,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 800.14,
                            "credit": None,
                            "balance": 4862.75,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Oct 2024",
                            "particulars": "DINVIN TR LTD SW HELP Transfers / Other",
                            "debit": None,
                            "credit": 1400.0,
                            "balance": 6262.75,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Oct 2024",
                            "particulars": "JK CONVENIENCE STOTRANSFER Transfers / Other",
                            "debit": None,
                            "credit": 1500.0,
                            "balance": 7762.75,
                            "matched_company": "J&K CONVENIENCE STORE LIMITED",
                            "similarity_score": 70.17,
                            "is_matched": True
                        },
                        {
                            "date": "22 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1992.02,
                            "balance": 9754.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Oct 2024",
                            "particulars": "LENDINGCROWD Transfers / Other",
                            "debit": 2691.37,
                            "credit": None,
                            "balance": 7063.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Oct 2024",
                            "particulars": "CASH IN P.O. OCT2253 GABALFA A@11:39465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 5180.0,
                            "balance": 12243.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Oct 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 12229.13,
                            "credit": None,
                            "balance": 14.27,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Oct 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 400.0,
                            "credit": None,
                            "balance": -385.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Oct 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 531.76,
                            "credit": None,
                            "balance": -917.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Oct 2024",
                            "particulars": "CASH IN P.O. OCT2353 GABALFA A@11:46465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 600.0,
                            "balance": -317.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1703.4,
                            "credit": None,
                            "balance": -2020.89,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2035.94,
                            "balance": 15.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 567.27,
                            "credit": None,
                            "balance": -552.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Oct 2024",
                            "particulars": "Jk convenience stoRe Transfers / Other",
                            "debit": 1200.0,
                            "credit": None,
                            "balance": -1752.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1822.16,
                            "balance": 69.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Oct 2024",
                            "particulars": "LENDINGCROWD Transfers / Other",
                            "debit": 75.0,
                            "credit": None,
                            "balance": -5.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Oct 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 224.25,
                            "credit": None,
                            "balance": -229.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Oct 2024",
                            "particulars": "Jk convenience stoRe Transfers / Other",
                            "debit": 300.0,
                            "credit": None,
                            "balance": -529.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Oct 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 379.25,
                            "credit": None,
                            "balance": -908.56,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 540.11,
                            "credit": None,
                            "balance": -1448.67,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Oct 2024",
                            "particulars": "CASH IN P.O. OCT2553 GABALFA A@15:05465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1290.0,
                            "balance": -158.67,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1633.29,
                            "balance": 1474.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Oct 2024",
                            "particulars": "BIFFA WASTE SERVIC Business Services > Cleaning, Maintenance and Exterminating",
                            "debit": 240.24,
                            "credit": None,
                            "balance": 1234.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 262.92,
                            "credit": None,
                            "balance": 971.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Oct 2024",
                            "particulars": "CENTRAL BILLING Transfers / Other",
                            "debit": 363.64,
                            "credit": None,
                            "balance": 607.82,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1842.11,
                            "balance": 2449.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2034.12,
                            "balance": 4484.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2431.74,
                            "balance": 6915.79,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 828.32,
                            "credit": None,
                            "balance": 6087.47,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1953.77,
                            "balance": 8041.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Oct 2024",
                            "particulars": "CASH IN P.O. OCT2953 GABALFA A@10:44465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 5495.0,
                            "balance": 13536.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Oct 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 12534.91,
                            "credit": None,
                            "balance": 1001.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Oct 2024",
                            "particulars": "Vikenias Cl10602060 Transfers / Other",
                            "debit": 346.42,
                            "credit": None,
                            "balance": 654.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Oct 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 625.23,
                            "credit": None,
                            "balance": 29.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1549.94,
                            "credit": None,
                            "balance": -1520.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2021.49,
                            "balance": 501.23,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Oct 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 900.0,
                            "credit": None,
                            "balance": -398.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Oct 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1332.88,
                            "credit": None,
                            "balance": -1731.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Oct 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1739.95,
                            "balance": 8.3,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Nov 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 197.1,
                            "credit": None,
                            "balance": -188.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Nov 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 225.92,
                            "credit": None,
                            "balance": -414.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Nov 2024",
                            "particulars": "SHIRE LEASING PLC Financial Services > Equipment Finance > Shire Leasing",
                            "debit": 231.98,
                            "credit": None,
                            "balance": -646.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 712.9,
                            "credit": None,
                            "balance": -1359.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "01 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2157.28,
                            "balance": 797.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Nov 2024",
                            "particulars": "TOTAL CHARGES TO 12OCT2024 Transfers / Other",
                            "debit": 439.09,
                            "credit": None,
                            "balance": 358.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 612.19,
                            "credit": None,
                            "balance": -253.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2058.44,
                            "balance": 1804.84,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2140.81,
                            "balance": 3945.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2465.31,
                            "balance": 6410.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Nov 2024",
                            "particulars": "Miss Libbie GunsteWages Transfers / Other",
                            "debit": 281.6,
                            "credit": None,
                            "balance": 6129.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Nov 2024",
                            "particulars": "Miss Z Loderick Wages Wages and Salaries > Wages",
                            "debit": 288.0,
                            "credit": None,
                            "balance": 5841.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Nov 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 400.0,
                            "balance": 6241.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 507.56,
                            "credit": None,
                            "balance": 5733.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Nov 2024",
                            "particulars": "Mr Timothy D DeansWages Transfers / Other",
                            "debit": 734.65,
                            "credit": None,
                            "balance": 4999.15,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Nov 2024",
                            "particulars": "Miss E l pursey wages Wages and Salaries > Wages",
                            "debit": 739.09,
                            "credit": None,
                            "balance": 4260.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Nov 2024",
                            "particulars": "Janene Williams wages Wages and Salaries > Wages",
                            "debit": 767.6,
                            "credit": None,
                            "balance": 3492.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Nov 2024",
                            "particulars": "Bernadette driscolwages Transfers / Other",
                            "debit": 877.42,
                            "credit": None,
                            "balance": 2615.04,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Nov 2024",
                            "particulars": "S creedy wages Wages and Salaries > Wages",
                            "debit": 877.42,
                            "credit": None,
                            "balance": 1737.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Nov 2024",
                            "particulars": "LD Mapstone wages Wages and Salaries > Wages",
                            "debit": 987.25,
                            "credit": None,
                            "balance": 750.37,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Nov 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 1000.0,
                            "balance": 1750.37,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1706.65,
                            "balance": 3457.02,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Nov 2024",
                            "particulars": "JK CONVENIENCE STOTRANSFER Transfers / Other",
                            "debit": None,
                            "credit": 4000.0,
                            "balance": 7457.02,
                            "matched_company": "J&K CONVENIENCE STORE LIMITED",
                            "similarity_score": 70.17,
                            "is_matched": True
                        },
                        {
                            "date": "05 Nov 2024",
                            "particulars": "CASH IN P.O. NOV0553 GABALFA A@11:45465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 4665.0,
                            "balance": 12122.02,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Nov 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 11993.68,
                            "credit": None,
                            "balance": 128.34,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Nov 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 427.73,
                            "credit": None,
                            "balance": -299.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Nov 2024",
                            "particulars": "Aimee Edwards Wages Wages and Salaries > Wages",
                            "debit": 954.3,
                            "credit": None,
                            "balance": -1253.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Nov 2024",
                            "particulars": "CASH IN P.O. NOV0653 GABALFA A@11:49465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1690.0,
                            "balance": 436.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1796.79,
                            "balance": 2233.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2092.26,
                            "credit": None,
                            "balance": 140.84,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 799.67,
                            "credit": None,
                            "balance": -658.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Nov 2024",
                            "particulars": "Rajender singh lone Transfers / Other",
                            "debit": 800.0,
                            "credit": None,
                            "balance": -1458.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Nov 2024",
                            "particulars": "CASH IN P.O. NOV0753 GABALFA A@11:04465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1285.0,
                            "balance": -173.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Nov 2024",
                            "particulars": "Elisha Danielle Dewages Transfers / Other",
                            "debit": 1799.08,
                            "credit": None,
                            "balance": -1972.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1983.63,
                            "balance": 10.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Nov 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 210.22,
                            "credit": None,
                            "balance": -199.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 433.45,
                            "credit": None,
                            "balance": -632.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Nov 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 581.8,
                            "credit": None,
                            "balance": -1214.75,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2259.64,
                            "balance": 1044.89,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Nov 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 200.0,
                            "balance": 1244.89,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Nov 2024",
                            "particulars": "JD Supplier ltd Gobalfa Transfers / Other",
                            "debit": 500.47,
                            "credit": None,
                            "balance": 744.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Nov 2024",
                            "particulars": "JD Supplier ltd Spar Gobalfa Food and Drink > Newsagents and Convenience Stores > SPAR",
                            "debit": 692.35,
                            "credit": None,
                            "balance": 52.07,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Nov 2024",
                            "particulars": "BARCLAYCARD Financial Services > Credit Cards > Barclaycard",
                            "debit": 234.9,
                            "credit": None,
                            "balance": -182.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 556.48,
                            "credit": None,
                            "balance": -739.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Nov 2024",
                            "particulars": "CENTRAL BILLING Transfers / Other",
                            "debit": 621.39,
                            "credit": None,
                            "balance": -1360.7,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Nov 2024",
                            "particulars": "HMRC PAYE 008089127334 Tax > PAYE > HMRC PAYE",
                            "debit": 649.66,
                            "credit": None,
                            "balance": -2010.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Nov 2024",
                            "particulars": "DinVin investment Help back Investments",
                            "debit": 1000.0,
                            "credit": None,
                            "balance": -3010.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1518.1,
                            "balance": -1492.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1793.5,
                            "balance": 301.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2497.53,
                            "balance": 2798.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Nov 2024",
                            "particulars": "LENDINGCROWD Transfers / Other",
                            "debit": 2691.37,
                            "credit": None,
                            "balance": 107.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Nov 2024",
                            "particulars": "CASH IN P.O. NOV1153 GABALFA A@11:04465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 4629.0,
                            "balance": 4736.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Nov 2024",
                            "particulars": "CHARGE RECALL S/0-D/D Misc Regular Payments",
                            "debit": 2.5,
                            "credit": None,
                            "balance": 4733.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Nov 2024",
                            "particulars": "SIEMENS FINANCIAL Financial Services > General Financial Services > Siemens Financial Services",
                            "debit": 88.25,
                            "credit": None,
                            "balance": 4645.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 95.86,
                            "credit": None,
                            "balance": 4549.79,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Nov 2024",
                            "particulars": "CASH IN P.O. NOV1253 GABALFA A@15:40465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 300.0,
                            "balance": 4849.79,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Nov 2024",
                            "particulars": "NEST Pension > Employee Pensions > NEST",
                            "debit": 302.67,
                            "credit": None,
                            "balance": 4547.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1779.86,
                            "balance": 6326.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Nov 2024",
                            "particulars": "CASH IN P.O. NOV1253 GABALFA A@13:37465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 2015.0,
                            "balance": 8341.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Nov 2024",
                            "particulars": "DINVIN INVESTMENT help Investments",
                            "debit": None,
                            "credit": 3000.0,
                            "balance": 11341.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Nov 2024",
                            "particulars": "HMRC E VAT Tax > VAT > HMRC VAT",
                            "debit": 4157.65,
                            "credit": None,
                            "balance": 7184.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Nov 2024",
                            "particulars": "DAGENHAM ENTERPRISHELP Transfers / Other",
                            "debit": None,
                            "credit": 5770.0,
                            "balance": 12954.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Nov 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 12656.35,
                            "credit": None,
                            "balance": 297.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Nov 2024",
                            "particulars": "AF Blakemore son l28709 Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 12656.35,
                            "credit": None,
                            "balance": -12358.37,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Nov 2024",
                            "particulars": "REVERSAL OF 12-11 AF BLAKEMORE CRED Returned Payments",
                            "debit": None,
                            "credit": 12656.35,
                            "balance": 297.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Nov 2024",
                            "particulars": "Rajender singh lottp Transfers / Other",
                            "debit": 312.32,
                            "credit": None,
                            "balance": -14.34,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Nov 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 452.88,
                            "credit": None,
                            "balance": -467.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Nov 2024",
                            "particulars": "Dagenham enterprisHelpback Transfers / Other",
                            "debit": 1000.0,
                            "credit": None,
                            "balance": -1467.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Nov 2024",
                            "particulars": "CASH IN P.O. NOV1353 GABALFA A@14:30465941XXXXXX3443 Cash Deposit",
                            "debit": None,
                            "credit": 1000.0,
                            "balance": -467.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1404.75,
                            "credit": None,
                            "balance": -1871.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2155.15,
                            "balance": 283.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Nov 2024",
                            "particulars": "DWR CYMRU WELSH WA Transfers / Other",
                            "debit": 84.0,
                            "credit": None,
                            "balance": 199.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Nov 2024",
                            "particulars": "CLOSE-SHIELD INS Insurance > General Insurance",
                            "debit": 254.1,
                            "credit": None,
                            "balance": -54.92,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Nov 2024",
                            "particulars": "COSTA EXPRESS LTD Food and Drink > Restaurants and Takeaway > Costa",
                            "debit": 685.71,
                            "credit": None,
                            "balance": -740.63,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1225.69,
                            "credit": None,
                            "balance": -1966.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2389.33,
                            "balance": 423.01,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Nov 2024",
                            "particulars": "AIR PRODUCTS PLC Supplies > Chemicals and Fuels > Air Products",
                            "debit": 65.88,
                            "credit": None,
                            "balance": 357.13,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Nov 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 186.6,
                            "credit": None,
                            "balance": 170.53,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Nov 2024",
                            "particulars": "CARDIFF CO Tax > Council Payments > Cardiff Council",
                            "debit": 605.0,
                            "credit": None,
                            "balance": -434.47,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 712.86,
                            "credit": None,
                            "balance": -1147.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Nov 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 1000.0,
                            "credit": None,
                            "balance": -2147.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "15 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2223.39,
                            "balance": 76.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1187.16,
                            "credit": None,
                            "balance": -1111.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1711.53,
                            "balance": 600.43,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2234.92,
                            "balance": 2835.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2362.61,
                            "balance": 5197.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Nov 2024",
                            "particulars": "CASH IN P.O. NOV1953 GABALFA A@14:57465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 600.0,
                            "balance": 5797.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 926.47,
                            "credit": None,
                            "balance": 4871.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1756.24,
                            "balance": 6627.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Nov 2024",
                            "particulars": "E.ON NEXT LTD Utilities > Energy > E.ON",
                            "debit": 2455.92,
                            "credit": None,
                            "balance": 4171.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Nov 2024",
                            "particulars": "JK CONVENIENCE STOTRANSFER Transfers / Other",
                            "debit": None,
                            "credit": 3200.0,
                            "balance": 7371.81,
                            "matched_company": "J&K CONVENIENCE STORE LIMITED",
                            "similarity_score": 70.17,
                            "is_matched": True
                        },
                        {
                            "date": "19 Nov 2024",
                            "particulars": "CASH IN P.O. NOV1953 GABALFA A@14:56465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 7683.0,
                            "balance": 15054.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Nov 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 14993.64,
                            "credit": None,
                            "balance": 61.17,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Nov 2024",
                            "particulars": "BT GROUP PLC Utilities > Internet, TV and Phone > BT",
                            "debit": 71.16,
                            "credit": None,
                            "balance": -9.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Nov 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 160.0,
                            "credit": None,
                            "balance": -169.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Nov 2024",
                            "particulars": "ROCKINGH LTD SW RAJ Transfers / Other",
                            "debit": None,
                            "credit": 200.0,
                            "balance": 30.01,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Nov 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 579.78,
                            "credit": None,
                            "balance": -549.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Nov 2024",
                            "particulars": "CASH IN P.O. NOV2053 GABALFA A@12:07465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 886.5,
                            "balance": 336.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1683.25,
                            "balance": 2019.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1985.5,
                            "credit": None,
                            "balance": 34.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Nov 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 200.0,
                            "credit": None,
                            "balance": -165.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 916.13,
                            "credit": None,
                            "balance": -1081.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Nov 2024",
                            "particulars": "DinVin investment Help back Investments",
                            "debit": 1000.0,
                            "credit": None,
                            "balance": -2081.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Nov 2024",
                            "particulars": "CASH IN HSBC NOV21Uxbridge @14:33465941XXXXXX9156 Cash Deposit",
                            "debit": None,
                            "credit": 1000.0,
                            "balance": -1081.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Nov 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 1000.0,
                            "credit": None,
                            "balance": -2081.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2179.09,
                            "balance": 97.44,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Nov 2024",
                            "particulars": "Dagenham enterprisHelp back Transfers / Other",
                            "debit": 3000.0,
                            "credit": None,
                            "balance": -2902.56,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "21 Nov 2024",
                            "particulars": "CASH IN HSBC NOV21Uxbridge @14:31465941XXXXXX9156 Cash Deposit",
                            "debit": None,
                            "credit": 3000.0,
                            "balance": 97.44,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Nov 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 198.2,
                            "credit": None,
                            "balance": -100.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Nov 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 588.4,
                            "credit": None,
                            "balance": -689.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 688.34,
                            "credit": None,
                            "balance": -1377.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "22 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2227.49,
                            "balance": 849.99,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Nov 2024",
                            "particulars": "DELIVEROO LONDON Food and Drink > Restaurants and Takeaway > Deliveroo",
                            "debit": 24.52,
                            "credit": None,
                            "balance": 825.47,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Nov 2024",
                            "particulars": "ABRACO LONDON Transfers / Other",
                            "debit": 30.9,
                            "credit": None,
                            "balance": 794.57,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Nov 2024",
                            "particulars": "ESSO HEATHROW NORTLONDON Travel Expenditures > Fuel > Esso",
                            "debit": 75.81,
                            "credit": None,
                            "balance": 718.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Nov 2024",
                            "particulars": "CENTRAL BILLING Transfers / Other",
                            "debit": 231.91,
                            "credit": None,
                            "balance": 486.85,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Nov 2024",
                            "particulars": "BIFFA WASTE SERVIC Business Services > Cleaning, Maintenance and Exterminating",
                            "debit": 240.24,
                            "credit": None,
                            "balance": 246.61,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Nov 2024",
                            "particulars": "BOOKER LTD - 38578WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 280.95,
                            "credit": None,
                            "balance": -34.34,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 891.18,
                            "credit": None,
                            "balance": -925.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1793.72,
                            "balance": 868.2,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1980.14,
                            "balance": 2848.34,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "25 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2678.14,
                            "balance": 5526.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Nov 2024",
                            "particulars": "LUTHRA + SINGH RAJ Transfers / Other",
                            "debit": None,
                            "credit": 300.0,
                            "balance": 5826.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Nov 2024",
                            "particulars": "CASH IN P.O. NOV2653 GABALFA A@13:13465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 400.0,
                            "balance": 6226.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Nov 2024",
                            "particulars": "DAGENHAM ENTERPRISHELP Transfers / Other",
                            "debit": None,
                            "credit": 600.0,
                            "balance": 6826.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 735.33,
                            "credit": None,
                            "balance": 6091.15,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1964.43,
                            "balance": 8055.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Nov 2024",
                            "particulars": "CASH IN P.O. NOV2653 GABALFA A@11:35465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 4465.0,
                            "balance": 12520.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "26 Nov 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 12513.34,
                            "credit": None,
                            "balance": 7.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Nov 2024",
                            "particulars": "Rajender singh lone Transfers / Other",
                            "debit": 400.0,
                            "credit": None,
                            "balance": -392.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Nov 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 634.6,
                            "credit": None,
                            "balance": -1027.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Nov 2024",
                            "particulars": "CASH IN P.O. NOV2753 GABALFA A@11:42465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1156.5,
                            "balance": 129.14,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2045.6,
                            "balance": 2174.74,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2152.42,
                            "credit": None,
                            "balance": 22.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Nov 2024",
                            "particulars": "JD Supplier ltd Gobalfa 20th oct Transfers / Other",
                            "debit": 470.83,
                            "credit": None,
                            "balance": -448.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Nov 2024",
                            "particulars": "Dagenham enterprisre Transfers / Other",
                            "debit": 500.0,
                            "credit": None,
                            "balance": -948.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Nov 2024",
                            "particulars": "Dagenham enterprisre Transfers / Other",
                            "debit": 700.0,
                            "credit": None,
                            "balance": -1648.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Nov 2024",
                            "particulars": "CASH IN P.O. NOV2853 GABALFA A@10:25465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1126.0,
                            "balance": -522.51,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1414.85,
                            "credit": None,
                            "balance": -1937.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "28 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2119.38,
                            "balance": 182.02,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Nov 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 198.6,
                            "credit": None,
                            "balance": -16.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Nov 2024",
                            "particulars": "Rajender singh Return Transfers / Other",
                            "debit": 300.0,
                            "credit": None,
                            "balance": -316.58,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Nov 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 604.9,
                            "credit": None,
                            "balance": -921.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Nov 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 822.23,
                            "credit": None,
                            "balance": -1743.71,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Nov 2024",
                            "particulars": "BCARD COMMERCIAL Financial Services > Credit Cards > Barclaycard",
                            "debit": 1426.6,
                            "credit": None,
                            "balance": -3170.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Nov 2024",
                            "particulars": "CASH IN P.O. NOV2953 GABALFA A@11:37465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1546.49,
                            "balance": -1623.82,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "29 Nov 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2241.29,
                            "balance": 617.47,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Dec 2024",
                            "particulars": "SHIRE LEASING PLC Financial Services > Equipment Finance > Shire Leasing",
                            "debit": 231.98,
                            "credit": None,
                            "balance": 385.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 661.21,
                            "credit": None,
                            "balance": -275.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1714.18,
                            "balance": 1438.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2107.22,
                            "balance": 3545.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2907.32,
                            "balance": 6453.0,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 925.93,
                            "credit": None,
                            "balance": 5527.07,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Dec 2024",
                            "particulars": "JK CONVENIENCE STOTRANSFER Transfers / Other",
                            "debit": None,
                            "credit": 1400.0,
                            "balance": 6927.07,
                            "matched_company": "J&K CONVENIENCE STORE LIMITED",
                            "similarity_score": 70.17,
                            "is_matched": True
                        },
                        {
                            "date": "03 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1671.64,
                            "balance": 8598.71,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Dec 2024",
                            "particulars": "CASH IN P.O. DEC0353 GABALFA A@10:45465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 5295.0,
                            "balance": 13893.71,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Dec 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 13890.71,
                            "credit": None,
                            "balance": 3.0,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Dec 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 426.81,
                            "credit": None,
                            "balance": -423.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Dec 2024",
                            "particulars": "TOTAL CHARGES TO 12NOV2024 Transfers / Other",
                            "debit": 568.99,
                            "credit": None,
                            "balance": -992.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Dec 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 709.57,
                            "credit": None,
                            "balance": -1702.37,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Dec 2024",
                            "particulars": "Vikenias Cl10602060 Transfers / Other",
                            "debit": 767.7,
                            "credit": None,
                            "balance": -2470.07,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Dec 2024",
                            "particulars": "CASH IN P.O. DEC0453 GABALFA A@11:49465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1178.0,
                            "balance": -1292.07,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Dec 2024",
                            "particulars": "Jk convenience stoRe Transfers / Other",
                            "debit": 1400.0,
                            "credit": None,
                            "balance": -2692.07,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1876.81,
                            "credit": None,
                            "balance": -4568.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2269.32,
                            "balance": -2299.56,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "04 Dec 2024",
                            "particulars": "Iwoca Ozone Limite4JU2E2MDUJDNB Financial Services > Loans > Iwoca Ltd",
                            "debit": None,
                            "credit": 26000.0,
                            "balance": 23700.44,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "Miss Z Loderick Wages Wages and Salaries > Wages",
                            "debit": 275.2,
                            "credit": None,
                            "balance": 23425.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "Miss Libbie GunsteWages Transfers / Other",
                            "debit": 467.2,
                            "credit": None,
                            "balance": 22958.04,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "Mr Timothy D DeansWages Transfers / Other",
                            "debit": 734.65,
                            "credit": None,
                            "balance": 22223.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "Janene Williams wages Wages and Salaries > Wages",
                            "debit": 767.6,
                            "credit": None,
                            "balance": 21455.79,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "Aimee Edwards Wages Wages and Salaries > Wages",
                            "debit": 822.51,
                            "credit": None,
                            "balance": 20633.28,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "LD Mapstone wages Wages and Salaries > Wages",
                            "debit": 866.44,
                            "credit": None,
                            "balance": 19766.84,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "Bernadette driscolwages Transfers / Other",
                            "debit": 877.42,
                            "credit": None,
                            "balance": 18889.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "S creedy wages Wages and Salaries > Wages",
                            "debit": 877.45,
                            "credit": None,
                            "balance": 18011.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "Miss E l pursey wages Wages and Salaries > Wages",
                            "debit": 904.14,
                            "credit": None,
                            "balance": 17107.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 1000.0,
                            "credit": None,
                            "balance": 16107.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1161.63,
                            "credit": None,
                            "balance": 14946.2,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "Elisha Danielle Dewages Transfers / Other",
                            "debit": 1799.08,
                            "credit": None,
                            "balance": 13147.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "DinVin investment Help back Investments",
                            "debit": 2000.0,
                            "credit": None,
                            "balance": 11147.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "Rajender singh Return Transfers / Other",
                            "debit": 2000.0,
                            "credit": None,
                            "balance": 9147.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "Narayanaleela wholGobalfa Transfers / Other",
                            "debit": 2195.75,
                            "credit": None,
                            "balance": 6951.37,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2298.45,
                            "balance": 9249.82,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Dec 2024",
                            "particulars": "Dhamecha Foods LtdR3LSLWSHEYIBBKYAJO Food and Drink > Supermarket",
                            "debit": 2358.47,
                            "credit": None,
                            "balance": 6891.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Dec 2024",
                            "particulars": "DELIVEROO LONDON Food and Drink > Restaurants and Takeaway > Deliveroo",
                            "debit": 24.52,
                            "credit": None,
                            "balance": 6866.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Dec 2024",
                            "particulars": "DELHIWALA SOUTHALL Transfers / Other",
                            "debit": 32.0,
                            "credit": None,
                            "balance": 6834.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Dec 2024",
                            "particulars": "AMAZON* 5A06H1955 LONDON Amazon",
                            "debit": 115.3,
                            "credit": None,
                            "balance": 6719.53,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Dec 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 177.9,
                            "credit": None,
                            "balance": 6541.63,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Dec 2024",
                            "particulars": "WWW.CORE-RETAIL.COINTERNET Transfers / Other",
                            "debit": 450.0,
                            "credit": None,
                            "balance": 6091.63,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Dec 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 468.38,
                            "credit": None,
                            "balance": 5623.25,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1076.07,
                            "credit": None,
                            "balance": 4547.18,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2189.01,
                            "balance": 6736.19,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Dec 2024",
                            "particulars": "BP HAYES FS102 SOUTHALL MIDD Transfers / Other",
                            "debit": 79.77,
                            "credit": None,
                            "balance": 6656.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Dec 2024",
                            "particulars": "CENTRAL BILLING Transfers / Other",
                            "debit": 668.04,
                            "credit": None,
                            "balance": 5988.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1293.54,
                            "credit": None,
                            "balance": 4694.84,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1890.78,
                            "balance": 6585.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1934.06,
                            "balance": 8519.68,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 3214.96,
                            "balance": 11734.64,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Dec 2024",
                            "particulars": "BARCLAYCARD Financial Services > Credit Cards > Barclaycard",
                            "debit": 240.27,
                            "credit": None,
                            "balance": 11494.37,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 861.93,
                            "credit": None,
                            "balance": 10632.44,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1888.15,
                            "balance": 12520.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Dec 2024",
                            "particulars": "CASH IN P.O. DEC1053 GABALFA A@12:15465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 6111.5,
                            "balance": 18632.09,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Dec 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 14203.14,
                            "credit": None,
                            "balance": 4428.95,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Dec 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 441.36,
                            "credit": None,
                            "balance": 3987.59,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Dec 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 710.38,
                            "credit": None,
                            "balance": 3277.21,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Dec 2024",
                            "particulars": "CASH IN P.O. DEC1153 GABALFA A@12:21465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1745.0,
                            "balance": 5022.21,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2148.51,
                            "balance": 7170.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2413.66,
                            "credit": None,
                            "balance": 4757.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "11 Dec 2024",
                            "particulars": "LENDINGCROWD Transfers / Other",
                            "debit": 2691.37,
                            "credit": None,
                            "balance": 2065.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Dec 2024",
                            "particulars": "SIEMENS FINANCIAL Financial Services > General Financial Services > Siemens Financial Services",
                            "debit": 88.25,
                            "credit": None,
                            "balance": 1977.44,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Dec 2024",
                            "particulars": "NEST Pension > Employee Pensions > NEST",
                            "debit": 296.29,
                            "credit": None,
                            "balance": 1681.15,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Dec 2024",
                            "particulars": "JD Supplier ltd Gobalfa 13 oct Transfers / Other",
                            "debit": 538.46,
                            "credit": None,
                            "balance": 1142.69,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Dec 2024",
                            "particulars": "JD Supplier ltd Spar Gobalfa 27 no Food and Drink > Newsagents and Convenience Stores > SPAR",
                            "debit": 611.35,
                            "credit": None,
                            "balance": 531.34,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Dec 2024",
                            "particulars": "ITV STDS- QSP CH ITV STDS- QSP CH Transfers / Other",
                            "debit": None,
                            "credit": 800.0,
                            "balance": 1331.34,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1132.11,
                            "credit": None,
                            "balance": 199.23,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "12 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2072.03,
                            "balance": 2271.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Dec 2024",
                            "particulars": "Siragro Hayes Transfers / Other",
                            "debit": 2.95,
                            "credit": None,
                            "balance": 2268.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Dec 2024",
                            "particulars": "EG GREGGS STOCK BLACKBURN Food and Drink > Restaurants and Takeaway > Greggs",
                            "debit": 9.25,
                            "credit": None,
                            "balance": 2259.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Dec 2024",
                            "particulars": "Good Cod Hayes Hayes Transfers / Other",
                            "debit": 11.74,
                            "credit": None,
                            "balance": 2247.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Dec 2024",
                            "particulars": "DELHIWALA SOUTHALL Transfers / Other",
                            "debit": 17.0,
                            "credit": None,
                            "balance": 2230.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Dec 2024",
                            "particulars": "DELIVEROO LONDON Food and Drink > Restaurants and Takeaway > Deliveroo",
                            "debit": 39.38,
                            "credit": None,
                            "balance": 2190.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Dec 2024",
                            "particulars": "ESSO HEATHROW NORTLONDON Travel Expenditures > Fuel > Esso",
                            "debit": 80.11,
                            "credit": None,
                            "balance": 2110.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Dec 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 202.5,
                            "credit": None,
                            "balance": 1908.33,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Dec 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 263.83,
                            "credit": None,
                            "balance": 1644.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Dec 2024",
                            "particulars": "FAIR DEAL CASH & CSOUTHALL Transfers / Other",
                            "debit": 300.56,
                            "credit": None,
                            "balance": 1343.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Dec 2024",
                            "particulars": "Rockingham food wre Transfers / Other",
                            "debit": 500.0,
                            "credit": None,
                            "balance": 843.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1055.2,
                            "credit": None,
                            "balance": -211.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2147.68,
                            "balance": 1936.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Dec 2024",
                            "particulars": "BP MOTO CHIEVELEY THATCHAM. BER Transfers / Other",
                            "debit": 6.0,
                            "credit": None,
                            "balance": 1930.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Dec 2024",
                            "particulars": "DWR CYMRU WELSH WA Transfers / Other",
                            "debit": 84.0,
                            "credit": None,
                            "balance": 1846.42,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Dec 2024",
                            "particulars": "AIR PRODUCTS PLC Supplies > Chemicals and Fuels > Air Products",
                            "debit": 225.52,
                            "credit": None,
                            "balance": 1620.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 319.37,
                            "credit": None,
                            "balance": 1301.53,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Dec 2024",
                            "particulars": "COSTA EXPRESS LTD Food and Drink > Restaurants and Takeaway > Costa",
                            "debit": 558.41,
                            "credit": None,
                            "balance": 743.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Dec 2024",
                            "particulars": "CARDIFF CO Tax > Council Payments > Cardiff Council",
                            "debit": 605.0,
                            "credit": None,
                            "balance": 138.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1859.5,
                            "balance": 1997.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2136.78,
                            "balance": 4134.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "16 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2936.13,
                            "balance": 7070.53,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Dec 2024",
                            "particulars": "SQ *HICH LTD Peterhead Transfers / Other",
                            "debit": 795.0,
                            "credit": None,
                            "balance": 6275.53,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 966.15,
                            "credit": None,
                            "balance": 5309.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1615.74,
                            "balance": 6925.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Dec 2024",
                            "particulars": "CASH IN P.O. DEC1753 GABALFA A@13:05465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 5394.15,
                            "balance": 12319.27,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "17 Dec 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 11051.33,
                            "credit": None,
                            "balance": 1267.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Dec 2024",
                            "particulars": "JK CONVENIENCE STOTRANSFER Transfers / Other",
                            "debit": None,
                            "credit": 450.0,
                            "balance": 1717.94,
                            "matched_company": "J&K CONVENIENCE STORE LIMITED",
                            "similarity_score": 70.17,
                            "is_matched": True
                        },
                        {
                            "date": "18 Dec 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 573.4,
                            "credit": None,
                            "balance": 1144.54,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Dec 2024",
                            "particulars": "CASH IN P.O. DEC1853 GABALFA A@12:29465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 1355.0,
                            "balance": 2499.54,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1712.23,
                            "balance": 4211.77,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1811.86,
                            "credit": None,
                            "balance": 2399.91,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "18 Dec 2024",
                            "particulars": "E.ON NEXT LTD Utilities > Energy > E.ON",
                            "debit": 2365.07,
                            "credit": None,
                            "balance": 34.84,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 673.94,
                            "credit": None,
                            "balance": -639.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Dec 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 915.97,
                            "credit": None,
                            "balance": -1555.07,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "19 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2145.79,
                            "balance": 590.72,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Dec 2024",
                            "particulars": "GREGGS HEATHROW NOHAYES Food and Drink > Restaurants and Takeaway > Greggs",
                            "debit": 7.1,
                            "credit": None,
                            "balance": 583.62,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Dec 2024",
                            "particulars": "BT GROUP PLC Utilities > Internet, TV and Phone > BT",
                            "debit": 71.16,
                            "credit": None,
                            "balance": 512.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Dec 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 160.0,
                            "credit": None,
                            "balance": 352.46,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Dec 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 229.15,
                            "credit": None,
                            "balance": 123.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Dec 2024",
                            "particulars": "BOOKER LTD - 38590WELLINGBOROUG Supplies > Food, Drink and Catering > Booker",
                            "debit": 434.27,
                            "credit": None,
                            "balance": -310.96,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Dec 2024",
                            "particulars": "Vikenias Cl10602060 Transfers / Other",
                            "debit": 446.98,
                            "credit": None,
                            "balance": -757.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Dec 2024",
                            "particulars": "Ankitpal singh Help Transfers / Other",
                            "debit": 500.0,
                            "credit": None,
                            "balance": -1257.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 664.25,
                            "credit": None,
                            "balance": -1922.19,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "20 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2179.54,
                            "balance": 257.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Dec 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 34.0,
                            "credit": None,
                            "balance": 223.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Dec 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 34.0,
                            "credit": None,
                            "balance": 189.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Dec 2024",
                            "particulars": "K.P.S.G LTD Transfers / Other",
                            "debit": 34.0,
                            "credit": None,
                            "balance": 155.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Dec 2024",
                            "particulars": "CENTRAL BILLING Transfers / Other",
                            "debit": 239.14,
                            "credit": None,
                            "balance": -83.79,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Dec 2024",
                            "particulars": "BIFFA WASTE SERVIC Business Services > Cleaning, Maintenance and Exterminating",
                            "debit": 300.3,
                            "credit": None,
                            "balance": -384.09,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 614.97,
                            "credit": None,
                            "balance": -999.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1800.49,
                            "balance": 801.43,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1939.33,
                            "balance": 2740.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "23 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2309.65,
                            "balance": 5050.41,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 577.31,
                            "credit": None,
                            "balance": 4473.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2006.22,
                            "balance": 6479.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Dec 2024",
                            "particulars": "CASH IN P.O. DEC2453 GABALFA A@11:04465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 5860.0,
                            "balance": 12339.32,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "24 Dec 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 8992.69,
                            "credit": None,
                            "balance": 3346.63,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Dec 2024",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 290.65,
                            "credit": None,
                            "balance": 3055.98,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Dec 2024",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 829.25,
                            "credit": None,
                            "balance": 2226.73,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1818.9,
                            "balance": 4045.63,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2201.18,
                            "credit": None,
                            "balance": 1844.45,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "27 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 3010.91,
                            "balance": 4855.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Dec 2024",
                            "particulars": "BCARD COMMERCIAL Financial Services > Credit Cards > Barclaycard",
                            "debit": 31.12,
                            "credit": None,
                            "balance": 4824.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Dec 2024",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 203.85,
                            "credit": None,
                            "balance": 4620.39,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1075.63,
                            "credit": None,
                            "balance": 3544.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1170.24,
                            "balance": 4715.0,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1609.83,
                            "balance": 6324.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "30 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1640.93,
                            "balance": 7965.76,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Dec 2024",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1498.14,
                            "balance": 9463.9,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Dec 2024",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1551.96,
                            "credit": None,
                            "balance": 7911.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Dec 2024",
                            "particulars": "CASH IN P.O. DEC3153 GABALFA A@10:18465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 6000.0,
                            "balance": 13911.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "31 Dec 2024",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 12421.44,
                            "credit": None,
                            "balance": 1490.5,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Jan 2025",
                            "particulars": "SHIRE LEASING PLC Financial Services > Equipment Finance > Shire Leasing",
                            "debit": 231.98,
                            "credit": None,
                            "balance": 1258.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Jan 2025",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 667.17,
                            "credit": None,
                            "balance": 591.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Jan 2025",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1433.54,
                            "balance": 2024.89,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Jan 2025",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 1678.97,
                            "credit": None,
                            "balance": 345.92,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Jan 2025",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1835.57,
                            "balance": 2181.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "02 Jan 2025",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2087.65,
                            "credit": None,
                            "balance": 93.84,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jan 2025",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 145.65,
                            "credit": None,
                            "balance": -51.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jan 2025",
                            "particulars": "CARDIFF COUNCIL CCCPO2322 Tax > Council Payments",
                            "debit": 180.0,
                            "credit": None,
                            "balance": -231.81,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jan 2025",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 521.73,
                            "credit": None,
                            "balance": -753.54,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jan 2025",
                            "particulars": "TOTAL CHARGES TO 12DEC2024 Transfers / Other",
                            "debit": 588.39,
                            "credit": None,
                            "balance": -1341.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jan 2025",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1286.96,
                            "balance": -54.97,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "03 Jan 2025",
                            "particulars": "CASH IN P.O. JAN0328 THE MALL @09:05465941XXXXXX9156 Cash Deposit",
                            "debit": None,
                            "credit": 1778.0,
                            "balance": 1723.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "05 Jan 2025",
                            "particulars": "Jk convenience stoRe Transfers / Other",
                            "debit": 450.0,
                            "credit": None,
                            "balance": 1273.03,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "E.ON NEXT LTD Utilities > Energy > E.ON",
                            "debit": 229.87,
                            "credit": None,
                            "balance": 1043.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "Miss Z Loderick Wages Wages and Salaries > Wages",
                            "debit": 278.0,
                            "credit": None,
                            "balance": 765.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "Miss Libbie GunsteMiss Libbie Gunste Transfers / Other",
                            "debit": 493.0,
                            "credit": None,
                            "balance": 272.16,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 660.4,
                            "credit": None,
                            "balance": -388.24,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "Mr Timothy D DeansWages Transfers / Other",
                            "debit": 712.69,
                            "credit": None,
                            "balance": -1100.93,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "Miss E l pursey wages Wages and Salaries > Wages",
                            "debit": 727.47,
                            "credit": None,
                            "balance": -1828.4,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "LD Mapstone wages Wages and Salaries > Wages",
                            "debit": 734.65,
                            "credit": None,
                            "balance": -2563.05,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "Janene Williams wages Wages and Salaries > Wages",
                            "debit": 767.6,
                            "credit": None,
                            "balance": -3330.65,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "Bernadette driscolwages Transfers / Other",
                            "debit": 877.42,
                            "credit": None,
                            "balance": -4208.07,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "Aimee Edwards Wages Wages and Salaries > Wages",
                            "debit": 888.4,
                            "credit": None,
                            "balance": -5096.47,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "S creedy wages Wages and Salaries > Wages",
                            "debit": 932.33,
                            "credit": None,
                            "balance": -6028.8,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1574.17,
                            "balance": -4454.63,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1778.41,
                            "balance": -2676.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "Elisha Danielle Dewages Transfers / Other",
                            "debit": 1799.08,
                            "credit": None,
                            "balance": -4475.3,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2409.18,
                            "balance": -2066.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "06 Jan 2025",
                            "particulars": "CASH IN P.O. JAN0653 GABALFA A@11:42465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 4612.0,
                            "balance": 2545.88,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jan 2025",
                            "particulars": "CHARGE RECALL S/0-D/D Misc Regular Payments",
                            "debit": 2.5,
                            "credit": None,
                            "balance": 2543.38,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jan 2025",
                            "particulars": "NEST Pension > Employee Pensions > NEST",
                            "debit": 281.02,
                            "credit": None,
                            "balance": 2262.36,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jan 2025",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 978.17,
                            "credit": None,
                            "balance": 1284.19,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jan 2025",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1957.03,
                            "balance": 3241.22,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jan 2025",
                            "particulars": "WWW.IWOCA.CO.UK LONDON Financial Services > Loans > Iwoca Ltd",
                            "debit": 2048.16,
                            "credit": None,
                            "balance": 1193.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jan 2025",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 11392.63,
                            "credit": None,
                            "balance": -10199.57,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "07 Jan 2025",
                            "particulars": "REVERSAL OF 07-01 AF BLAKEMORE CRED Returned Payments",
                            "debit": None,
                            "credit": 11392.63,
                            "balance": 1193.06,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Jan 2025",
                            "particulars": "SMITHS NEWS TRADIN Supplies > Newspapers, Magazines and Books > Smiths News",
                            "debit": 388.58,
                            "credit": None,
                            "balance": 804.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Jan 2025",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2160.78,
                            "balance": 2965.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Jan 2025",
                            "particulars": "CASH IN P.O. JAN0853 GABALFA A@12:08465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 2380.0,
                            "balance": 5345.26,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Jan 2025",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 2851.26,
                            "credit": None,
                            "balance": 2494.0,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Jan 2025",
                            "particulars": "DAGENHAM ENTERPRISHELP Transfers / Other",
                            "debit": None,
                            "credit": 9000.0,
                            "balance": 11494.0,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "08 Jan 2025",
                            "particulars": "AF Blakemore son l28709 Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 11392.63,
                            "credit": None,
                            "balance": 101.37,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Jan 2025",
                            "particulars": "RENTOKIL INITIAL Pension > Employee Pensions > Rentokil Initial",
                            "debit": 226.2,
                            "credit": None,
                            "balance": -124.83,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Jan 2025",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1507.32,
                            "credit": None,
                            "balance": -1632.15,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "09 Jan 2025",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1733.27,
                            "balance": 101.12,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Jan 2025",
                            "particulars": "BRACES BAKERY LIMI Transfers / Other",
                            "debit": 174.2,
                            "credit": None,
                            "balance": -73.08,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Jan 2025",
                            "particulars": "BARCLAYCARD Financial Services > Credit Cards > Barclaycard",
                            "debit": 252.52,
                            "credit": None,
                            "balance": -325.6,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Jan 2025",
                            "particulars": "Rajender singh lotto Transfers / Other",
                            "debit": 489.5,
                            "credit": None,
                            "balance": -815.1,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Jan 2025",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 741.25,
                            "credit": None,
                            "balance": -1556.35,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "10 Jan 2025",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2024.66,
                            "balance": 468.31,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Jan 2025",
                            "particulars": "CENTRAL BILLING Transfers / Other",
                            "debit": 235.79,
                            "credit": None,
                            "balance": 232.52,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Jan 2025",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 1201.73,
                            "credit": None,
                            "balance": -969.21,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Jan 2025",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1460.25,
                            "balance": 491.04,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Jan 2025",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 1842.9,
                            "balance": 2333.94,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Jan 2025",
                            "particulars": "CASH IN P.O. JAN1353 GABALFA A@10:49465941XXXXXX4043 Cash Deposit",
                            "debit": None,
                            "credit": 2683.5,
                            "balance": 5017.44,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Jan 2025",
                            "particulars": "GOBALFA FOOD & WIN Transfers / Other",
                            "debit": None,
                            "credit": 2687.04,
                            "balance": 7704.48,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "13 Jan 2025",
                            "particulars": "LENDINGCROWD Transfers / Other",
                            "debit": 2691.37,
                            "credit": None,
                            "balance": 5013.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Jan 2025",
                            "particulars": "DWR CYMRU WELSH WA Transfers / Other",
                            "debit": 84.0,
                            "credit": None,
                            "balance": 4929.11,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Jan 2025",
                            "particulars": "SIEMENS FINANCIAL Financial Services > General Financial Services > Siemens Financial Services",
                            "debit": 88.25,
                            "credit": None,
                            "balance": 4840.86,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Jan 2025",
                            "particulars": "PAYPOINT COLLECTIO Payment Services > PayPoint",
                            "debit": 781.37,
                            "credit": None,
                            "balance": 4059.49,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        },
                        {
                            "date": "14 Jan 2025",
                            "particulars": "AF BLAKEMORE CRED Supplies > Food, Drink and Catering > A.F. Blakemore & Son Ltd",
                            "debit": 11097.15,
                            "credit": None,
                            "balance": -7037.66,
                            "matched_company": None,
                            "similarity_score": None,
                            "is_matched": False
                        }
]

    send_request(opening_bal, transactions)
