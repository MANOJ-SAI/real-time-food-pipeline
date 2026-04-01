Write-Host "Starting local producer service..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "venv\Scripts\activate; python -m app.producer.main"

Start-Sleep -Seconds 3

Write-Host "Running local pipeline..."
venv\Scripts\activate
python -m app.local_simulator.run_local_pipeline