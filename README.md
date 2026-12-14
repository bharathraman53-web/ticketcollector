# Week 1: Tool-Calling LLM Order Assistant

A beginner Python project demonstrating manual Gemini function calling. The model chooses whether to call a Python function; the application executes that function and sends its result back to Gemini.

## Features
- Gemini API integration using the `google-genai` SDK
- Explicit JSON schema for `lookup_order_status(order_id)`
- Six fictional sample orders
- Unknown order handling
- Prints the raw tool-call response, tool arguments, tool result, and final model answer
- API key stored in `.env` (never commit it)

## 1. Requirements
- Python 3.10+
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

## 2. Setup (Windows PowerShell)
```powershell
cd week1_tool_calling_agent
py -m venv .venv
.venv\\Scripts\\Activate.ps1
py -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and replace the placeholder with your own API key.

## 3. Run offline checks
```powershell
py offline_test.py
```
These checks test the local Python function only; they do not prove Gemini connectivity.

## 4. Run the real Gemini tool-calling demo
```powershell
py main.py
```
Try:
- `What's the status of order A123?`
- `What's the status of order Z999?`

The terminal should show the model's tool-call step, the Python function result, and Gemini's final response.

## 5. GitHub
```powershell
git init
git add .
git status
git commit -m "Build Week 1 Gemini tool-calling order assistant"
```
Before committing, confirm `.env` is not listed by `git status`.

## How it works
1. The application sends the user question and a JSON tool schema to Gemini.
2. Gemini returns a structured function call with an order ID.
3. Python runs `lookup_order_status()` locally.
4. The application sends the tool result back to Gemini.
5. Gemini writes a final answer grounded in the returned result.

## Important
The order records are fictional hardcoded demo data. This is a learning project, not a real order-tracking service.
