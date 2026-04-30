import os
from flask import Blueprint, redirect, url_for, session, jsonify, request
from authlib.integrations.flask_client import OAuth
from functools import wraps

auth_bp = Blueprint('auth', __name__)
oauth = OAuth()

def init_oauth(app):
    oauth.init_app(app)
    
    client_id = os.getenv('APPID_CLIENT_ID')
    client_secret = os.getenv('APPID_CLIENT_SECRET')
    server_url = os.getenv('APPID_OAUTH_SERVER_URL')
    
    if client_id and client_id != "your_client_id_here":
        oauth.register(
            name='appid',
            client_id=client_id,
            client_secret=client_secret,
            server_metadata_url=f"{server_url}/.well-known/openid-configuration",
            client_kwargs={'scope': 'openid profile email'}
        )
        print("IBM App ID OAuth registered.")
    else:
        print("Warning: Missing App ID credentials. Authentication features will be disabled.")

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # If auth isn't configured, create a mock user session for testing
        if 'appid' not in oauth._registry and 'user' not in session:
             session['user'] = {'sub': 'local_dev_user', 'name': 'Local User'}
             
        if 'user' not in session:
            return jsonify({"error": "Authentication required"}), 401
        return f(*args, **kwargs)
    return decorated_function

@auth_bp.route('/api/login')
def login():
    if 'appid' not in oauth._registry:
        # Mock login for local dev if credentials aren't set
        session['user'] = {'sub': 'local_dev_user', 'name': 'Local User'}
        return redirect('/')
        
    redirect_uri = url_for('auth.auth_callback', _external=True)
    return oauth.appid.authorize_redirect(redirect_uri)

@auth_bp.route('/api/callback')
def auth_callback():
    if 'appid' not in oauth._registry:
        return redirect('/')
        
    token = oauth.appid.authorize_access_token()
    userinfo = token.get('userinfo')
    
    if not userinfo:
        # Fallback to fetching it directly if not in token
        try:
            userinfo = oauth.appid.userinfo()
        except Exception as e:
            print("Error fetching userinfo:", e)
            
    if userinfo:
        # Only store essential fields to avoid exceeding the 4KB cookie limit
        session['user'] = {
            'sub': userinfo.get('sub', 'unknown'),
            'name': userinfo.get('name', 'User'),
            'email': userinfo.get('email', '')
        }
    else:
        print("Failed to get userinfo from App ID. Token keys:", token.keys())
        session['user'] = {'sub': 'fallback', 'name': 'Fallback User'}
        
    return redirect('/')

@auth_bp.route('/api/logout')
def logout():
    session.pop('user', None)
    return redirect('/')

@auth_bp.route('/api/user')
def get_user():
    user = session.get('user')
    if user:
        response = jsonify(user)
    else:
        response = jsonify({"error": "Not authenticated"})
        response.status_code = 401
        
    # Prevent browser caching
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response
