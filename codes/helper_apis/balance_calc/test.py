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
        "transactions": transactions
    }

    print("\nSending request with opening balance and transactions...")
    try:
        response = requests.post(url, json=req_body)
        response.raise_for_status()
        res_json = response.json()
        pprint(res_json)
    except requests.RequestException as e:
        print(f"Request failed: {e}")
        print("Raw response:", response.text if response else "No response")


if __name__ == "__main__":
    # Example input
    opening_bal = 12345.67

    transactions = []

    send_request(opening_bal, transactions)
