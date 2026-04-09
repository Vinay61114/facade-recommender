# Window Covering Advisor — Streamlit App

AI-powered window treatment recommendations based on building facade analysis.

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set your Anthropic API key
```bash
# Option A: environment variable (recommended)
export ANTHROPIC_API_KEY=your_key_here

# Option B: create a .streamlit/secrets.toml file
# [anthropic]
# api_key = "your_key_here"
```

### 3. Run the app
```bash
streamlit run app.py
```

The app will open at http://localhost:8501

## Features
- Upload any building exterior photo (JPG, PNG, WEBP)
- Select your primary concern, building setting, and light preference
- Get AI-powered recommendations tailored to your detected facade type
- Ratings across glare control, privacy, light diffusion, and insulation
- Product brand suggestions and pro installation tips

## Deploying to Streamlit Cloud
1. Push to a GitHub repo
2. Go to share.streamlit.io
3. Connect your repo and set ANTHROPIC_API_KEY in Secrets
