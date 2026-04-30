import os
from dotenv import load_dotenv
from ibmcloudant.cloudant_v1 import CloudantV1
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))

def get_db_client():
    url = os.getenv('CLOUDANT_URL')
    apikey = os.getenv('CLOUDANT_APIKEY')

    if not url or not apikey:
        print("Warning: Missing Cloudant credentials. Database features will be disabled.")
        return None

    try:
        authenticator = IAMAuthenticator(apikey)
        client = CloudantV1(authenticator=authenticator)
        client.set_service_url(url)
        return client
    except Exception as e:
        print(f"Failed to connect to Cloudant: {e}")
        return None

client = get_db_client()

def init_db():
    if not client:
        return
    
    databases = ["financial_summaries", "financial_goals"]
    try:
        existing_dbs = client.get_all_dbs().get_result()
        for db in databases:
            if db not in existing_dbs:
                client.put_database(db=db)
                print(f"Created database: {db}")
    except Exception as e:
        print(f"Error initializing databases: {e}")

def save_document(db_name, document, user_id=None):
    if not client:
        return None
    if user_id:
        document['user_id'] = user_id
    try:
        response = client.post_document(db=db_name, document=document).get_result()
        return response
    except Exception as e:
        print(f"Error saving document to {db_name}: {e}")
        return None

def get_all_documents(db_name, user_id=None):
    if not client:
        return []
    try:
        response = client.post_all_docs(db=db_name, include_docs=True).get_result()
        docs = [row['doc'] for row in response.get('rows', []) if not row['id'].startswith('_design')]
        if user_id:
            docs = [doc for doc in docs if doc.get('user_id') == user_id]
        return docs
    except Exception as e:
        print(f"Error fetching documents from {db_name}: {e}")
        return []
