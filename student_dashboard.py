import streamlit as st
from database import get_user_profile, get_user_achievements, submit_achievement
from datetime import datetime

def show_student_dashboard():
    """Display student dashboard with profile, achievements, and submission form"""
    st.markdown("## 📊 Student Dashboard")
    
    # Get user profile
    profile = get_user_profile(st.session_state.user_id)
    if not profile:
        st.error("Unable to load profile data.")
        return
    
    # Profile Overview Section
    st.markdown("### 👤 Profile Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("👤 Name", profile['name'])
    
    with col2:
        st.metric("🏆 Total Points", profile['points'])
    
    with col3:
        st.metric("📈 Rank", f"#{profile['rank']}")
    
    with col4:
        st.metric("📅 Attendance", f"{profile['attendance_percentage']}%")
    
    # Roll Number
    if profile['roll_number']:
        st.info(f"🎫 Roll Number: {profile['roll_number']}")
    
    st.divider()
    
    # Achievement Submission Form
    st.markdown("### 🎯 Submit New Achievement")
    
    with st.form("achievement_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            title = st.text_input(
                "Achievement Title *",
                placeholder="e.g., Python Certification, Robotics Competition Winner"
            )
            
            proof_url = st.text_input(
                "Proof URL",
                placeholder="https://certificate-link.com or project repository"
            )
        
        with col2:
            description = st.text_area(
                "Description *",
                placeholder="Provide details about your achievement, what you learned, and its significance...",
                height=100
            )
        
        submit_btn = st.form_submit_button("🚀 Submit Achievement", type="primary", use_container_width=True)
        
        if submit_btn:
            if title and description:
                if submit_achievement(st.session_state.user_id, title, description, proof_url):
                    st.success("🎉 Achievement submitted successfully! It's now pending faculty review.")
                    st.rerun()
                else:
                    st.error("Failed to submit achievement. Please try again.")
            else:
                st.error("Please fill in all required fields (Title and Description).")
    
    st.divider()
    
    # My Achievements Section
    st.markdown("### 🏆 My Achievements")
    
    achievements = get_user_achievements(st.session_state.user_id)
    
    if achievements:
        for achievement in achievements:
            # Status color coding
            if achievement['status'] == 'approved':
                status_color = "🟢"
                status_text = "Approved"
            elif achievement['status'] == 'rejected':
                status_color = "🔴"
                status_text = "Rejected"
            else:
                status_color = "🟡"
                status_text = "Pending"
            
            with st.container():
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    st.markdown(f"**{achievement['title']}**")
                    st.markdown(f"*{achievement['description']}*")
                    if achievement['proof_url']:
                        st.markdown(f"🔗 [View Proof]({achievement['proof_url']})")
                
                with col2:
                    st.markdown(f"{status_color} **{status_text}**")
                    if achievement['status'] == 'approved':
                        st.markdown(f"⭐ **{achievement['points_awarded']} pts**")
                
                with col3:
                    st.markdown(f"📅 {achievement['created_at'].strftime('%Y-%m-%d')}")
                    if achievement['reviewed_at']:
                        st.markdown(f"✅ {achievement['reviewed_at'].strftime('%Y-%m-%d')}")
                
                st.divider()
    else:
        st.info("🎯 No achievements submitted yet. Submit your first achievement above!")
    
    # Quick Stats
    st.markdown("### 📈 Quick Statistics")
    
    if achievements:
        total_achievements = len(achievements)
        approved_achievements = len([a for a in achievements if a['status'] == 'approved'])
        pending_achievements = len([a for a in achievements if a['status'] == 'pending'])
        rejected_achievements = len([a for a in achievements if a['status'] == 'rejected'])
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("📊 Total Submitted", total_achievements)
        
        with col2:
            st.metric("✅ Approved", approved_achievements)
        
        with col3:
            st.metric("⏳ Pending", pending_achievements)
        
        with col4:
            st.metric("❌ Rejected", rejected_achievements)
    
    # Motivational Message
    st.markdown("---")
    if profile['points'] > 0:
        st.success(f"🌟 Great job! You've earned {profile['points']} points so far. Keep learning and achieving!")
    else:
        st.info("🚀 Start your journey by submitting your first achievement above!")
