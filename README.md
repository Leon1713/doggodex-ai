# DoggoDex AI API

## Run the API locally (Windows PowerShell)

Use Python 3.14 or earlier. Python 3.14 is recommended for the commands below; do not use Python 3.15.

From the project directory, create and activate a virtual environment:

```powershell
py -3.14 --version
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Confirm the activated environment reports Python 3.14.x, then install the project dependencies:

```powershell
python --version
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell prevents activation, allow scripts for the current PowerShell process and activate again:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\.venv\Scripts\Activate.ps1
```

Start the Uvicorn server on port 8001:

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8001 --reload
```

The API will be available at `http://localhost:8001`; interactive API documentation is at `http://localhost:8001/docs`.