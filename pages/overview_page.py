"""
Overview Page - Dashboard Home
Shows summary metrics and key insights
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from db_utils import fetch_data, get_summary_stats, safe_int, safe_float

def show():
    """Display overview page"""
    st.title("📊 Dashboard Overview")
    st.markdown("### Real-Time Job Market Intelligence")
    
    # Get summary statistics
    stats = get_summary_stats()
    
    # Top row - Primary KPIs
    st.markdown("#### 📈 Key Performance Indicators")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="📋 Total Jobs Analyzed",
            value=f"{stats['total_jobs']:,}",
            delta=f"+{stats['recent_jobs']} last hour"
        )
    
    with col2:
        st.metric(
            label="🏢 Active Companies",
            value=f"{stats['companies']:,}",
            help="Number of unique companies posting jobs"
        )
    
    with col3:
        st.metric(
            label="💼 Job Roles",
            value=f"{stats['roles']:,}",
            help="Number of different job positions"
        )
    
    with col4:
        st.metric(
            label="😊 Positive Sentiment",
            value=f"{stats['positive_pct']}%",
            delta="Hiring sentiment score"
        )
    
    st.markdown("---")
    
    # Second row - Salary metrics
    st.markdown("#### 💰 Salary Insights")
    col5, col6, col7, col8 = st.columns(4)
    
    with col5:
        st.metric(
            label="Average Salary",
            value=f"₹{stats['avg_salary']:.1f} LPA"
        )
    
    with col6:
        st.metric(
            label="Median Salary",
            value=f"₹{stats['median_salary']:.1f} LPA"
        )
    
    with col7:
        st.metric(
            label="Top Paying Company",
            value=stats['top_company'],
            delta=f"₹{stats['top_company_salary']:.1f}L avg"
        )
    
    with col8:
        st.metric(
            label="Most Demanded Skill",
            value=stats['top_skill'],
            delta=f"{stats['top_skill_count']} mentions"
        )
    
    st.markdown("---")
    
    # Activity timeline
    st.markdown("#### 📅 Activity Timeline (Last 24 Hours)")
    
    timeline_data = fetch_data("""
        SELECT 
            DATE_FORMAT(posted_date, '%Y-%m-%d %H:00:00') as hour,
            COUNT(*) as job_count
        FROM jobs
        WHERE posted_date >= NOW() - INTERVAL 24 HOUR
        GROUP BY hour
        ORDER BY hour
    """)
    
    if not timeline_data.empty:
        fig = px.line(
            timeline_data, 
            x='hour', 
            y='job_count',
            title='Jobs Posted per Hour',
            labels={'hour': 'Time', 'job_count': 'Number of Jobs'},
            markers=True
        )
        fig.update_traces(line_color='#1f77b4', line_width=3)
        fig.update_layout(hovermode='x unified')
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Recent jobs and top companies
    col_left, col_right = st.columns([3, 2])
    
    with col_left:
        st.markdown("#### 🕐 Latest Job Postings")
        recent_jobs = fetch_data("""
            SELECT 
                j.company,
                j.role,
                j.location,
                j.salary,
                s.sentiment_label,
                DATE_FORMAT(j.posted_date, '%Y-%m-%d %H:%i') as posted_time
            FROM jobs j
            LEFT JOIN sentiment_analysis s ON j.job_id = s.job_id
            ORDER BY j.posted_date DESC
            LIMIT 15
        """)
        
        if not recent_jobs.empty:
            # Color code sentiment
            def color_sentiment(val):
                if val == 'Positive':
                    return 'background-color: #d4edda; color: #155724'
                elif val == 'Negative':
                    return 'background-color: #f8d7da; color: #721c24'
                else:
                    return 'background-color: #fff3cd; color: #856404'
            
            styled_df = recent_jobs.style.applymap(
                color_sentiment,
                subset=['sentiment_label']
            )
            st.dataframe(styled_df, use_container_width=True, hide_index=True)
        else:
            st.info("🔄 Waiting for data... Make sure producer is running!")
    
    with col_right:
        st.markdown("#### 🏆 Top Companies by Job Count")
        top_companies = fetch_data("""
            SELECT 
                company,
                COUNT(*) as job_count,
                AVG(salary) as avg_salary
            FROM jobs
            GROUP BY company
            ORDER BY job_count DESC
            LIMIT 10
        """)
        
        if not top_companies.empty:
            fig = px.bar(
                top_companies,
                y='company',
                x='job_count',
                orientation='h',
                title='',
                labels={'job_count': 'Jobs Posted', 'company': ''},
                color='avg_salary',
                color_continuous_scale='Viridis',
                text='job_count'
            )
            fig.update_traces(textposition='outside')
            fig.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Sentiment distribution quick view
    st.markdown("#### 🎭 Sentiment Overview")
    
    sentiment_overview = fetch_data("""
        SELECT 
            sentiment_label,
            COUNT(*) as count,
            AVG(sentiment_score) as avg_score
        FROM sentiment_analysis
        GROUP BY sentiment_label
    """)
    
    if not sentiment_overview.empty:
        col1, col2, col3 = st.columns(3)
        
        for idx, row in sentiment_overview.iterrows():
            label = row['sentiment_label']
            count = safe_int(row['count'])
            score = safe_float(row['avg_score'])
            
            if label == 'Positive':
                with col1:
                    st.success(f"**😊 {label}**")
                    st.metric("Count", f"{count:,}", f"Score: {score:.2f}")
            elif label == 'Neutral':
                with col2:
                    st.warning(f"**😐 {label}**")
                    st.metric("Count", f"{count:,}", f"Score: {score:.2f}")
            else:
                with col3:
                    st.error(f"**😞 {label}**")
                    st.metric("Count", f"{count:,}", f"Score: {score:.2f}")