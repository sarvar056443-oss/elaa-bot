import google.generativeai as genai
import os

API_KEY = "AIzaSyBkliAIuk3dZLCwtx6xju1d8mIbsIy713g"
genai.configure(api_key=API_KEY)

print("Listing ALL models:")
try:
    models = list(genai.list_models())
    print(f"Total models found: {len(models)}")
    for m in models:
        print(f"Name: {m.name}")
        print(f"Supported: {m.supported_generation_methods}")
except Exception as e:
    print(f"Error: {e}")
