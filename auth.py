import streamlit as st
from database import get_user_by_role

def show_login():
    """Display login interface with hardcoded authentication"""
    st.markdown("## 🔐 Login to SkillVerse")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### Select your role to continue")
        
        # Role selection
        role = st.selectbox(
            "I want to log in as:",
            ["", "Student", "Faculty"],
            key="role_select"
        )
        
        if role:
            # Get users for selected role
            users = get_user_by_role(role.lower())
            
            if users:
                # User selection dropdown
                user_options = ["Select a user..."] + [f"{user['name']} ({user['email']})" for user in users]
                selected_user_index = st.selectbox(
                    f"Select {role}:",
                    range(len(user_options)),
                    format_func=lambda x: user_options[x],
                    key="user_select"
                )
                
                if selected_user_index > 0:
                    selected_user = users[selected_user_index - 1]
                    
                    # Display selected user info
                    st.info(f"Selected: {selected_user['name']} ({selected_user['role'].title()})")
                    
                    # Login button
                    if st.button("🚀 Login", type="primary", use_container_width=True):
                        # Set session state
                        st.session_state.authenticated = True
                        st.session_state.user_role = selected_user['role']
                        st.session_state.user_id = selected_user['id']
                        st.session_state.user_name = selected_user['name']
                        st.success(f"Welcome, {selected_user['name']}!")
                        st.rerun()
            else:
                st.error(f"No {role.lower()} users found in the system.")
        
        # Info section
        st.markdown("---")
        st.markdown("""
        ### 📋 Demo Users Available:
        
        **Students:**
        - Alex Johnson, Sara Wilson, Mike Chen, Emily Davis, and more...
        
        **Faculty:**
        - Professor Smith, Dr. Jones
        
        *This is a demo system with hardcoded authentication for testing purposes.*
        """)

def logout():
    """Clear session state and logout user"""
    for key in ['authenticated', 'user_role', 'user_id', 'user_name']:
        if key in st.session_state:
            del st.session_state[key]
