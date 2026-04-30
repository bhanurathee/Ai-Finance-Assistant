import os
import sys

# Ensure backend directory is in the path for relative imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from core.data_processor import process_csv
from core.advisor import advisor_bp
from core.goals import goals_bp
from core.auth import auth_bp, init_oauth, login_required
from core.db import init_db, save_document, get_all_documents
from core.ocr_service import scan_receipt
from werkzeug.utils import secure_filename
from flask import session
from werkzeug.middleware.proxy_fix import ProxyFix

# Initialize Flask and point it to the frontend directory for static files
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend')
app = Flask(__name__, static_folder=frontend_dir, static_url_path='')
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)
CORS(app)

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'super-secret-key-for-auth')
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

app.register_blueprint(advisor_bp)
app.register_blueprint(goals_bp)
app.register_blueprint(auth_bp)

init_oauth(app)

# Initialize database
init_db()

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 # 16 MB limit

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "ok"}), 200

# Serve the frontend
@app.route('/')
def serve_frontend():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/api/summary', methods=['GET', 'POST'])
@login_required
def summary():
    user_id = session.get('user', {}).get('sub')
    if request.method == 'GET':
        docs = get_all_documents("financial_summaries", user_id=user_id)
        if docs:
            return jsonify(docs[-1]['data']), 200
        return jsonify({"error": "No data found"}), 404
        
    elif request.method == 'POST':
        data = request.json
        save_document("financial_summaries", {"type": "summary", "data": data}, user_id=user_id)
        return jsonify({"success": True}), 200

@app.route('/api/upload', methods=['POST'])
@login_required
def upload_file():
    user_id = session.get('user', {}).get('sub')
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
        
    if file and file.filename.endswith('.csv'):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            results = process_csv(filepath)
            # Save the result to Cloudant
            save_document("financial_summaries", {"type": "summary", "data": results}, user_id=user_id)
            return jsonify(results), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    else:
        return jsonify({"error": "Only CSV files are allowed"}), 400

@app.route('/api/scan-receipt', methods=['POST'])
@login_required
def scan_receipt_api():
    if 'receipt' not in request.files:
        return jsonify({"error": "No image provided"}), 400
        
    file = request.files['receipt']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
        
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    try:
        result = scan_receipt(filepath)
        if "error" in result:
            return jsonify(result), 500
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)
