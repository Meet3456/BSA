"""

This is the main AI Process which calls all the other dependent
functions and returns the AI result

"""
import base64
import glob
import imghdr
import os
import pikepdf
import sys
import traceback
from multiprocessing import Process, Manager, Queue
from pikepdf import PasswordError

from bsa_json import send_bsa_json
from analyzer_v7 import *
from report import *
from excel import excel_main_func, excel_parent_func
import warnings

warnings.filterwarnings("ignore")

class Analyzer:
    def __init__(self):
        pass

    def get_input_data_bytes(self,input_data):
        docImg_bytes = base64.b64decode(input_data)
        input_type = imghdr.what('',h=docImg_bytes)
        #print("TYPE1: ",input_type)

        if input_type == 'jpeg' or input_type == 'bmp':
            file_type = 'image/jpeg'

        elif input_type == 'png':
            file_type = 'image/png'

        elif input_type == 'tiff':
            file_type = 'image/tiff'

        elif input_type == None:
            if(docImg_bytes[:4] == b'%PDF'):
                file_type = 'application/pdf'
            else:
                file_type = None
        return docImg_bytes, file_type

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

    def decrypt_pdf(self, data_bytes, password):
    
        #Converting bytes to pdf
        with open('to_decrypt.pdf', 'wb') as f:
            f.write(data_bytes)
        
        #Decrypting pdf with password and saving it
        decrypted_pdf = pikepdf.open('to_decrypt.pdf', password=password)
        decrypted_pdf.save('decrypted.pdf')
        
        #Converting decrypted pdf into bytes
        with open('decrypted.pdf', 'rb') as f:
            decrypted_bytes = f.read()
        
        #Removing temporarily created PDFs
        # os.remove('to_decrypt.pdf')
        # os.remove('decrypted.pdf')

        # Returning decrypted pdf bytes
        return decrypted_bytes


    def process(self, request_data):

        try:
            result = {}
            result["data"] = ""
#                 result["doc_type"] = "NA"

            FLAG = True
            error_message = ''

            req_id = request_data.req_id
            return_type = request_data.report_type
            input_data = request_data.doc_base64
            start_date = request_data.start_date
            end_date = request_data.end_date
            pdf_password = request_data.password


            if input_data:
                #print(input_data)
                try:
                    doc_bytes, content_type = self.get_input_data_bytes(input_data)

                    if pdf_password != '':
                        doc_bytes = self.decrypt_pdf(doc_bytes, pdf_password)

                except Exception as e:
                    traceback.print_exc()
                    print(f"Exception occured while processing input data", e, flush=True)
                    FLAG = False
                    error_message = "Invalid Input data. The API currently only supports pdf, png, jpeg, jpg, and tiff inputs"

                try:
                    if FLAG:
                        if return_type == 'pdf':
                            result['data'] = create_pdf_report(doc_bytes,content_type,req_id,start_date, end_date)
                            print("Extraction Done ")
                        elif return_type == 'json':
                            result['data'] = send_bsa_json(doc_bytes,content_type,req_id,start_date, end_date)
                        elif return_type == 'excel':
                            result['data'] = excel_main_func(doc_bytes,content_type,req_id,start_date, end_date)
                        else:
                            FLAG = False
                            error_message = 'Invalid report type. Allowed values are pdf or json or excel'

                except PasswordError:
                    FLAG = False
                    error_message = 'No password or wrong password entered.'

                except Exception as e:
                    print(f"Exception occured while processing Bank Statement", e)
                    traceback.print_exc()
                    FLAG = False
                    error_message = "Error in processing the bank statement format"

            else:
                print(f"Input data cannot be empty")
                FLAG = False
                error_message = "Input data not provided"

            result["req_id"] = req_id
            result["success"] = FLAG
            result["error_message"] = error_message
#                 result["doc_type"] = content_type
            return result

        except Exception as e:
            print("DATA ERROR OCCURED: ", str(e), file = sys.stderr)
            traceback.print_exc()

        print("AI_Process Done!!!!!!")
