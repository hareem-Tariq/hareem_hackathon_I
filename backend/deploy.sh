#!/bin/bash
# Heroku Deployment Script for RAG Chatbot Backend

echo "🚀 Deploying RAG Chatbot to Heroku..."

# Check if Heroku CLI is installed
if ! command -v heroku &> /dev/null; then
    echo "❌ Heroku CLI not installed. Please install it first."
    exit 1
fi

# Check if logged in to Heroku
if ! heroku auth:whoami &> /dev/null; then
    echo "❌ Not logged in to Heroku. Please run 'heroku login' first."
    exit 1
fi

# Check required environment variables
if [ -z "$GOOGLE_API_KEY" ]; then
    echo "❌ GOOGLE_API_KEY environment variable not set"
    exit 1
fi

if [ -z "$QDRANT_URL" ]; then
    echo "❌ QDRANT_URL environment variable not set"
    exit 1
fi

if [ -z "$QDRANT_API_KEY" ]; then
    echo "❌ QDRANT_API_KEY environment variable not set"
    exit 1
fi

# Get app name
read -p "Enter your Heroku app name: " APP_NAME

if [ -z "$APP_NAME" ]; then
    echo "❌ App name is required"
    exit 1
fi

echo "📱 Creating Heroku app: $APP_NAME"
heroku create $APP_NAME

echo "🔧 Setting environment variables..."
heroku config:set GOOGLE_API_KEY="$GOOGLE_API_KEY" --app $APP_NAME
heroku config:set QDRANT_URL="$QDRANT_URL" --app $APP_NAME
heroku config:set QDRANT_API_KEY="$QDRANT_API_KEY" --app $APP_NAME

echo "🚀 Deploying to Heroku..."
git add .
git commit -m "Deploy RAG chatbot to Heroku"
git push heroku main

echo "📚 Running document ingestion on Heroku..."
heroku run python ingest.py --app $APP_NAME

echo "✅ Deployment complete!"
echo "🌐 Your API is available at: https://$APP_NAME.herokuapp.com"
echo ""
echo "Next steps:"
echo "1. Update frontend API URL to: https://$APP_NAME.herokuapp.com"
echo "2. Test the /chat endpoint"
echo "3. Deploy frontend to Vercel/Netlify"