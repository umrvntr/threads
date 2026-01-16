.PHONY: setup start test stop clean logs

setup:
	@echo "Setting up virtual environment..."
	python -m venv .venv
	@echo "Installing backend dependencies in .venv..."
	@powershell -Command ".venv\Scripts\pip install -r backend/requirements.txt"
	@echo "Setting up frontend..."
	cd frontend && npm install

start:
	@echo "Starting Threads Bot System..."
	@powershell -Command "Start-Process cmd -ArgumentList '/c cd backend && set PYTHONPATH=.. && ..\.venv\Scripts\python app/main.py' -WindowStyle Normal"
	@powershell -Command "Start-Process cmd -ArgumentList '/c cd frontend && npm run dev' -WindowStyle Normal"
	@echo "Backend running at http://localhost:8000"
	@echo "Frontend running at http://localhost:9999"

test:
	@echo "Running backend tests..."
	@powershell -Command ".venv\Scripts\python -m pytest backend/tests"

stop:
	@echo "Finding and stopping processes..."
	@powershell -Command "Stop-Process -Name python -ErrorAction SilentlyContinue"
	@powershell -Command "Get-Process -Name node -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like '*vite*' } | Stop-Process"

logs:
	@echo "Viewing backend logs..."
	tail -f backend/bot.log

clean:
	@echo "Cleaning caches..."
	@powershell -Command "Remove-Item -Recurse -Force **/node_modules, **/__pycache__, **/.pytest_cache"
