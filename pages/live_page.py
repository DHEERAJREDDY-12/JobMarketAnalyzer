"""
Live Analytics Page
Real-time monitoring and system analytics
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import time
from datetime import datetime
from db_utils import fetch_data, safe_int, safe_float

def show():
    """Display live analytics page"""
    st.title("📈 Live Analytics & Monitoring")
    st.markdown("### Real-time system performance and data flow monitoring")
    
    # Auto-refresh option
    auto_refresh = st.sidebar.checkbox("🔄 Auto-refresh (every 10 seconds)", value=False)
    
    if auto_refresh:
        st.sidebar.success("Auto-refresh enabled")
        placeholder = st.empty()
        
        while auto_refresh:
            with placeholder.container():
                render_analytics()
            time.sleep(10)
            st.rerun()
    else:
        render_analytics()

def render_analytics():
    """Render analytics content"""
    
    # System status
    st.markdown("#### 🖥️ System Status")
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Check database connection
    test_query = fetch_data("SELECT 1 as test")
    db_status = "🟢 Online" if not test_query.empty else "🔴 Offline"
    
    # Get latest job timestamp  
    latest_job = fetch_data("SELECT posted_date as latest FROM jobs ORDER BY posted_date DESC LIMIT 1")
    if not latest_job.empty and latest_job['latest'].iloc[0] is not None:
        try:
            from datetime import datetime
            import pandas as pd
            latest_time = pd.to_datetime(latest_job['latest'].iloc[0])
            time_diff = (pd.Timestamp.now() - latest_time).total_seconds()
            producer_status = "🟢 Active" if time_diff < 120 else "🟡 Idle"
        except:
            producer_status = "🟡 Unknown"
    else:
        producer_status = "🔴 No Data"
    
    with col1:
        st.metric("Database", db_status)
    with col2:
        st.metric("Kafka Producer", producer_status)
    with col3:
        st.metric("Data Processor", "🟢 Running")
    with col4:
        current_time = datetime.now().strftime("%H:%M:%S")
        st.metric("Current Time", current_time)
    
    st.markdown("---")
    
    # Real-time metrics
    st.markdown("#### ⚡ Real-Time Metrics")
    
    # Last 5 minutes activity
    recent_activity = fetch_data("""
        SELECT 
            COUNT(*) as jobs_last_5min
        FROM jobs
        WHERE posted_date >= NOW() - INTERVAL 5 MINUTE
    """)
    
    # Last hour activity
    hourly_activity = fetch_data("""
        SELECT 
            COUNT(*) as jobs_last_hour
        FROM jobs
        WHERE posted_date >= NOW() - INTERVAL 1 HOUR
    """)
    
    # Processing speed
    total_jobs = fetch_data("SELECT COUNT(*) as total FROM jobs")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        jobs_5min = safe_int(recent_activity['jobs_last_5min'].iloc[0] if not recent_activity.empty else 0)
        st.metric("Jobs (Last 5 min)", f"{jobs_5min:,}")
    
    with col2:
        jobs_hour = safe_int(hourly_activity['jobs_last_hour'].iloc[0] if not hourly_activity.empty else 0)
        st.metric("Jobs (Last Hour)", f"{jobs_hour:,}")
    
    with col3:
        total = safe_int(total_jobs['total'].iloc[0] if not total_jobs.empty else 0)
        st.metric("Total Jobs Processed", f"{total:,}")
    
    with col4:
        rate = jobs_hour
        st.metric("Processing Rate", f"{rate} jobs/hour")
    
    st.markdown("---")
    
    # Activity timeline
    st.markdown("#### 📊 Activity Timeline")
    
    timeline_query = fetch_data("""
        SELECT 
            DATE_FORMAT(posted_date, '%Y-%m-%d %H:%i:00') as minute_bucket,
            COUNT(*) as job_count
        FROM jobs
        WHERE posted_date >= NOW() - INTERVAL 2 HOUR
        GROUP BY minute_bucket
        ORDER BY minute_bucket
    """)
    
    if not timeline_query.empty:
        fig = px.area(
            timeline_query,
            x='minute_bucket',
            y='job_count',
            title='Jobs Posted (Last 2 Hours)',
            labels={'minute_bucket': 'Time', 'job_count': 'Number of Jobs'},
            color_discrete_sequence=['#1f77b4']
        )
        fig.update_traces(fill='tozeroy')
        fig.update_layout(hovermode='x unified')
        st.plotly_chart(fig, use_container_width=True)
    
    # Hourly breakdown
    hourly_breakdown = fetch_data("""
        SELECT 
            DATE_FORMAT(posted_date, '%H:00') as hour,
            COUNT(*) as count
        FROM jobs
        WHERE posted_date >= NOW() - INTERVAL 24 HOUR
        GROUP BY hour
        ORDER BY hour
    """)
    
    if not hourly_breakdown.empty:
        fig = px.bar(
            hourly_breakdown,
            x='hour',
            y='count',
            title='Jobs Distribution by Hour (Last 24 Hours)',
            labels={'hour': 'Hour of Day', 'count': 'Number of Jobs'},
            color='count',
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Data quality metrics
    st.markdown("#### 🎯 Data Quality Metrics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Jobs with sentiment
        sentiment_coverage = fetch_data("""
            SELECT 
                COUNT(DISTINCT j.job_id) * 100.0 / (SELECT COUNT(*) FROM jobs) as coverage
            FROM jobs j
            INNER JOIN sentiment_analysis s ON j.job_id = s.job_id
        """)
        
        if not sentiment_coverage.empty:
            coverage = safe_float(sentiment_coverage['coverage'].iloc[0])
            st.metric("Sentiment Analysis Coverage", f"{coverage:.1f}%")
            
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=coverage,
                title={'text': "Sentiment Coverage"},
                gauge={'axis': {'range': [None, 100]},
                      'bar': {'color': "#1f77b4"},
                      'steps': [
                          {'range': [0, 50], 'color': "#ffcccc"},
                          {'range': [50, 80], 'color': "#fff4cc"},
                          {'range': [80, 100], 'color': "#ccffcc"}],
                      'threshold': {'line': {'color': "red", 'width': 4}, 'thickness': 0.75, 'value': 90}}
            ))
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Jobs with skills
        skills_coverage = fetch_data("""
            SELECT 
                COUNT(DISTINCT job_id) * 100.0 / (SELECT COUNT(*) FROM jobs) as coverage
            FROM skill_demand
        """)
        
        if not skills_coverage.empty:
            coverage = safe_float(skills_coverage['coverage'].iloc[0])
            st.metric("Skills Extraction Coverage", f"{coverage:.1f}%")
            
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=coverage,
                title={'text': "Skills Coverage"},
                gauge={'axis': {'range': [None, 100]},
                      'bar': {'color': "#2ca02c"},
                      'steps': [
                          {'range': [0, 50], 'color': "#ffcccc"},
                          {'range': [50, 80], 'color': "#fff4cc"},
                          {'range': [80, 100], 'color': "#ccffcc"}],
                      'threshold': {'line': {'color': "red", 'width': 4}, 'thickness': 0.75, 'value': 90}}
            ))
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Top performers
    st.markdown("#### 🏆 Real-Time Top Performers")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Most Active Companies (Last Hour)**")
        active_companies = fetch_data("""
            SELECT company, COUNT(*) as count
            FROM jobs
            WHERE posted_date >= NOW() - INTERVAL 1 HOUR
            GROUP BY company
            ORDER BY count DESC
            LIMIT 5
        """)
        if not active_companies.empty:
            for idx, row in active_companies.iterrows():
                st.write(f"**{idx+1}.** {row['company']} - {row['count']} jobs")
        else:
            st.info("No recent activity")
    
    with col2:
        st.markdown("**Trending Roles (Last Hour)**")
        trending_roles = fetch_data("""
            SELECT role, COUNT(*) as count
            FROM jobs
            WHERE posted_date >= NOW() - INTERVAL 1 HOUR
            GROUP BY role
            ORDER BY count DESC
            LIMIT 5
        """)
        if not trending_roles.empty:
            for idx, row in trending_roles.iterrows():
                st.write(f"**{idx+1}.** {row['role']} - {row['count']} openings")
        else:
            st.info("No recent activity")
    
    with col3:
        st.markdown("**Hot Skills (Last Hour)**")
        hot_skills = fetch_data("""
            SELECT skill_name, COUNT(*) as count
            FROM skill_demand
            WHERE recorded_date >= NOW() - INTERVAL 1 HOUR
            GROUP BY skill_name
            ORDER BY count DESC
            LIMIT 5
        """)
        if not hot_skills.empty:
            for idx, row in hot_skills.iterrows():
                st.write(f"**{idx+1}.** {row['skill_name']} - {row['count']} mentions")
        else:
            st.info("No recent activity")
    
    st.markdown("---")
    
    # Latest processed jobs
    st.markdown("#### 🔄 Latest Processed Jobs (Live Feed)")
    
    latest_jobs = fetch_data("""
        SELECT 
            j.company,
            j.role,
            j.salary,
            s.sentiment_label,
            DATE_FORMAT(j.posted_date, '%H:%i:%S') as time
        FROM jobs j
        LEFT JOIN sentiment_analysis s ON j.job_id = s.job_id
        ORDER BY j.posted_date DESC
        LIMIT 10
    """)
    
    if not latest_jobs.empty:
        st.dataframe(latest_jobs, use_container_width=True, hide_index=True)
    else:
        st.info("Waiting for incoming data...")
    
    # Refresh button
    if st.button("🔄 Refresh Now"):
        st.rerun()