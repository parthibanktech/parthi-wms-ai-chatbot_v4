"""
🤖  Streamlit Chatbo
===========================================
Goal: Build a chatbot web interface using Streamlit

Learning Outcomes:
✅ Create a chatbot with Streamlit
✅ Use session state for conversation memory
✅ Build a chat interface
✅ Integrate OpenAI API with web interface
✅ Handle user interactions in web app

"""

import os
import streamlit as st
from datetime import datetime

try:
    from openai import OpenAI
except ImportError:
    st.error("❌ OpenAI library not installed. Run: pip install openai")
    st.stop()

# Page configuration
st.set_page_config(
    page_title="Parthi WMS AI Chatbot",
    page_icon="🤖",
    layout="wide"
) 

# Initialize OpenAI client
@st.cache_resource
def init_openai():
    """Initialize OpenAI client"""
    api_key = st.secrets.get("OPENAI_API_KEY", os.getenv("OPENAI_API_KEY"))
    if not api_key:
        st.error("❌ OpenAI API key not found! Please set OPENAI_API_KEY environment variable.")
        return None
    
    return OpenAI(api_key=api_key)

def get_ai_response(client, user_input, conversation_history):
    """Get AI response"""
    try:
        # Prepare messages
        messages = [
            {"role": "system", "content": "You are a helpful WMS Solution Delivery. Keep responses concise and friendly to client. "}
        ]
        
        # Add conversation history
        for msg in conversation_history:
            messages.append({"role": msg["role"], "content": msg["content"]})
        
        # Add current user input
        messages.append({"role": "user", "content": user_input})
        
        # Get AI response
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=200,
            temperature=0.7
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        return f"❌ Error: {e}"

def main():
    """Main Streamlit chatbot app"""
    
    # Header
    st.title("🤖Parthi WMS AI Chatbot")
    st.markdown("**Chat with an AI assistant!**")
    
    # Initialize OpenAI
    client = init_openai()
    
    if not client:
        st.stop()
    
    # Sidebar
    with st.sidebar:
        st.header("🎯 Chatbot Info")
        st.markdown("""
        This chatbot uses:
        - **Streamlit** for web interface
        - **OpenAI API** for AI responses
        - **Session state** for memory
        
        **Features:**
        - Real-time chat
        - Conversation memory
        - Clean interface
        """)
        
        # Chat controls
        st.subheader("Chat Controls")
        if st.button("🗑️ Clear Chat"):
            st.session_state.messages = []
            st.rerun()
        
        # Display message count
        if "messages" in st.session_state:
            st.metric("Messages", len(st.session_state.messages))
    
    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Display chat messages
    st.header("💬 Chat")
    
    # Show conversation history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Type your message here..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get AI response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                # Prepare conversation history for API
                conversation_history = []
                for msg in st.session_state.messages[:-1]:  # Exclude current user message
                    conversation_history.append({"role": msg["role"], "content": msg["content"]})
                
                response = get_ai_response(client, prompt, conversation_history)
                st.markdown(response)
        
        # Add AI response to chat history
        st.session_state.messages.append({"role": "assistant", "content": response})
    

if __name__ == "__main__":
    main()
