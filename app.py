import streamlit as st
import os
from auth import show_login, logout
from student_dashboard import show_student_dashboard
from faculty_dashboard import show_faculty_dashboard
from leaderboard import show_leaderboard
from student_portfolio import show_student_portfolios
from database import init_database

# Page configuration
st.set_page_config(
    page_title="SkillVerse - Student Achievement Tracking",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    # Initialize database
    init_database()
    
    # Initialize session state
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user_role' not in st.session_state:
        st.session_state.user_role = None
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'user_name' not in st.session_state:
        st.session_state.user_name = None
    
    # Header
    st.title("🎯 SkillVerse")
    st.markdown("### Student Achievement Tracking & Gamified Learning Platform")
    
    # Authentication check
    if not st.session_state.authenticated:
        show_login()
        return
    
    # Sidebar navigation
    with st.sidebar:
        st.write(f"👋 Welcome, {st.session_state.user_name}")
        st.write(f"Role: {st.session_state.user_role.title() if st.session_state.user_role else 'Unknown'}")
        
        # Navigation menu based on role
        if st.session_state.user_role == 'student':
            page = st.selectbox(
                "Navigate to:",
                ["Dashboard", "Leaderboard", "Student Portfolios"]
            )
        else:  # faculty
            page = st.selectbox(
                "Navigate to:",
                ["Faculty Dashboard", "Leaderboard", "Student Portfolios"]
            )
        
        st.divider()
        
        if st.button("🚪 Logout", use_container_width=True):
            logout()
            st.rerun()
    
    # Page routing
    if st.session_state.user_role == 'student':
        if page == "Dashboard":
            show_student_dashboard()
        elif page == "Leaderboard":
            show_leaderboard()
        elif page == "Student Portfolios":
            show_student_portfolios()
    else:  # faculty
        if page == "Faculty Dashboard":
            show_faculty_dashboard()
        elif page == "Leaderboard":
            show_leaderboard()
        elif page == "Student Portfolios":
            show_student_portfolios()

if __name__ == "__main__":
    main()
