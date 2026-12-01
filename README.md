# Background Students API

A FastAPI service extending the Student CRUD API with non-blocking **background tasks** (`BackgroundTasks`) for report generation and notification delivery.

## Project Structure

```text
Background_Students_API/
├── main.py              # FastAPI app initialization and router registration
├── routers/
│   └── reports.py       # Background task functions and report/notification endpoints
├── .gitignore           # Ignores virtual environments, bytecode, and local database files
└── README.md            # Project documentation

Setup and Installation
Clone the repository:
git clone [https://github.com/mmsidi-us/Background_Students_API.git](https://github.com/mmsidi-us/Background_Students_API.git)
cd Background_Students_API

Create and activate a virtual environment:
python -m venv .venv
# Windows (Command Prompt)
.venv\Scripts\activate.bat
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Linux / macOS / WSL
source .venv/bin/activate

Install dependencies:
pip install fastapi uvicorn pydantic

Running the Application
Start the development server with Uvicorn:
uvicorn main:app --reload
