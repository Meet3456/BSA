"""

This is the main AI Process which calls all the other dependent
functions and returns the AI result

"""
import base64
import glob
import imghdr
import os
import sys
import traceback
from azure.core.exceptions import HttpResponseError
from pikepdf import PasswordError

from data_standardization.analyzer_v7 import *
from output_generators.report import *
from output_generators.excel import excel_main_func
from output_generators.bsa_json_combined import send_bsa_json_combined
from output_generators.bsa_json_app import send_bsa_json_app
import utils.config_logger as config_logger
from loguru import logger

class Analyzer:
    def __init__(self):
        pass

    def get_input_data_bytes(self, input_data):
        if isinstance(input_data, dict):
            file_type = 'json'
            return input_data, file_type

        try:
            docImg_bytes = base64.b64decode(input_data)
        except Exception as e:
            raise ValueError("Input is not valid base64.") from e

        # Check if it is a PDF
        if b"PDF" in docImg_bytes:
            file_type = 'application/pdf'
            return docImg_bytes, file_type
        else:
            raise ValueError("Only PDF format is supported. Received a non-PDF file.")

    def convert_to_img_bytes(self, tnc_bytes, file_type, _id, name='tnc'):
        filename = 'tnc_temp'+str(_id)+'.png'
        if(file_type=='image/tiff'):
            pth = str(_id)+'_'+name+'_temp_custom_img.tif'
            with open(pth, 'wb') as f:
                f.write(tnc_bytes)
            #os.system("convert %s %s %s"%('-compress lzw',pth,pth+'.png'))
            os.system("convert %s %s"% (pth,pth+'.png'))
            try:
                os.remove(pth)
            except: pass

            png_file = glob.glob(pth+'*png')[0]
            png_bytes = open(png_file, 'rb').read()

            try:
                os.system('rm %s*png'%(_id))
            except: pass
            # print("*****", png_file, flush=True)
            return png_bytes

    def process(self, request_data):
        log = logger.bind(req_id=request_data.req_id)
        log.info('Inside AI Process')
        try:
            result = {}
            result["data"] = {}
#                 result["doc_type"] = "NA"

            FLAG = True
            error_message = ''

            req_id = request_data.req_id
            return_type = request_data.report_type
            non_true_txn_keywords = request_data.non_true_txn_keywords
            input_data = request_data.doc_base64
            start_page = request_data.start_page
            end_page = request_data.end_page
            start_date = request_data.start_date
            end_date = request_data.end_date
            start_time = request_data.start_time
            app_id = request_data.app_id
            ref_id = request_data.ref_id
            customer_name = request_data.customer_name
            doc_type = request_data.doc_type

            if input_data:
                #print(input_data)
                try:
                    doc_bytes, content_type = self.get_input_data_bytes(input_data)
                    #if(content_type=='image/tiff'):
                        #print("********************INSIDE",flush=True)
                    #    doc_bytes = self.convert_to_img_bytes(doc_bytes, content_type, req_id, name='tnc')
                    #print(doc_bytes)
                    #print('TYPE2: ',content_type)
                except Exception as e:
                    traceback.print_exc()
                    print(f"Exception occured while processing input data", e, flush=True)
                    FLAG = False
                    error_message = "Invalid Input data. The API currently only supports pdf and json inputs"

                try:
                    if FLAG:
                        # non_true_txn_keywords.extend([
                        #     "365 Business Finance", "Access Commercial Finance", "Amazon Lending", "Amigo",
                        #     "Amplifi Capital", "Asto", "Bizcap UK", "Bizlend", "Boost Capital", "Capify",
                        #     "Capital on Tap", "Catalyst", "Clear Funder", "Credit 4", "Credit 4 Business",
                        #     "Crowd2Fund", "Cube Funder", "DSL Business Finance", "Excel a Rate",
                        #     "Fair Business Loans/Fair Finance", "Federal Capital", "Ferratum", "Fibr",
                        #     "Fleximize", "Funding 2 Day", "Funding Circle", "Funding Knight",
                        #     "Go Business Loans", "Got Capital", "Grofast", "In Fund", "Iwoca", "JPM Capital",
                        #     "Just Cash Flow", "Kriya", "Lending Crowd", "LDF", "Liberis", "Lightspeed",
                        #     "Liquid Finance", "Little Business Loans", "Love Finance", "MCL Finance",
                        #     "Merchant Money", "Mycashline.co.uk", "Nationwide Finance", "New Wave Capital",
                        #     "Newable", "Nucleus Cash Flow", "Out Fund", "Paypal Funding", "Performance Finance",
                        #     "Portman Commercial Finance", "Quick Capital", "Santander Working Capital",
                        #     "SAPI Group", "Sellers Funding", "Shopify Capital", "Sigma Lending",
                        #     "Simply Business Loans", "Simply Funded", "Skyecap", "Square Capital",
                        #     "Stripe Capital", "Swiftfund", "Swig Capital", "Swish Fund", "Tenley Capital",
                        #     "Tide Capital", "Time Finance", "Ultimate Finance", "Uncapped", "Wayflyer",
                        #     "Wesleyan Bank", "White Oak", "Yes Growth"
                        # ])
                        # # non_true_txn_keywords.extend(['REFUND'])
                        if return_type == 'pdf':
                            log.info("'pdf' return type detected. Entering create_pdf_report( )")
                            result['data'] = create_pdf_report(doc_bytes,content_type,req_id,start_date, end_date)
                        elif return_type == 'json':
                            log.info("'json' return type detected. Entering send_bsa_json_combined( )")
                            result['data'] = send_bsa_json_combined(doc_bytes, non_true_txn_keywords, content_type,req_id,start_date, end_date)
                        elif return_type == 'excel':
                            log.info("'excel' return type detected. Entering excel_main_func( )")
                            result['data'] = excel_main_func(doc_bytes, non_true_txn_keywords, content_type,req_id,start_date, end_date)
                        elif return_type == 'json_app':
                            # Adding dataframe, pdf bytes, ocr response to the result for generating cumulative report
                            log.info("'json_app' return type detected. Entering send_bsa_json_app( )")
                            result_app = send_bsa_json_app(doc_bytes, start_time, non_true_txn_keywords, start_page, end_page, req_id, start_date, end_date, app_id,ref_id,customer_name,doc_type)
                            result['data'] = result_app['sanitized_bsa_json']
                            # result['df'] = result_app['df']
                            # result['result_ocr'] = result_app['result_ocr']
                        else:
                            FLAG = False
                            error_message = 'Invalid report type. Allowed values are pdf or json or excel'

                except PasswordError:
                    FLAG = False
                    error_message = 'The PDF is password protected. Please upload a non-password protected PDF.'

                except ValueError as e:
                    FLAG = False
                    error_message = str(e)

                except HttpResponseError: #imported from azure
                    FLAG = False
                    error_message = 'The file is corrupted or format is unsupported.'

                except Exception as e:
                    print(f"Exception occured while processing Bank Statement", e)
                    traceback.print_exc()
                    FLAG = False
                    error_message = "Non-bank statement detected. Please upload a valid bank statement."

            else:
                print(f"Input data cannot be empty")
                FLAG = False
                error_message = "Input data not provided"

            result["req_id"] = req_id
            result["success"] = FLAG
            result["error_message"] = error_message
#                 result["doc_type"] = content_type
            log.success('AI Process Completed')
            return result

        except Exception as e:
            print("DATA ERROR OCCURED: ", str(e), file = sys.stderr)
            traceback.print_exc()

        print("AI_Process Done!!!!!!")