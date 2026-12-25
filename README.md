# 🏢 AI-Powered HR Assistant

An interactive, tool-calling HR assistant built with **LangChain**, **Google Gemini API**, **LangSmith**, and **Gradio**.

This project automates daily employee HR inquiries by connecting an LLM to dedicated Python tools—eliminating hallucinations while fetching employee records, checking leave balances, retrieving company policies, and generating tailored interview questions.

---

## ✨ Key Features

- **Employee Details Lookup (`get_employee_details`):** Retrieves an employee's name, department, and role using their Employee ID (e.g., `E12345`).
- **Leave Balance Check (`check_leave_balance`):** Instantly checks remaining paid leave days for a given employee.
- **Interview Question Generator (`generate_interview_questions`):** Generates technical and behavioral interview questions tailored to any specified job role.
- **Company Policy Retrieval (`get_company_policy`):** Provides accurate answers on official HR policies including remote work, annual leave, working hours, and salary schedules.
- **Multi-Turn Conversation Memory:** Remembers conversation context and previously shared Employee IDs across turns.
- **Streaming Responses:** Delivers progressive word-by-word responses in the Gradio web interface.
- **Observability & Tracing (LangSmith):** Logs every agent reasoning step, tool call, input, and output in real time via LangSmith.

---

## 📸 Screenshots

**Home screen with example prompts**

![Home screen of the HR assistant with four example prompts](docs/screenshots/home.jpg)

**Leave balance question**

![The assistant answers that employee E12345 has 12 leave days remaining](docs/screenshots/leave-balance.jpg)

**Company policy question**

![The assistant explains the company's remote work policy](docs/screenshots/policy-question.jpg)

**Leave balance question in Arabic**

![The assistant answers an Arabic question about the leave balance of E12345 in Arabic](docs/screenshots/leave-balance-arabic.jpg)

---

## 🛠️ Tech Stack

- **Language:** Python 3.10+
- **AI Framework:** LangChain (`langchain`, `langchain-classic`, `langchain-google-genai`)
- **LLM:** Google Gemini (`gemini-3.5-flash-lite`)
- **Tracing & Monitoring:** LangSmith
- **Web UI:** Gradio
- **Environment Management:** `python-dotenv`

---

## 📂 Project Structure

```text
hr-ai-assistant/
├── .env                 # API keys & LangSmith configuration (ignored by Git)
├── .gitignore           # Excludes sensitive files and virtual environments
├── requirements.txt     # Project dependencies
├── hr_tools.py          # HR tool definitions and mock employee/policy databases
├── agent.py             # LangChain tool-calling agent and conversation memory
├── app.py               # Gradio web interface with streaming support
├── eval/
│   ├── test_cases.json  # 20 questions with the expected tool for each
│   └── run_eval.py      # Tool-selection evaluation script
└── README.md            # Project documentation
```

---

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/aboodyal1996/hr-ai-assistant.git
cd hr-ai-assistant
```

### 2. Create and Activate a Virtual Environment (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 4. Configure Environment Variables (`.env`)
Create a `.env` file in the root directory and add your credentials:
```env
GOOGLE_API_KEY="your_google_gemini_api_key"

# LangSmith Tracing Configuration
LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT="https://api.smith.langchain.com"
LANGCHAIN_API_KEY="your_langsmith_api_key"
LANGCHAIN_PROJECT="HR-Assistant-Project"
```

### 5. Run the Application
```powershell
python app.py
```
Open the local URL displayed in your terminal (`http://127.0.0.1:7860`) to start interacting with the HR Assistant.

---

## 💡 Example Prompts

You can test the assistant using sample Employee IDs (`E12345`, `E67890`, `E11223`) with prompts such as:

- *"What is the remaining leave balance for employee E12345?"*
- *"Can you retrieve employee details for E67890?"*
- *"Generate interview questions for a Data Scientist."*
- *"What is the company policy on remote work?"*

---

## 📊 Evaluation

The evaluation checks whether the agent picks the right tool for a question. A case passes only if the expected tool was called and no other tool was.

| Question type | Passed |
|---|---|
| Direct requests | 11/11 |
| Vague wording | 5/5 |
| Follow-ups that rely on conversation memory | 4/4 |
| **Tool-selection accuracy** | **20/20 (100%)** |

Results are from a single run with `gemini-3.5-flash-lite` on 2026-12-25.

**Failure patterns:** none appeared in this run. The set is small and every question has one correct tool, so it does not cover cases such as a missing employee ID or a request that needs two tools.

Run it yourself (requires `GOOGLE_API_KEY` in `.env`):
```powershell
python eval/run_eval.py
```

---

## 👨‍💻 Author

Developed by **Abdulrahman Al-Sebaaei** as part of a hands-on AI Engineering portfolio focused on tool-calling agents and LLM applications.