# Curriculum-Industry Skill Feature Store Pipeline Runner
# This script executes all steps of the Feast Feature Store process.

# Clear output and print header
Clear-Host
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "Curriculum-Industry Skill Feature Store Pipeline Using Feast" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# Step 1: Install dependencies and generate data
Write-Host "`n[Step 1/6] Extracting and preparing student dropout dataset..." -ForegroundColor Green
python data_generator.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "Error generating dataset. Pipeline aborted." -ForegroundColor Red
    exit 1
}

# Step 2: Register definitions with Feast
Write-Host "`n[Step 2/6] Registering features with Feast (feast apply)..." -ForegroundColor Green
$env:FEAST_USAGE="False"
feast apply
if ($LASTEXITCODE -ne 0) {
    Write-Host "Error running feast apply. Pipeline aborted." -ForegroundColor Red
    exit 1
}

# Step 3: Retrieve historical features
Write-Host "`n[Step 3/6] Retrieving historical features from offline Parquet store..." -ForegroundColor Green
python historical_retrieval.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "Error retrieving historical features. Pipeline aborted." -ForegroundColor Red
    exit 1
}

# Step 4: Train Machine Learning Model
Write-Host "`n[Step 4/6] Training machine learning model using Feast features..." -ForegroundColor Green
python train_model.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "Error training model. Pipeline aborted." -ForegroundColor Red
    exit 1
}

# Step 5: Materialize features to Online Store (SQLite)
Write-Host "`n[Step 5/6] Materializing features into SQLite online store..." -ForegroundColor Green
python materialize.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "Error materializing features. Pipeline aborted." -ForegroundColor Red
    exit 1
}

# Step 6: Retrieve online features and make predictions
Write-Host "`n[Step 6/6] Retrieving online features and running model prediction..." -ForegroundColor Green
python online_retrieval.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "Error during online retrieval and prediction. Pipeline aborted." -ForegroundColor Red
    exit 1
}

Write-Host "`n==========================================================" -ForegroundColor Cyan
Write-Host "Pipeline completed successfully!" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
