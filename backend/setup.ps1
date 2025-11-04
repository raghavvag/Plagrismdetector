# Setup script for backend
Write-Host "Setting up AI Plagiarism Detection Backend..." -ForegroundColor Green

# Create virtual environment
Write-Host "`nCreating virtual environment..." -ForegroundColor Yellow
python -m venv venv

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1

# Upgrade pip
Write-Host "`nUpgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# Install dependencies
Write-Host "`nInstalling dependencies (this may take a while)..." -ForegroundColor Yellow
pip install -r requirements.txt

# Download spaCy model
Write-Host "`nDownloading spaCy English model..." -ForegroundColor Yellow
python -m spacy download en_core_web_sm

# Create .env file
Write-Host "`nCreating .env file..." -ForegroundColor Yellow
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "✓ Created .env file (please update with your settings)" -ForegroundColor Green
} else {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
}

# Create data directories
Write-Host "`nCreating data directories..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "data/uploads" | Out-Null
New-Item -ItemType Directory -Force -Path "data/chroma" | Out-Null
Write-Host "✓ Created data directories" -ForegroundColor Green

Write-Host "`n✅ Backend setup complete!" -ForegroundColor Green
Write-Host "`nNext steps:" -ForegroundColor Cyan
Write-Host "1. Start Docker containers: docker-compose up -d" -ForegroundColor White
Write-Host "2. Initialize database: python init_db.py" -ForegroundColor White
Write-Host "3. Run the server: uvicorn app.main:app --reload" -ForegroundColor White
