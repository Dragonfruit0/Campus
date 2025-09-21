import streamlit as st
from database import get_pending_achievements, review_achievement, upload_attendance
from datetime import date, datetime
import random

def show_faculty_dashboard():
    """Display faculty dashboard with achievement reviews and attendance upload"""
    st.markdown("## 👨‍🏫 Faculty Dashboard")
    
    # Create tabs for different functions
    tab1, tab2 = st.tabs(["📋 Review Achievements", "📸 Upload Attendance"])
    
    with tab1:
        show_achievement_reviews()
    
    with tab2:
        show_attendance_upload()

def show_achievement_reviews():
    """Show pending achievements for review"""
    st.markdown("### 📋 Pending Achievement Reviews")
    
    pending_achievements = get_pending_achievements()
    
    if not pending_achievements:
        st.info("🎉 No pending achievements to review! All caught up.")
        return
    
    st.markdown(f"**{len(pending_achievements)} achievement(s) waiting for your review:**")
    
    for i, achievement in enumerate(pending_achievements):
        with st.expander(f"🎯 {achievement['title']} - {achievement['student_name']}", expanded=i==0):
            # Achievement details
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**Student:** {achievement['student_name']} (Roll: {achievement['roll_number']})")
                st.markdown(f"**Title:** {achievement['title']}")
                st.markdown(f"**Description:**")
                st.markdown(achievement['description'])
                
                if achievement['proof_url']:
                    st.markdown(f"**Proof URL:** [🔗 View Evidence]({achievement['proof_url']})")
                
                st.markdown(f"**Submitted:** {achievement['created_at'].strftime('%Y-%m-%d %H:%M')}")
            
            with col2:
                st.markdown("### 🎯 Review Actions")
                
                # Points input
                points = st.number_input(
                    "Points to Award:",
                    min_value=0,
                    max_value=1000,
                    value=50,
                    step=10,
                    key=f"points_{achievement['id']}"
                )
                
                # Action buttons
                col_approve, col_reject = st.columns(2)
                
                with col_approve:
                    if st.button(
                        "✅ Approve",
                        key=f"approve_{achievement['id']}",
                        type="primary",
                        use_container_width=True
                    ):
                        if review_achievement(achievement['id'], 'approved', points, st.session_state.user_id):
                            st.success(f"✅ Achievement approved! {points} points awarded to {achievement['student_name']}.")
                            st.rerun()
                        else:
                            st.error("Failed to approve achievement.")
                
                with col_reject:
                    if st.button(
                        "❌ Reject",
                        key=f"reject_{achievement['id']}",
                        use_container_width=True
                    ):
                        if review_achievement(achievement['id'], 'rejected', 0, st.session_state.user_id):
                            st.warning(f"❌ Achievement rejected for {achievement['student_name']}.")
                            st.rerun()
                        else:
                            st.error("Failed to reject achievement.")

def show_attendance_upload():
    """Show attendance upload functionality with AI simulation"""
    st.markdown("### 📸 AI-Powered Attendance Upload")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("#### 📅 Attendance Details")
        
        # Class selection
        class_name = st.selectbox(
            "Select Class:",
            ["CS-101 (Programming Basics)", "CS-102 (Data Structures)", "CS-201 (Algorithms)", "CS-301 (Database Systems)"]
        )
        
        # Date selection
        attendance_date = st.date_input(
            "Class Date:",
            value=date.today(),
            max_value=date.today()
        )
        
        # File upload simulation
        uploaded_file = st.file_uploader(
            "Upload Attendance Sheet Photo:",
            type=['jpg', 'jpeg', 'png'],
            help="Upload a photo of the signed attendance sheet"
        )
        
        if uploaded_file is not None:
            st.image(uploaded_file, caption="Uploaded Attendance Sheet", use_column_width=True)
    
    with col2:
        st.markdown("#### 🤖 AI Processing Results")
        
        if uploaded_file is not None:
            # Simulate AI processing
            with st.spinner("🔍 AI is analyzing the attendance sheet..."):
                import time
                time.sleep(2)  # Simulate processing time
            
            # Generate simulated results (hardcoded for demo)
            detected_rolls = simulate_ai_attendance_detection()
            
            st.success("✅ AI Analysis Complete!")
            st.markdown("**Detected Roll Numbers:**")
            
            # Display detected roll numbers as tags
            roll_tags = " ".join([f"`{roll}`" for roll in detected_rolls])
            st.markdown(roll_tags)
            
            st.info(f"📊 **{len(detected_rolls)} students detected as present**")
            
            # Manual adjustment
            st.markdown("**Manual Adjustments:**")
            manual_rolls = st.text_input(
                "Add/Remove Roll Numbers (comma-separated):",
                placeholder="e.g., 1001, 1002, 1003",
                help="You can manually add or remove roll numbers"
            )
            
            # Final roll number list
            final_rolls = detected_rolls.copy()
            if manual_rolls:
                try:
                    manual_list = [int(roll.strip()) for roll in manual_rolls.split(',') if roll.strip()]
                    final_rolls = list(set(manual_list))  # Remove duplicates
                except ValueError:
                    st.error("Please enter valid roll numbers separated by commas.")
                    final_rolls = detected_rolls
            
            # Confirm and upload button
            if st.button("📤 Confirm & Upload Attendance", type="primary", use_container_width=True):
                if upload_attendance(class_name, attendance_date, final_rolls):
                    st.success(f"🎉 Attendance uploaded successfully!")
                    st.markdown(f"✅ **{len(final_rolls)}** students marked present for **{class_name}** on **{attendance_date}**")
                    
                    # Show attendance summary
                    st.markdown("**Students marked present:**")
                    present_tags = " ".join([f"`{roll}`" for roll in final_rolls])
                    st.markdown(present_tags)
                else:
                    st.error("Failed to upload attendance. Please try again.")
        else:
            st.info("📸 Upload an attendance sheet photo to begin AI analysis")
            
            # Demo information
            st.markdown("""
            **🤖 How our AI works:**
            
            1. **Image Analysis**: AI scans the uploaded photo
            2. **Handwriting Recognition**: Identifies roll numbers and signatures  
            3. **Verification**: Cross-references with student database
            4. **Results**: Provides detected present students for review
            
            *Note: This is a demo simulation - in production, this would use real AI/ML models*
            """)

def simulate_ai_attendance_detection():
    """Simulate AI attendance detection returning random roll numbers"""
    # Get all possible roll numbers (1001-1010 for demo)
    all_rolls = list(range(1001, 1011))
    
    # Randomly select 60-90% of students as present
    num_present = random.randint(6, 9)
    detected_rolls = random.sample(all_rolls, num_present)
    
    return sorted(detected_rolls)
