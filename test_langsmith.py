import os
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_openai import ChatOpenAI

def test_tracing():
    # Only test if api keys are present
    if not os.getenv("LANGCHAIN_API_KEY") or not os.getenv("OPENROUTER_API_KEY"):
        print("Missing LANGCHAIN_API_KEY or OPENROUTER_API_KEY. Trace not sent.")
        print("Please fill out your .env file with valid keys and try again.")
        return

    print("Sending trace to LangSmith...")
    # use a free generic model to trace via OpenRouter
    llm = ChatOpenAI(
        model="openai/gpt-oss-20b:free",
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY")
    ) 
    
    messages = [
        SystemMessage(content="You are a helpful test assistant."),
        HumanMessage(content="Hello! This is a test trace for LangSmith.")
    ]
    
    try:
        response = llm.invoke(messages)
        print("Response received:", response.content)
        print("Check your LangSmith UI to confirm trace visibility.")
    except Exception as e:
        print(f"Error invoking model: {e}")

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv() # Load variables from .env
    test_tracing()
