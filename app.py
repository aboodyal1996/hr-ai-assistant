import time
import gradio as gr
from agent import run_hr_assistant


def chat_stream(message: str, history: list):
    """
    Calls the HR assistant and streams the response progressively to the Gradio UI.
    """
    full_response = run_hr_assistant(message, history)

    # محاكاة البث المتدرج للكلمات (Streaming effect) لتحسين تجربة المستخدم
    partial_text = ""
    for word in full_response.split(" "):
        partial_text += word + " "
        time.sleep(0.03)
        yield partial_text.strip()


demo = gr.ChatInterface(
    fn=chat_stream,
    title="🏢 AI-Powered HR Assistant",
    description=(
        "Ask about employee details, remaining leave balances, company policies, "
        "or generate interview questions for specific job roles.\n"
        "**Sample Employee IDs:** `E12345`, `E67890`, `E11223`"
    ),
    examples=[
        "What is the remaining leave balance for employee E12345?",
        "Can you retrieve employee details for E67890?",
        "Generate interview questions for a Data Scientist.",
        "What is the company policy on remote work?",
    ],
)

if __name__ == "__main__":
    demo.launch()