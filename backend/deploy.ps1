# PowerShell Deployment Script for RAG Chatbot Backend
Write-Host "🚀 Deploying RAG Chatbot to Heroku..." -ForegroundColor Green

# Check if Heroku CLI is installed
if (-not (Get-Command "heroku" -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Heroku CLI not installed. Please install it first." -ForegroundColor Red
    exit 1
}

# Check if logged in to Heroku
try {
    heroku auth:whoami | Out-Null
} catch {
    Write-Host "❌ Not logged in to Heroku. Please run 'heroku login' first." -ForegroundColor Red
    exit 1
}

# Check required environment variables
if (-not $env:GOOGLE_API_KEY) {
    Write-Host "❌ GOOGLE_API_KEY environment variable not set" -ForegroundColor Red
    exit 1
}

if (-not $env:QDRANT_URL) {
    Write-Host "❌ QDRANT_URL environment variable not set" -ForegroundColor Red
    exit 1
}

if (-not $env:QDRANT_API_KEY) {
    Write-Host "❌ QDRANT_API_KEY environment variable not set" -ForegroundColor Red
    exit 1
}

# Get app name
$APP_NAME = Read-Host "Enter your Heroku app name"

if (-not $APP_NAME) {
    Write-Host "❌ App name is required" -ForegroundColor Red
    exit 1
}

Write-Host "📱 Creating Heroku app: $APP_NAME" -ForegroundColor Blue
heroku create $APP_NAME

Write-Host "🔧 Setting environment variables..." -ForegroundColor Blue
heroku config:set "GOOGLE_API_KEY=$env:GOOGLE_API_KEY" --app $APP_NAME
heroku config:set "QDRANT_URL=$env:QDRANT_URL" --app $APP_NAME
heroku config:set "QDRANT_API_KEY=$env:QDRANT_API_KEY" --app $APP_NAME

Write-Host "🚀 Deploying to Heroku..." -ForegroundColor Blue
git add .
git commit -m "Deploy RAG chatbot to Heroku"
git push heroku main

Write-Host "📚 Running document ingestion on Heroku..." -ForegroundColor Blue
heroku run python ingest.py --app $APP_NAME

Write-Host "✅ Deployment complete!" -ForegroundColor Green
Write-Host "🌐 Your API is available at: https://$APP_NAME.herokuapp.com" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Update frontend API URL to: https://$APP_NAME.herokuapp.com"
Write-Host "2. Test the /chat endpoint"
Write-Host "3. Deploy frontend to Vercel/Netlify"