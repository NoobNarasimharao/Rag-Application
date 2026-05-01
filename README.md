# ISRO RAG Project

## Overview

This repository contains a two-part application:

- `Frontend/` - React + Vite web UI
- `Backend/` - Python FastAPI server with RAG (Retrieval-Augmented Generation) support using FAISS, Ollama, and MySQL

The project is designed to run the frontend separately from the backend.

## Project Structure

- `Frontend/`
  - `package.json` - frontend dependencies and dev scripts
  - `src/` - React app source files
- `Backend/`
  - `server.py` - FastAPI backend server
  - `requirements.txt` - Python dependency list
  - `faiss.index` - prebuilt FAISS index file used by the backend

## Prerequisites

- Node.js and npm installed
- Python installed (use the `py` launcher on Windows)
- MySQL server available if you want the backend to connect to a database
- Ollama running locally at `http://127.0.0.1:11434` for the language model

## Frontend Setup and Run

1. Clone the repository:

```powershell
git clone <repo-url>
cd ISRO
```

2. Go to the frontend folder:

```powershell
cd Frontend
```

3. Install dependencies:

```powershell
npm install
```

4. Start the development server:

```powershell
npm run dev
```

5. Open the URL shown in the terminal (usually `http://localhost:5173`).

## Backend Setup and Run

1. Open a new terminal and go to the backend folder:

```powershell
cd d:\ISRO\Backend
```

2. Create a Python virtual environment:

```powershell
py -m venv venv
```

3. Activate the virtual environment:

PowerShell:
```powershell
.\venv\Scripts\Activate.ps1
```

Command Prompt:
```cmd
venv\Scripts\activate
```

4. Install backend dependencies:

```powershell
pip install -r requirements.txt
```

5. Create a `.env` file in `Backend/` if one is not already present. Example values:

```text
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=isro_rag
JWT_SECRET=isro_super_secret_key_change_me
JWT_EXPIRE_HOURS=72
```

6. Start the backend server:

```powershell
py server.py
```

7. The backend should start and load the FAISS index from `Backend/faiss.index`.

## Notes

- The backend uses `ollama` and expects the service to be available at `http://127.0.0.1:11434`.
- If MySQL is not running or connection variables are incorrect, `server.py` will report a connection failure.
- The frontend and backend run independently, so start both separately.

## Troubleshooting

- If the frontend does not start, confirm Node.js and npm are installed.
- If the backend fails on package install, make sure `pip` is using the virtual environment.
- If the backend cannot connect to MySQL, verify the database credentials in `.env`.
- If the Ollama model is unavailable, make sure Ollama is installed and running.
