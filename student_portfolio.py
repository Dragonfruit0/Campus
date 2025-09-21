import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from database import get_student_portfolio, get_all_students_for_portfolio

def show_student_portfolios():
    """Display student portfolio browsing and individual portfolio views"""
    st.markdown("## 🎓 Student Portfolios")
    st.markdown("### Explore Student Achievements and Skills")
    
    # URL parameters for direct portfolio access
    if 'portfolio_student_id' not in st.session_state:
        st.session_state.portfolio_student_id = None
    
    # Student selection
    students = get_all_students_for_portfolio()
    if not students:
        st.error("No students found in the system.")
        return
    
    # Portfolio navigation
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Student selection dropdown
        student_options = ["Select a student..."] + [f"{student['name']} (Roll: {student['roll_number']}) - {student['points']} pts" for student in students]
        selected_index = st.selectbox(
            "Choose a student to view their portfolio:",
            range(len(student_options)),
            format_func=lambda x: student_options[x],
            key="portfolio_student_select"
        )
    
    with col2:
        if st.button("🔄 Refresh Portfolios", use_container_width=True):
            st.rerun()
    
    if selected_index > 0:
        selected_student = students[selected_index - 1]
        st.session_state.portfolio_student_id = selected_student['id']
        show_individual_portfolio(selected_student['id'])
    else:
        show_portfolio_overview(students)

def show_portfolio_overview(students):
    """Show overview of all student portfolios"""
    st.markdown("---")
    st.markdown("### 📊 Portfolio Overview")
    
    # Quick stats
    total_students = len(students)
    active_students = len([s for s in students if s['points'] > 0])
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("👥 Total Students", total_students)
    with col2:
        st.metric("🌟 Active Portfolios", active_students)
    with col3:
        activity_rate = (active_students / total_students * 100) if total_students > 0 else 0
        st.metric("📊 Activity Rate", f"{activity_rate:.1f}%")
    
    # Student portfolio grid
    st.markdown("### 🎯 Student Portfolios")
    
    # Create grid of student cards
    cols_per_row = 3
    for i in range(0, len(students), cols_per_row):
        cols = st.columns(cols_per_row)
        for j, col in enumerate(cols):
            if i + j < len(students):
                student = students[i + j]
                with col:
                    create_student_card(student)

def create_student_card(student):
    """Create a student portfolio card"""
    # Determine rank badge color
    if student['rank'] <= 3:
        rank_color = "🥇" if student['rank'] == 1 else "🥈" if student['rank'] == 2 else "🥉"
        card_style = "background-color: #fff7cd; border: 2px solid gold;"
    elif student['rank'] <= 10:
        rank_color = "⭐"
        card_style = "background-color: #e8f5e8; border: 2px solid silver;"
    else:
        rank_color = "📊"
        card_style = "background-color: #f0f8ff; border: 1px solid #ddd;"
    
    # Create card HTML
    card_html = f"""
    <div style="padding: 15px; border-radius: 10px; margin: 10px 0; {card_style}">
        <h4>{rank_color} {student['name']}</h4>
        <p><strong>Rank:</strong> #{student['rank']}</p>
        <p><strong>Roll:</strong> {student['roll_number']}</p>
        <p><strong>Points:</strong> {student['points']}</p>
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)
    
    # View portfolio button
    if st.button(f"👀 View Portfolio", key=f"view_{student['id']}", use_container_width=True):
        st.session_state.portfolio_student_id = student['id']
        st.rerun()

def show_individual_portfolio(student_id):
    """Display individual student portfolio"""
    portfolio = get_student_portfolio(student_id)
    
    if not portfolio:
        st.error("Portfolio not found or student does not exist.")
        return
    
    student = portfolio['student']
    achievements = portfolio['achievements']
    stats = portfolio['stats']
    
    st.markdown("---")
    st.markdown(f"## 🎓 {student['name']}'s Portfolio")
    
    # Portfolio header with key stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("🏆 Current Rank", f"#{portfolio['rank']}")
    
    with col2:
        st.metric("⭐ Total Points", student['points'])
    
    with col3:
        st.metric("🎯 Achievements", stats['total_achievements'])
    
    with col4:
        st.metric("📅 Attendance", f"{portfolio['attendance_percentage']:.1f}%")
    
    # Student info section
    st.markdown("### 👤 Student Information")
    
    col1, col2 = st.columns(2)
    with col1:
        st.info(f"**📧 Email:** {student['email']}")
        st.info(f"**🎫 Roll Number:** {student['roll_number']}")
    
    with col2:
        st.info(f"**📅 Joined:** {student['created_at'].strftime('%B %Y')}")
        if stats['avg_points_per_achievement']:
            st.info(f"**📊 Avg Points/Achievement:** {stats['avg_points_per_achievement']:.1f}")
    
    # Achievements timeline
    if achievements:
        st.markdown("### 🏆 Achievement Timeline")
        
        # Achievement visualization
        show_achievement_timeline(achievements)
        
        # Achievement details
        st.markdown("### 📋 Achievement Details")
        
        for i, achievement in enumerate(achievements):
            with st.expander(f"🎯 {achievement['title']} - {achievement['points_awarded']} pts", expanded=i<3):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"**Description:** {achievement['description']}")
                    if achievement['proof_url']:
                        st.markdown(f"**Proof:** [🔗 View Evidence]({achievement['proof_url']})")
                    
                    st.markdown(f"**Reviewed by:** {achievement['reviewed_by_name']}")
                    st.markdown(f"**Submitted:** {achievement['created_at'].strftime('%Y-%m-%d')}")
                    st.markdown(f"**Approved:** {achievement['reviewed_at'].strftime('%Y-%m-%d')}")
                
                with col2:
                    # Achievement badge
                    points = achievement['points_awarded']
                    if points >= 100:
                        badge = "🥇 Gold"
                        badge_color = "#FFD700"
                    elif points >= 50:
                        badge = "🥈 Silver"
                        badge_color = "#C0C0C0"
                    else:
                        badge = "🥉 Bronze"
                        badge_color = "#CD7F32"
                    
                    st.markdown(f"""
                    <div style="text-align: center; padding: 10px; background-color: {badge_color}30; border-radius: 10px;">
                        <h3>{badge}</h3>
                        <p><strong>{points} Points</strong></p>
                    </div>
                    """, unsafe_allow_html=True)
    else:
        st.info("🎯 No approved achievements yet. Encourage this student to start submitting their accomplishments!")
    
    # Portfolio sharing section
    st.markdown("### 🔗 Share Portfolio")
    portfolio_url = f"Direct link: `/portfolio/{student['id']}`"
    st.code(portfolio_url)
    st.info("💡 This portfolio can be shared publicly to showcase the student's achievements.")

def show_achievement_timeline(achievements):
    """Create a timeline visualization of achievements"""
    if not achievements:
        return
    
    # Prepare data for timeline
    dates = [ach['reviewed_at'] for ach in achievements]
    titles = [ach['title'] for ach in achievements]
    points = [ach['points_awarded'] for ach in achievements]
    
    # Create timeline chart
    fig = go.Figure()
    
    # Add timeline markers
    fig.add_trace(go.Scatter(
        x=dates,
        y=points,
        mode='markers+lines',
        marker=dict(
            size=[max(10, min(30, p/5)) for p in points],  # Size based on points
            color=points,
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title="Points")
        ),
        line=dict(width=2, color='lightblue'),
        text=[f"{title}<br>{pts} points" for title, pts in zip(titles, points)],
        hovertemplate='<b>%{text}</b><br>Date: %{x}<extra></extra>',
        name="Achievements"
    ))
    
    fig.update_layout(
        title="Achievement Timeline",
        xaxis_title="Date",
        yaxis_title="Points Awarded",
        hovermode='closest',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Achievement summary chart
    col1, col2 = st.columns(2)
    
    with col1:
        # Points distribution
        fig_pie = px.pie(
            values=points,
            names=titles,
            title="Points Distribution by Achievement"
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # Monthly achievement count
        monthly_data = {}
        for ach in achievements:
            month_key = ach['reviewed_at'].strftime('%Y-%m')
            monthly_data[month_key] = monthly_data.get(month_key, 0) + 1
        
        if monthly_data:
            fig_bar = px.bar(
                x=list(monthly_data.keys()),
                y=list(monthly_data.values()),
                title="Achievements per Month",
                labels={'x': 'Month', 'y': 'Number of Achievements'}
            )
            st.plotly_chart(fig_bar, use_container_width=True)