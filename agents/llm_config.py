import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def get_llm(is_orchestrator=False):
    model_name = os.getenv("ORCHESTRATOR_LLM_MODEL", "openai/gpt-oss-20b:free") if is_orchestrator else os.getenv("DEFAULT_LLM_MODEL", "openai/gpt-oss-20b:free")
    
    return ChatOpenAI(
        model=model_name,
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        temperature=0.0
    )
