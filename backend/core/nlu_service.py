import os
from ibm_watson import NaturalLanguageUnderstandingV1
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
from ibm_watson.natural_language_understanding_v1 import Features, CategoriesOptions

nlu_client = None
is_initialized = False

def init_nlu():
    global nlu_client, is_initialized
    if is_initialized:
        return
        
    apikey = os.getenv('NLU_APIKEY')
    url = os.getenv('NLU_URL')
    
    if apikey and url:
        try:
            authenticator = IAMAuthenticator(apikey)
            nlu_client = NaturalLanguageUnderstandingV1(
                version='2022-04-07',
                authenticator=authenticator
            )
            nlu_client.set_service_url(url)
            print("IBM Watson NLU initialized.")
            is_initialized = True
        except Exception as e:
            print(f"Failed to initialize NLU: {e}")
    else:
        print("Warning: NLU credentials not found in .env.")

def analyze_description(text):
    if not nlu_client or not text or len(str(text).strip()) < 3:
        return None
        
    try:
        response = nlu_client.analyze(
            text=str(text),
            features=Features(categories=CategoriesOptions(limit=3))
        ).get_result()
        
        categories = response.get('categories', [])
        if categories:
            # We take the most confident category (the first one)
            best_cat = categories[0]['label']
            print(f"NLU Analysis: '{text}' -> {best_cat} (Score: {categories[0]['score']})")
            return best_cat
        return None
    except Exception as e:
        # NLU can fail if text is too short or lacks context (e.g. 422 Unprocessable Entity)
        return None
