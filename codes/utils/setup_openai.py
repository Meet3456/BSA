import openai
import utils.config as config

openai.api_key = config.openapi_key
openai.api_base = "https://arya-openai.openai.azure.com/"
openai.api_type = "azure"
openai.api_version = "2024-02-01"