import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

from hr_tools import (
    get_employee_details,
    check_leave_balance,
    generate_interview_questions,
    get_company_policy,
)

load_dotenv()

# تجميع الأدوات
tools = [
    get_employee_details,
    check_leave_balance,
    generate_interview_questions,
    get_company_policy,
]

# تحميل نموذج Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0,
)

# إعداد التعليمات البرمجية للمساعد (System Prompt) لمنع الهلوسة وتنظيم الردود
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a helpful, professional AI HR Assistant. "
            "Use the provided tools whenever an employee asks for their details, leave balance, "
            "interview questions for a job role, or official company policies. "
            "If an employee asks for personal details or leave balance without providing an employee ID, "
            "politely ask them for their Employee ID (e.g., E12345) before calling any tool. "
            "Never invent or guess tool names, employee data, or policies.",
        ),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ]
)

# إنشاء الوكيل (Agent) ومنفذ الأدوات (AgentExecutor)
agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True,
)


def run_hr_assistant(user_message: str, history: list) -> str:
    """
    Converts Gradio chat history into LangChain messages and invokes the HR agent.
    """
    chat_history = []
    for turn in history:
        if isinstance(turn, dict):
            role = turn.get("role")
            content = turn.get("content", "")
            if role == "user":
                chat_history.append(HumanMessage(content=content))
            elif role == "assistant":
                chat_history.append(AIMessage(content=content))
        elif isinstance(turn, (list, tuple)) and len(turn) == 2:
            chat_history.append(HumanMessage(content=turn[0]))
            if turn[1]:
                chat_history.append(AIMessage(content=turn[1]))

    response = agent_executor.invoke(
        {
            "input": user_message,
            "chat_history": chat_history,
        }
    )

    # <-- التعديل يبدأ من هنا (الأسطر الأخيرة في الملف) -->
    output = response["output"]

    if isinstance(output, list):
        text_parts = []
        for item in output:
            if isinstance(item, dict) and "text" in item:
                text_parts.append(item["text"])
            else:
                text_parts.append(str(item))
        return "\n".join(text_parts)

    return str(output)