import re
import datetime
import numpy as np
import pandas as pd
from dateparser import parse
from dateutil import parser
from dateutil.parser import ParserError
from dateutil.relativedelta import relativedelta

import metrics.bse_openai as bse_openai

def has_year(date_str:str) -> bool:
    # Checks if a date string contains a year (4-digit or 2-digit)
    if re.search(r'\b\d{4}\b', date_str) or re.search(r'\b\d{2}\b', date_str) and len(date_str.strip().split()) >= 3:
        return True
    return False

def check_if_year_in_date(date_series):
    #Uses first 5 valid dates to check if they consist of year. And makes the assumption that all other dates in df
    #will follow suit
    
    first_non_nan_idx = date_series.first_valid_index()
    first_five_dates = []
    
    #Gets first 5 valid dates in a list
    for x in date_series[first_non_nan_idx:]:
        if len(first_five_dates) == 5:
            break
        try:
            parser.parse(x).date()
        except:
            pass
        else:
            first_five_dates.append(x)
  
    year_in_date_flag = True
    
    for x in first_five_dates:
        if (((parse(x, settings={'REQUIRE_PARTS': ['year', 'month'], 'DATE_ORDER': 'DMY'}) == None) #passes if no year in date DMY
        and (parse(x, settings={'REQUIRE_PARTS': ['day', 'month'], 'DATE_ORDER': 'YMD'}) == None)) #passes if no day in date YMD
        and (not x.isdigit())): #added condition because dates without spaces eg-'20231124' return False even when they have year present
            year_in_date_flag = False
        else:
            pass #flag stays True

    #Double checks using has_year function
    if year_in_date_flag:
        for x in first_five_dates:
            if not has_year(x):
                year_in_date_flag = False
                break
            
    return year_in_date_flag



# def check_date_format(date_series):
#     #Creates masks to find out which dates in the date column can be converted into an int. Makes them NaN
     
#     is_numeric = date_series.str.isnumeric()
#     too_short = date_series.str.len() < 6
#     return np.where(is_numeric & too_short, np.nan, date_series)


def check_date_format(x):
    #If entry in date column is a number (i.e. convertable to int), returns NaN
    try:
        int(x)
        if len(x) < 6:
            return np.nan
        else:
            return x
    except:
        return x


    
def parse_dates_without_year(x, start_date):
    
    try:
        x = x.replace('.', '/')        
        start_date = datetime.datetime.combine(start_date, datetime.time())
        return parse(x, settings={'RELATIVE_BASE': start_date, 'PREFER_DATES_FROM': 'future', 'DATE_ORDER': 'DMY'})
    except: #for when there are NaN float values in the date column
        pass


def parse_dates(x, start_date=None, year_in_date_flag=True):
    #Parses dates of all formats of order D-M-Y into datetime format (YYYY-MM-DD) and returns it.
    #Returns string 'Could not parse' when date is not parsable
    
    #tries to check if date is without year
    if year_in_date_flag == False:
        return parse_dates_without_year(x, start_date)
    
    try:
        if '-' in x and not any(c.isalpha() for c in x):
            return parser.parse(x, dayfirst=False).date()
        else:
            return parser.parse(x, dayfirst=True).date() #change for other regions
    except ParserError: #for when there are non-parsable strings in the date column
        try:
            if '-' in x and not any(c.isalpha() for c in x):
                return parser.parse(x, dayfirst=False, fuzzy=True).date()
            else:
                return parser.parse(x, dayfirst=True, fuzzy=True).date()
        except:
            return 'Could not parse' #create log
    except TypeError: #for when there are NaN float values in the date column
        pass


def parse_day(x, start_date=None, year_in_date_flag=True):
    try:
        day_ = parse_dates(x, start_date=None, year_in_date_flag=True)
        day_ = day_.day
        return day_
    except:
        return 'Could not parse'


def parse_month(x, start_date=None, year_in_date_flag=True):
    try:
        month_ = parse_dates(x, start_date=None, year_in_date_flag=True)
        month_ = month_.month
        return month_
    except:
        return 'Could not parse'


def find_is_day_first(x, a, b):
    try:
        return x.find(a) < x.find(b)
    except:
        return False
    

def find_date_format(df, start_date, year_in_date_flag):
    try:
        df_day_sample = df.copy()
        df_day_sample['day'] = df_day_sample.date.apply(lambda x: parse_day(x, start_date, year_in_date_flag))
        df_day_sample['month'] = df_day_sample.date.apply(lambda x: parse_month(x, start_date, year_in_date_flag))

        df_day_sample['day'] = pd.to_numeric(df_day_sample['day'], errors='coerce')
        df_day_sample['month'] = pd.to_numeric(df_day_sample['month'], errors='coerce')
        df_day_sample = df_day_sample.dropna(subset=['day', 'month'])

        df_day_sample['day'] = df_day_sample['day'].astype(int)
        df_day_sample['month'] = df_day_sample['month'].astype(int)

        df_day_sample = df_day_sample[df_day_sample['day']>=12]

        df_day_sample['day'] = df_day_sample['day'].astype(str)
        df_day_sample['month'] = df_day_sample['month'].astype(str)
        df_day_sample['is_day_first'] = df_day_sample.apply(lambda p: find_is_day_first(p['date'], p['day'], p['month']), axis=1)
        is_day_first = df_day_sample['is_day_first'].mode()[0]
        return is_day_first
    except:
        return True
    
def fix_date(x):
    #Fixes dates with spaces in between years, e.g., '12 03 202 5' -> '12 03 2025'
    try:
        x = x.strip()
        x = re.sub(r'(\d{3})\s+(\d{1})', r'\1\2', x)
        return x
    except:
        return x

def parse_dates_with_format(x, is_day_first=True, start_date=None, year_in_date_flag=True):
    #Parses dates of all formats of order D-M-Y into datetime format (YYYY-MM-DD) and returns it.
    #Returns string 'Could not parse' when date is not parsable
    
    #tries to check if date is without year
    if year_in_date_flag == False:
        return parse_dates_without_year(x, start_date)
    
    # normalize spaces inside years (e.g., '202 5' -> '2025')
    x = fix_date(x)
    
    try:
        if '-' in x and not any(c.isalpha() for c in x):
            return parser.parse(x, dayfirst=is_day_first).date()
        else:
            return parser.parse(x, dayfirst=is_day_first).date() #change for other regions
    except ParserError: #for when there are non-parsable strings in the date column
        try:
            if '-' in x and not any(c.isalpha() for c in x):
                return parser.parse(x, dayfirst=is_day_first, fuzzy=True).date()
            else:
                return parser.parse(x, dayfirst=is_day_first, fuzzy=True).date()
        except:
            return 'Could not parse' #create log
    except TypeError: #for when there are NaN float values in the date column
        pass

def extract_text_from_first_page(result):
    try:
        first_page = result["analyzeResult"]["pages"][0]
        text = ""
        lines = first_page["lines"]
        for line in lines:
            text += line["content"] + " "
        return text
    except Exception as e:
        print(f"[ERROR] extract_text_from_first_page(): {str(e)}")
        return ""
    
def extract_text_from_second_page(result):
    try:
        first_page = result["analyzeResult"]["pages"][2]
        text = ""
        lines = first_page["lines"]
        for line in lines:
            text += line["content"] + " "
        return text
    except Exception as e:
        print(f"[ERROR] extract_text_from_first_page(): {str(e)}")
        return ""

def date_handler_main(df, result, bank_name):

    #Converting wrong date to NaNs
    df.date = df.date.apply(lambda x: check_date_format(x))
    
    #Calling parse_dates() to convert dates to standard format (YYYY-MM-DD) and then converting them to type datetime in pandas
    try:
        text = extract_text_from_first_page(result)
        if "Santander".lower() in bank_name.strip().lower():
            start_date = bse_openai.extract_statement_period_from_first_page(text)[0] - relativedelta(days=2) #necessary for statements without year in date
        else:
            start_date = bse_openai.extract_statement_period_from_first_page(text)[0] - relativedelta(days=1)
            
        print("Start date extracted from first page", start_date)
    except:
        print("Could not extract start date from first page")
        start_date = None

    if start_date is None and "BARCLAYS".lower() in bank_name.strip().lower():
        try:
            text = extract_text_from_second_page(result)
            start_date = bse_openai.extract_statement_period_from_second_page(text)[0] - relativedelta(days=1) #necessary for statements without year in date
        except:
            start_date = None

    if start_date is None and "BARCLAYS".lower() in bank_name.strip().lower():
        try:
            text = extract_text_from_first_page(result)
            start_date = bse_openai.extract_statement_period_from_second_page(text)[0] - relativedelta(days=1) #necessary for statements without year in date
            print("Start date extracted from first page using second page function", start_date)
        except:
            start_date = None

    if start_date is None:
        start_date = bse_openai.find_start_date_manually(df.date)
    # print("Start date identified as:", start_date)

    year_in_date_flag = check_if_year_in_date(df.date)
    # print("Year in date flag identified as:", year_in_date_flag)

    is_day_first = find_date_format(df, start_date, year_in_date_flag)
    # print("Date format identified as (is_day_first):", is_day_first)

    df.date = df.date.apply(lambda x: parse_dates_with_format(x, is_day_first, start_date, year_in_date_flag))

    df.date = pd.to_datetime(df.date, format='%Y-%m-%d', errors='coerce')

    return df