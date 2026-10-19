# AI Expense Tracker

AI Expense Tracker keeps tracks of your expenses. It can extract expense info from superstore receipts, store in a database and present a expense summary as a dashboard.

Manually tracking everyday purchases—especially long, itemized superstore receipts—is tedious, time-consuming, and prone to human error.

AI Expense Tracker solves this friction by turning a simple photo or digital receipt into structured financial data instantly, allowing users to effortlessly stay on top of their spending without the administrative headache.

## Tech Stack:
+ Python 3.12
+ Orchestration : Langchain
+ LLM : Google Gemini
+ Database : Sqlite
+ UI : Streamlit
+ Version Control : Git

## Pre-requisite:
+ Python3.12
+ Google Gemini API Key
+ Tavily API Key
+ Git

### Project Artifacts:
Python files, requirements.txt.

## Project Structure

```text
ai_expense_tracker/
├── .env                  # File for environment variables (API keys)
├── .gitignore            # Files and directories ignored by Git
├── README.md             # Project documentation and setup guide
├── requirements.txt      # Python dependencies
├── app.py                # Streamlit UI and dashboard application
├── db.py                 # SQLite database initialization and query helpers
├── process_receipt.py    # Receipt parsing and LLM orchestration logic
└── receipts.db           # SQLite database file (auto-generated)
```

### Run from local:
+ Clone the repo
```
    git clone https://github.com/joydeepkundu/ai_expense_tracker.git
```
+ Install the dependencies from requirements.txt
```
    pip install -r requirements.txt
```
+ Create a `.env` file in the project root to add API keys
```
    GEMINI_API_KEY=YOUR_GEMINI_API_KEY
    TAVILY_API_KEY=YOUR_TAVILY_API_KEY
```
+ Execute the app.py.
```
    streamlit run app.py
```

### Demo Video:

[Expense_Tracker_JoydeepKundu.webm](https://github.com/user-attachments/assets/ee20618e-1bfc-4903-9e99-27b7da77d275)





