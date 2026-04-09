import streamlit as st
import requests
import os

st.set_page_config(page_title="HEFA DB Query Agent", page_icon="🤖", layout="centered")

st.title("🤖 Intelligent Data Query Agent")
st.markdown("Ask anything natively about your **Clinical Facilities**, **HR capabilities**, or general contextual questions about the **HEFA Project**!")

# Fetch live Modal Endpoint URL set securely inside Streamlit Cloud Secrets box!
# Automatically defaults to localhost securely during local development testing.
API_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000/api/v1/query")

# Initialize native chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Iterate and display chat messages from history natively
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Optionally display hidden debugging technicals explicitly 
        if "technicals" in message and message["technicals"]:
            with st.expander("🔍 Show Underlying Technicals (For Engineers)", expanded=False):
                st.markdown("**Executed Logic / SQL Query:**")
                st.code(message["technicals"].get("generated_sql", ""), language="sql")
                if message["technicals"].get("raw_data"):
                    st.markdown(f"**Database Returned Payload ({len(message['technicals']['raw_data'])} rows):**")
                    st.json(message["technicals"]["raw_data"])

# Accept user input seamlessly
if prompt := st.chat_input("E.g., How many doctors are in phc television?"):
    
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        with st.spinner("Agent Pipeline Thinking... (Forwarding request to Modal API Backend)"):
            try:
                # Forward query cleanly via POST to backend AI API
                response = requests.post(API_URL, json={"question": prompt}, timeout=90)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    answer = data.get("explanation", "No exact explanation provided.")
                    sql_query = data.get("generated_sql", "")
                    raw_data = data.get("raw_data", [])
                    
                    st.markdown(answer)
                    
                    technicals_dict = {
                        "generated_sql": sql_query,
                        "raw_data": raw_data
                    }
                    
                    with st.expander("🔍 Show Underlying Technicals (For Engineers)", expanded=False):
                        st.markdown("**Executed Logic / SQL Query:**")
                        st.code(sql_query, language="sql")
                        st.markdown(f"**Database Returned Payload ({len(raw_data)} rows):**")
                        st.json(raw_data)
                        
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": answer,
                        "technicals": technicals_dict
                    })
                else:
                    error_msg = f"**Backend API Error {response.status_code}:**\n\n{response.text}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
                    
            except requests.exceptions.ConnectionError:
                err = f"❌ **Critical Network Error**: Unable to connect precisely to the backend Server. Ensure the **BACKEND_API_URL** in your Streamlit Secrets accurately mirrors your live Modal endpoint!"
                st.error(err)
                st.session_state.messages.append({"role": "assistant", "content": err})
