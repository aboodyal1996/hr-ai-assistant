from langchain_core.tools import tool

# قاعدة بيانات تجريبية للموظفين (Mock Database)
EMPLOYEES_DB = {
    "E12345": {
        "name": "Abdulrahman Al-Sebaaei",
        "department": "AI Engineering",
        "role": "AI Engineer",
        "remaining_leave_days": 12,
    },
    "E67890": {
        "name": "Sara Mansour",
        "department": "Human Resources",
        "role": "HR Specialist",
        "remaining_leave_days": 18,
    },
    "E11223": {
        "name": "Omar Khaled",
        "department": "IT Infrastructure",
        "role": "Systems Administrator",
        "remaining_leave_days": 7,
    },
}

# قاعدة بيانات سياسات الشركة (Bonus Challenge)
COMPANY_POLICIES = {
    "remote work": "Employees are eligible for hybrid remote work up to 2 days per week after completing their 3-month probation period, subject to manager approval.",
    "leave": "Full-time employees receive 21 paid annual leave days per year, plus official public holidays. Sick leave requires a medical report after 2 consecutive days.",
    "working hours": "Standard working hours are Sunday to Thursday, 9:00 AM to 5:00 PM, with a 1-hour flexible window.",
    "salary": "Salaries are transferred on the 27th of each month. Annual performance reviews and salary adjustments take place every January.",
}


@tool
def get_employee_details(employee_id: str) -> dict:
    """
    Retrieves the details of an employee (name, department, role) using their employee ID.
    Example employee_id format: 'E12345'.
    """
    emp = EMPLOYEES_DB.get(employee_id.upper().strip())
    if not emp:
        return {"error": f"Employee with ID '{employee_id}' was not found in the database."}
    return {
        "employee_id": employee_id.upper().strip(),
        "name": emp["name"],
        "department": emp["department"],
        "role": emp["role"],
    }


@tool
def check_leave_balance(employee_id: str) -> dict:
    """
    Checks and returns the remaining paid leave balance (in days) for a specific employee ID.
    Example employee_id format: 'E12345'.
    """
    emp = EMPLOYEES_DB.get(employee_id.upper().strip())
    if not emp:
        return {"error": f"Employee with ID '{employee_id}' was not found."}
    return {
        "employee_id": employee_id.upper().strip(),
        "name": emp["name"],
        "remaining_leave_days": emp["remaining_leave_days"],
    }


@tool
def generate_interview_questions(job_role: str) -> list:
    """
    Generates a list of tailored technical and behavioral interview questions for a given job role.
    """
    role_key = job_role.lower().strip()
    questions_bank = {
        "data scientist": [
            "How do you handle imbalanced datasets in classification problems?",
            "Explain the bias-variance tradeoff with a real-world example.",
            "What is the difference between L1 (Lasso) and L2 (Ridge) regularization?",
            "Describe an end-to-end machine learning project you deployed to production.",
        ],
        "software engineer": [
            "What are the four pillars of Object-Oriented Programming (OOP)?",
            "Explain the key differences between REST and GraphQL APIs.",
            "How do you optimize slow database queries in a high-traffic application?",
            "Describe a challenging bug you debugged and how you resolved it.",
        ],
        "ai engineer": [
            "How does Retrieval-Augmented Generation (RAG) reduce LLM hallucinations?",
            "Explain how tool/function calling works in modern LLM agents.",
            "What factors do you consider when choosing a chunking strategy and embedding model?",
            "How do you evaluate the latency and accuracy of an LLM-powered application?",
        ],
    }

    if role_key in questions_bank:
        return questions_bank[role_key]

    # أسئلة عامة لأي مسمى وظيفي آخر
    return [
        f"What key skills and experiences make you a strong fit for the {job_role} role?",
        f"Describe a complex problem you solved in a previous {job_role} or similar position.",
        f"How do you stay updated with the latest best practices and tools in {job_role}?",
        "Tell me about a time you collaborated across teams under a tight deadline.",
    ]


@tool
def get_company_policy(topic: str) -> str:
    """
    Retrieves official company HR policies on topics such as 'remote work', 'leave', 'working hours', or 'salary'.
    """
    topic_key = topic.lower().strip()
    for key, policy_text in COMPANY_POLICIES.items():
        if key in topic_key or topic_key in key:
            return policy_text
    return (
        "No specific policy found for that topic. Available policy topics are: "
        + ", ".join(COMPANY_POLICIES.keys())
    )