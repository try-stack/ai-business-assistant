"""
Launcher script for the AI Customer Service Agent with multiple interfaces.
"""

import streamlit as st
import subprocess
import sys
import os
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="AI Agent Launcher",
    page_icon="🚀",
    layout="wide"
)

def main():
    """Main launcher interface."""
    
    st.title("🚀 AI Customer Service Agent Launcher")
    st.markdown("---")
    
    st.markdown("""
    Welcome to the AI Customer Service Agent! Choose an interface to get started:
    """)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("🤖 Chat Interface")
        st.markdown("""
        - Interactive chat with AI agent
        - Sentiment analysis
        - Conversation history
        - Knowledge base integration
        """)
        
        if st.button("🚀 Launch Chat Interface", key="chat"):
            st.info("Chat interface is running at: http://localhost:8501")
    
    with col2:
        st.subheader("🐍 Package Manager")
        st.markdown("""
        - Install/uninstall packages
        - Search PyPI packages
        - Manage requirements.txt
        - Upgrade packages
        """)
        
        if st.button("🚀 Launch Package Manager", key="packages"):
            # Start package manager
            try:
                subprocess.Popen([
                    sys.executable, "-m", "streamlit", "run", 
                    "src/ui/package_manager.py", 
                    "--server.port", "8502"
                ])
                st.success("Package manager started at: http://localhost:8502")
            except Exception as e:
                st.error(f"Failed to start package manager: {e}")
    
    with col3:
        st.subheader("⚙️ System Status")
        st.markdown("""
        - API server status
        - Database connections
        - Environment info
        - Logs and monitoring
        """)
        
        if st.button("🚀 Launch System Monitor", key="monitor"):
            st.info("System monitoring features coming soon...")
    
    st.markdown("---")
    
    # Current status
    st.subheader("📊 Current Status")
    
    # Check API status
    try:
        import requests
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            st.success("✅ FastAPI Backend: Online")
        else:
            st.error("❌ FastAPI Backend: Error")
    except:
        st.error("❌ FastAPI Backend: Offline")
    
    # Check environment
    st.info(f"🐍 Python Version: {sys.version}")
    st.info(f"📁 Working Directory: {os.getcwd()}")
    
    # Quick actions
    st.subheader("⚡ Quick Actions")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("🔄 Restart Backend"):
            st.info("Backend restart functionality coming soon...")
    
    with col2:
        if st.button("📝 View Logs"):
            st.info("Log viewing functionality coming soon...")
    
    with col3:
        if st.button("⚙️ Settings"):
            st.info("Settings panel coming soon...")
    
    with col4:
        if st.button("📚 Documentation"):
            st.info("Documentation viewer coming soon...")

if __name__ == "__main__":
    main()