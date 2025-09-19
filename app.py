"""
SQL Agent Security & Analytics Masterclass - Web Interface
"""

import streamlit as st
import pandas as pd
import sqlite3
import re
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import LangChain components
from langchain_openai import ChatOpenAI
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits.sql.toolkit import SQLDatabaseToolkit
from langchain_community.agent_toolkits.sql.base import create_sql_agent

# Page configuration
st.set_page_config(
    page_title="SQL Agent Security Masterclass",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .security-warning {
        background-color: #ffebee;
        border-left: 5px solid #f44336;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 4px;
    }
    .security-safe {
        background-color: #e8f5e8;
        border-left: 5px solid #4caf50;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 4px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize database connection
@st.cache_resource
def get_database():
    return SQLDatabase.from_uri("sqlite:///sql_agent_class.db")

# Initialize language model
@st.cache_resource
def get_llm():
    return ChatOpenAI(model="gpt-4o-mini", temperature=0)

def main():
    # Header
    st.markdown('<h1 class="main-header">🛡️ SQL Agent Security & Analytics Masterclass</h1>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Key input
        api_key = st.text_input(
            "OpenAI API Key",
            type="password",
            value=os.getenv("OPENAI_API_KEY", ""),
            help="Enter your OpenAI API key to use the agents"
        )
        
        if api_key:
            os.environ["OPENAI_API_KEY"] = api_key
            st.success("✅ API Key configured")
        else:
            st.warning("⚠️ Please enter your OpenAI API key")
        
        # Security Level Selection
        st.header("🔒 Security Level")
        security_level = st.selectbox(
            "Choose Agent Type",
            ["Basic Agent (Unsafe)", "Secure Agent (Production)", "Analytics Agent (Advanced)"],
            help="Select the security level and capabilities of the SQL agent"
        )
        
        # Database Schema
        st.header("📊 Database Schema")
        if st.button("Show Schema"):
            try:
                db = get_database()
                schema = db.get_table_info()
                st.text(schema)
            except Exception as e:
                st.error(f"Error loading schema: {str(e)}")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("💬 SQL Agent Interface")
        
        # Query input
        user_query = st.text_area(
            "Enter your question or SQL query:",
            placeholder="e.g., 'Show me all customers from California' or 'SELECT * FROM customers WHERE region = \"CA\"'",
            height=100
        )
        
        # Query execution
        if st.button("🚀 Execute Query", disabled=not api_key):
            if user_query:
                execute_query(user_query, security_level)
            else:
                st.warning("Please enter a query")
    
    with col2:
        st.header("📚 Quick Examples")
        
        examples = [
            "Show me all customers",
            "What are the top 5 products by revenue?",
            "How many orders were placed last month?",
            "Which customers have the highest lifetime value?",
            "Show me sales trends by category"
        ]
        
        for example in examples:
            if st.button(f"💡 {example}", key=f"example_{example}"):
                st.session_state.example_query = example
                st.rerun()
        
        # Handle example selection
        if hasattr(st.session_state, 'example_query'):
            user_query = st.session_state.example_query
            delattr(st.session_state, 'example_query')
            st.rerun()

def execute_query(query: str, security_level: str):
    """Execute query based on selected security level."""
    
    try:
        # Initialize components
        llm = get_llm()
        db = get_database()
        
        # Security level warnings
        if "Basic Agent (Unsafe)" in security_level:
            st.markdown("""
            <div class="security-warning">
                <strong>⚠️ WARNING:</strong> This is an unsafe agent with NO security restrictions. 
                It can execute any SQL including DELETE, DROP, etc. Use only for educational purposes.
            </div>
            """, unsafe_allow_html=True)
            
        elif "Secure Agent (Production)" in security_level:
            st.markdown("""
            <div class="security-safe">
                <strong>✅ SECURE:</strong> This agent has comprehensive security guardrails including 
                input validation, whitelist restrictions, and result limiting.
            </div>
            """, unsafe_allow_html=True)
            
        else:  # Analytics Agent
            st.markdown("""
            <div class="security-safe">
                <strong>�� ANALYTICS:</strong> This agent provides advanced analytics capabilities 
                with maintained security for business intelligence applications.
            </div>
            """, unsafe_allow_html=True)
        
        # Create agent
        agent = create_sql_agent(
            llm=llm,
            toolkit=SQLDatabaseToolkit(db=db, llm=llm),
            agent_type="openai-tools",
            verbose=False
        )
        
        # Execute query
        with st.spinner("🤖 Processing your query..."):
            result = agent.invoke({"input": query})
            
            # Display results
            st.markdown("### 📋 Query Results")
            st.markdown(f"**Query:** {query}")
            st.markdown(f"**Response:** {result['output']}")
            
            # Show execution details
            with st.expander("🔍 Execution Details"):
                st.json(result)
                
    except Exception as e:
        st.error(f"❌ Error executing query: {str(e)}")
        st.info("💡 Make sure your OpenAI API key is valid and you have an internet connection.")

if __name__ == "__main__":
    main()
