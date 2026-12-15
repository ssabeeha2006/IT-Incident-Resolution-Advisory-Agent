# Project Dependencies

## IT Incident Resolution Advisory Agent

### 1. Overview

This document describes the external Python libraries required to run the IT Incident Resolution Advisory Agent.

The project uses Python libraries for the web interface, PDF document retrieval, AI integration, and workflow orchestration.

### 2. Required Dependencies

| Library | Purpose |
|---|---|
| Streamlit | Creates the interactive web application interface. |
| pypdf | Extracts text from the troubleshooting PDF. |
| langchain-core | Provides tool and language-model integration components. |
| langgraph | Manages the structured incident-resolution workflow. |
| langchain-groq | Connects the application to the Groq language model API. |

### 3. Installation

Open the terminal in the project directory and execute:

```bash
python -m pip install -r requirements.txt
```

### 4. Running the Application

Start the application using:

```bash
python -m streamlit run app.py
```

Streamlit will start the application and provide a local browser URL.

### 5. Python Standard Libraries

The project also uses built-in Python libraries, including:

- csv – Reads and writes CSV records.
- os – Handles environment variables and file operations.
- re – Performs text pattern matching.
- datetime – Handles date and time values.
- json – Reads and writes JSON data.
- uuid – Generates unique identifiers.
- pathlib – Handles file paths.

These libraries are included with Python and do not require separate installation.

### 6. Groq API Configuration

The AI-assisted features require a valid Groq API key.

Configure the key using an environment variable:

```powershell
$env:GROQ_API_KEY = "YOUR_GROQ_API_KEY"
```

Do not hardcode API keys in source files or upload them to GitHub.

### 7. Important Notes

- Install the dependencies before running the application.
- Use the project's requirements.txt file to install packages in a new Python environment.
- An internet connection and valid API key are required for Groq-powered features.
- Package versions should remain compatible with the installed Python environment.