import streamlit as st
import requests
import time
import os

API_URL = os.getenv("API_URL", "http://localhost:8000")

# Setup generic UI Page parameters
st.set_page_config(page_title="MARA Researcher", page_icon="🕵️", layout="wide")

# Side Navigation
with st.sidebar:
    st.header("⚙️ Diagnostics")
    st.markdown(f"**Connected API:** `{API_URL}`")
    if st.button("Reset Session Memory"):
        if "messages" in st.session_state:
            del st.session_state["messages"]
        st.rerun()

st.title("🕵️ MARA Multi-Agent System")
st.markdown("Ask deep research questions. The local AI will autonomously build sub-questions, scan Wikipedia/ArXiv/Tavily, critique itself, and print the results.")

# Session state dictionary handles preserving message states seamlessly between re-renders
if "messages" not in st.session_state:
    st.session_state.messages = []

# Refresh memory array graphically
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Bottom text input logic 
if prompt := st.chat_input("Enter your research mandate..."):
    # Output the User Prompt visually
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Initialize generic UI element for system messages
    with st.chat_message("assistant"):
        status_box = st.empty()
        
        try:
            # 1. Start Initial Network API Request
            status_box.info("Submitting mandate to AI Orchestrator...")
            # Using the FastAPI endpoints created in Phase 5
            response = requests.post(f"{API_URL}/research", json={"query": prompt})
            response.raise_for_status()
            task_id = response.json().get("task_id")
            
            # 2. Wait and Poll Backend
            with st.spinner("AI Agents are researching. This multi-step process can take a minute..."):
                is_completed = False
                
                while not is_completed:
                    time.sleep(2)
                    status_res = requests.get(f"{API_URL}/status/{task_id}")
                    
                    if status_res.status_code == 200:
                        current_status = status_res.json().get("status")
                        
                        if current_status == "completed":
                            is_completed = True
                        elif current_status == "failed":
                            err = status_res.json().get("error", "Unknown Graph Exception")
                            st.error(f"Research pipeline crashed: {err}")
                            break
                    else:
                        st.error("Lost connection to REST API.")
                        break

            # 3. Harvest Results and Bind
            if is_completed:
                result_res = requests.get(f"{API_URL}/results/{task_id}")
                result_res.raise_for_status()
                final_answer = result_res.json().get("result")
                
                # Clear UI Loading block
                status_box.empty() 
                
                # Render to screen
                st.markdown(final_answer)
                
                # Add system output directly into browser memory
                st.session_state.messages.append({"role": "assistant", "content": final_answer})

        except requests.exceptions.RequestException as e:
            st.error(f"HTTP Network exception targeting {API_URL}: {e}")
