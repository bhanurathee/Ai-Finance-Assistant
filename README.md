# AI Finance Assistant

AI Finance Assistant is a full-stack, AI-powered web application designed to help users manage their finances, track expenses, analyze spending behaviors, and receive intelligent financial advice. 

The application provides a comprehensive suite of tools, from basic transaction categorization to advanced features like natural language receipt scanning and predictive modeling.

## Features

- **Secure Authentication**: Multi-user support secured via IBM App ID OAuth 2.0 with secure session management.
- **Data Import**: Upload bank statements via CSV for automated processing and analysis.
- **Smart Categorization**: Automatically categorizes transactions using advanced NLP via IBM Watson NLU.
- **Financial Health Scoring**: Calculates an overall financial health score based on income, expenses, and savings.
- **Behavior Analysis**: Analyzes spending habits and identifies trends to help users make better financial decisions.
- **Predictive Modeling**: Forecasts future expenses using historical data trends.
- **Financial Advisor Chat**: An integrated AI advisor that provides tailored financial advice based on user data.
- **Goals Management**: Set, track, and manage custom financial goals.
- **Receipt & Invoice Scanning (OCR)**: Automatically extract text and data from images of receipts and invoices using Tesseract OCR.
- **Cloud Database Integration**: All user data is securely stored and managed using IBM Cloudant.

## Tech Stack

### Frontend
- **HTML/CSS/Vanilla JavaScript**: A modern, responsive, and dynamic user interface with glassmorphism and engaging micro-animations.

### Backend
- **Python & Flask**: A robust and scalable REST API backend.
- **Pandas**: For efficient data processing and CSV manipulation.
- **Tesseract OCR & Pillow**: For image processing and text extraction.

### Cloud & AI Services
- **IBM Cloudant**: NoSQL database for persistent, document-based data storage.
- **IBM App ID**: Secure identity and access management.
- **IBM Watson NLU**: Natural Language Understanding for intelligent text analysis and categorization.
- **Docker**: Containerized deployment for consistent and reliable environments.

## Project Structure

```
ai-finance-assistant/
├── backend/
│   ├── app.py                  # Main Flask application entry point
│   ├── requirements.txt        # Python dependencies
│   ├── uploads/                # Temporary storage for uploaded CSVs and images
│   └── core/                   # Core business logic modules
│       ├── advisor.py          # AI financial advisor logic
│       ├── auth.py             # IBM App ID authentication
│       ├── behavior_analyzer.py# Spending behavior analysis
│       ├── categorizer.py      # Transaction categorization
│       ├── data_processor.py   # CSV data processing
│       ├── db.py               # IBM Cloudant database integration
│       ├── financial_health.py # Health score calculations
│       ├── goals.py            # Financial goals management
│       ├── nlu_service.py      # IBM Watson NLU integration
│       ├── ocr_service.py      # Tesseract OCR receipt scanning
│       └── predictor.py        # Expense prediction models
├── frontend/
│   ├── index.html              # Main application view
│   ├── style.css               # Styling and theme
│   └── app.js                  # Frontend logic and API integration
├── Dockerfile                  # Docker configuration for deployment
└── .env                        # Environment variables (not tracked in git)
```

## Setup & Installation

### Prerequisites
- Python 3.9+
- Node.js & npm (optional, if using frontend build tools)
- Tesseract OCR installed on your system (`brew install tesseract` for macOS, `apt-get install tesseract-ocr` for Linux)
- IBM Cloud account (for Cloudant, App ID, and Watson NLU)

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd ai-finance-assistant
```

### 2. Configure Environment Variables
Create a `.env` file in the `backend/` directory with the required credentials:
```env
# Flask Settings
SECRET_KEY=your_secret_key
PORT=5000

# IBM Cloudant
CLOUDANT_URL=your_cloudant_url
CLOUDANT_APIKEY=your_cloudant_apikey

# IBM App ID
APPID_CLIENT_ID=your_appid_client_id
APPID_CLIENT_SECRET=your_appid_client_secret
APPID_TENANT_ID=your_appid_tenant_id
APPID_REGION=your_appid_region

# IBM Watson NLU
NLU_APIKEY=your_nlu_apikey
NLU_URL=your_nlu_url
```

### 3. Setup Python Backend
Navigate to the backend directory, create a virtual environment, and install dependencies:
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Run the Application locally
Start the Flask development server:
```bash
python app.py
```
The application will be accessible at `http://localhost:5000`. The Flask app serves both the API and the static frontend files.

## Deployment

This application is containerized and ready for deployment on platforms like Render or IBM Cloud.

1. Build the Docker image:
```bash
docker build -t ai-finance-assistant .
```

2. Run the Docker container locally:
```bash
docker run -p 5000:5000 --env-file backend/.env ai-finance-assistant
```

To deploy to production, ensure all environment variables from `.env` are configured in your hosting platform's dashboard and configure the callback URLs in IBM App ID appropriately.

## License
MIT License
