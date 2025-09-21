import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from database import get_leaderboard

def show_leaderboard():
    """Display public leaderboard with rankings and visualizations"""
    st.markdown("## 🏆 Student Leaderboard")
    st.markdown("### 🎯 Top Performers in SkillVerse")
    
    # Get leaderboard data
    leaderboard_data = get_leaderboard()
    
    if not leaderboard_data:
        st.error("Unable to load leaderboard data.")
        return
    
    # Convert to DataFrame for easier manipulation
    df = pd.DataFrame(leaderboard_data)
    
    # Display current user's position if logged in as student
    if st.session_state.get('user_role') == 'student':
        user_rank = df[df['name'] == st.session_state.user_name]
        if not user_rank.empty:
            rank = user_rank.iloc[0]['rank']
            points = user_rank.iloc[0]['points']
            st.info(f"📍 **Your Position:** Rank #{rank} with {points} points")
    
    # Top 3 podium
    st.markdown("### 🥇 Top 3 Champions")
    
    if len(df) >= 3:
        col1, col2, col3 = st.columns(3)
        
        # 2nd place
        with col1:
            if len(df) >= 2:
                second = df.iloc[1]
                st.markdown(f"""
                <div style="text-align: center; padding: 20px; background-color: #f0f0f0; border-radius: 10px; border: 3px solid silver;">
                    <h2>🥈</h2>
                    <h3>{second['name']}</h3>
                    <p><strong>{second['points']} points</strong></p>
                    <p>Roll: {second['roll_number']}</p>
                </div>
                """, unsafe_allow_html=True)
        
        # 1st place
        with col2:
            first = df.iloc[0]
            st.markdown(f"""
            <div style="text-align: center; padding: 20px; background-color: #fff7cd; border-radius: 10px; border: 3px solid gold;">
                <h2>🥇</h2>
                <h3>{first['name']}</h3>
                <p><strong>{first['points']} points</strong></p>
                <p>Roll: {first['roll_number']}</p>
            </div>
            """, unsafe_allow_html=True)
        
        # 3rd place
        with col3:
            if len(df) >= 3:
                third = df.iloc[2]
                st.markdown(f"""
                <div style="text-align: center; padding: 20px; background-color: #f0f0f0; border-radius: 10px; border: 3px solid #CD7F32;">
                    <h2>🥉</h2>
                    <h3>{third['name']}</h3>
                    <p><strong>{third['points']} points</strong></p>
                    <p>Roll: {third['roll_number']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    st.divider()
    
    # Interactive visualization
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 📊 Points Distribution")
        
        # Create bar chart
        fig = px.bar(
            df.head(10),  # Top 10
            x='name',
            y='points',
            title='Top 10 Students by Points',
            color='points',
            color_continuous_scale='viridis'
        )
        
        fig.update_layout(
            xaxis_title="Student Name",
            yaxis_title="Points",
            xaxis_tickangle=-45,
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 📈 Statistics")
        
        total_students = len(df)
        total_points = df['points'].sum()
        avg_points = df['points'].mean()
        median_points = df['points'].median()
        
        st.metric("👥 Total Students", total_students)
        st.metric("🎯 Total Points", f"{total_points:,}")
        st.metric("📊 Average Points", f"{avg_points:.1f}")
        st.metric("📈 Median Points", f"{median_points:.1f}")
        
        # Points distribution pie chart for those with > 0 points
        active_students = df[df['points'] > 0]
        if len(active_students) > 0:
            fig_pie = px.pie(
                values=[len(active_students), total_students - len(active_students)],
                names=['Active', 'Inactive'],
                title='Student Activity'
            )
            st.plotly_chart(fig_pie, use_container_width=True)
    
    # Full leaderboard table
    st.markdown("### 📋 Complete Rankings")
    
    # Format the data for display
    display_df = df.copy()
    display_df['Points'] = display_df['points']
    display_df['Student Name'] = display_df['name']
    display_df['Roll Number'] = display_df['roll_number']
    display_df['Rank'] = display_df['rank'].astype(str) + "."
    
    # Color code based on points
    def highlight_top_performers(row):
        if row['points'] > 0:
            if row['rank'] <= 3:
                return ['background-color: #fff7cd'] * len(row)  # Gold for top 3
            elif row['rank'] <= 10:
                return ['background-color: #e8f5e8'] * len(row)  # Light green for top 10
            else:
                return ['background-color: #f0f8ff'] * len(row)  # Light blue for others
        else:
            return ['background-color: #f5f5f5'] * len(row)  # Gray for zero points
    
    # Display table
    st.dataframe(
        display_df[['Rank', 'Student Name', 'Roll Number', 'Points']],
        use_container_width=True,
        hide_index=True
    )
    
    # Achievement insights
    st.markdown("### 🎯 Achievement Insights")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        high_achievers = len(df[df['points'] >= 100])
        st.metric("🌟 High Achievers", f"{high_achievers}", help="Students with 100+ points")
    
    with col2:
        active_students = len(df[df['points'] > 0])
        activity_rate = (active_students / total_students * 100) if total_students > 0 else 0
        st.metric("📊 Activity Rate", f"{activity_rate:.1f}%", help="Students with at least 1 point")
    
    with col3:
        if len(df) > 0:
            top_score = df.iloc[0]['points']
            st.metric("🏆 Highest Score", f"{top_score}", help="Points earned by top student")
    
    # Motivational messages
    if st.session_state.get('user_role') == 'student':
        user_data = df[df['name'] == st.session_state.user_name]
        if not user_data.empty:
            user_points = user_data.iloc[0]['points']
            user_rank = user_data.iloc[0]['rank']
            
            if user_rank <= 3:
                st.success("🎉 Congratulations! You're in the top 3! Keep up the excellent work!")
            elif user_rank <= 10:
                st.success("🌟 Great job! You're in the top 10! You're doing amazing!")
            elif user_points > 0:
                st.info("💪 You're making progress! Keep submitting achievements to climb the leaderboard!")
            else:
                st.info("🚀 Start your journey! Submit your first achievement to get on the leaderboard!")
    
    # Auto-refresh notice
    st.markdown("---")
    st.info("🔄 The leaderboard updates in real-time as faculty approve new achievements!")
