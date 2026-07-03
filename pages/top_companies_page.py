"""
Top Companies Hiring Page
Shows which companies are actively hiring with hiring trends
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from db_utils import fetch_data, safe_int, safe_float
from datetime import datetime, timedelta

def show():
    """Display top companies hiring page"""
    st.title("🏆 Top Companies Hiring")
    st.markdown("### Real-Time Hiring Activity & Trends")
    
    # Time filter
    time_filter = st.selectbox(
        "📅 Time Period",
        ["Last 7 Days", "Last 30 Days", "Last 90 Days", "All Time"],
        index=1
    )
    
    # Convert to days
    days_map = {
        "Last 7 Days": 7,
        "Last 30 Days": 30,
        "Last 90 Days": 90,
        "All Time": 365000
    }
    days = days_map[time_filter]
    
    # Fetch top companies data
    query = f"""
        SELECT 
            j.company,
            COUNT(*) as total_jobs,
            COUNT(DISTINCT j.role) as unique_roles,
            AVG(j.salary) as avg_salary,
            MAX(j.posted_at) as latest_posting,
            SUM(CASE WHEN sa.sentiment_label = 'Positive' THEN 1 ELSE 0 END) as positive_jobs,
            SUM(CASE WHEN sa.sentiment_label = 'Neutral' THEN 1 ELSE 0 END) as neutral_jobs,
            SUM(CASE WHEN sa.sentiment_label = 'Negative' THEN 1 ELSE 0 END) as negative_jobs
        FROM jobs j
        LEFT JOIN sentiment_analysis sa ON j.job_id = sa.job_id
        WHERE j.posted_at >= DATE_SUB(NOW(), INTERVAL {days} DAY)
        GROUP BY j.company
        HAVING total_jobs > 0
        ORDER BY total_jobs DESC
    """
    
    try:
        df = fetch_data(query)
        
        if df.empty:
            st.warning(f"⚠️ No hiring data available for {time_filter.lower()}. Start the processor to collect data!")
            return
        
        # Convert types
        df['total_jobs'] = df['total_jobs'].apply(safe_int)
        df['unique_roles'] = df['unique_roles'].apply(safe_int)
        df['avg_salary'] = df['avg_salary'].apply(safe_float)
        df['positive_jobs'] = df['positive_jobs'].apply(safe_int)
        df['neutral_jobs'] = df['neutral_jobs'].apply(safe_int)
        df['negative_jobs'] = df['negative_jobs'].apply(safe_int)
        
        # Calculate positive percentage
        df['positive_pct'] = ((df['positive_jobs'] / df['total_jobs']) * 100).round(1)
        
        # Top metrics
        st.markdown("#### 📊 Hiring Activity Summary")
        
        col1, col2, col3, col4 = st.columns(4)
        
        total_companies = len(df)
        total_openings = df['total_jobs'].sum()
        avg_salary_all = df['avg_salary'].mean()
        most_active = df.iloc[0]['company'] if not df.empty else "N/A"
        
        col1.metric("🏢 Active Companies", f"{total_companies}")
        col2.metric("📋 Total Openings", f"{total_openings:,}")
        col3.metric("💰 Avg Salary Offered", f"₹{avg_salary_all:.1f}L")
        col4.metric("🔥 Most Active", most_active)
        
        st.markdown("---")
        
        # Top 15 companies by job count
        st.markdown("#### 🏆 Top 15 Companies by Openings")
        
        top15 = df.head(15).copy()
        
        fig = px.bar(
            top15,
            x='total_jobs',
            y='company',
            orientation='h',
            color='positive_pct',
            color_continuous_scale='RdYlGn',
            labels={
                'total_jobs': 'Number of Job Openings',
                'company': 'Company',
                'positive_pct': 'Positive Sentiment %'
            },
            hover_data=['unique_roles', 'avg_salary']
        )
        
        fig.update_layout(
            height=600,
            yaxis={'categoryorder': 'total ascending'}
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Salary vs hiring volume
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 💰 Average Salary Offered")
            
            salary_top10 = df.nlargest(10, 'avg_salary')
            
            fig = px.bar(
                salary_top10,
                x='avg_salary',
                y='company',
                orientation='h',
                color_discrete_sequence=['#2ecc71'],
                labels={'avg_salary': 'Average Salary (LPA)', 'company': 'Company'}
            )
            
            fig.update_layout(
                height=400,
                yaxis={'categoryorder': 'total ascending'}
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### 🎯 Role Diversity")
            
            diversity_top10 = df.nlargest(10, 'unique_roles')
            
            fig = px.bar(
                diversity_top10,
                x='unique_roles',
                y='company',
                orientation='h',
                color_discrete_sequence=['#3498db'],
                labels={'unique_roles': 'Number of Unique Roles', 'company': 'Company'}
            )
            
            fig.update_layout(
                height=400,
                yaxis={'categoryorder': 'total ascending'}
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Sentiment breakdown
        st.markdown("#### 😊 Hiring Sentiment by Company (Top 12)")
        
        top12_sentiment = df.head(12).copy()
        
        # Create stacked data
        sentiment_data = []
        for _, row in top12_sentiment.iterrows():
            sentiment_data.append({
                'Company': row['company'],
                'Sentiment': 'Positive',
                'Count': row['positive_jobs']
            })
            sentiment_data.append({
                'Company': row['company'],
                'Sentiment': 'Neutral',
                'Count': row['neutral_jobs']
            })
            sentiment_data.append({
                'Company': row['company'],
                'Sentiment': 'Negative',
                'Count': row['negative_jobs']
            })
        
        sentiment_df = pd.DataFrame(sentiment_data)
        sentiment_df['Count'] = sentiment_df['Count'].apply(safe_int)
        
        if sentiment_df['Count'].sum() > 0:
            fig = px.bar(
                sentiment_df,
                x='Company',
                y='Count',
                color='Sentiment',
                color_discrete_map={
                    'Positive': '#00C851',
                    'Neutral': '#ffbb33',
                    'Negative': '#ff4444'
                },
                labels={'Count': 'Number of Jobs'}
            )
            
            fig.update_layout(
                height=400,
                xaxis_tickangle=-45,
                barmode='stack'
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Detailed company table
        st.markdown("#### 📋 Detailed Company Hiring Data")
        
        # Create display dataframe
        display_df = df.copy()
        display_df = display_df[[
            'company', 'total_jobs', 'unique_roles', 'avg_salary',
            'positive_pct', 'latest_posting'
        ]]
        
        display_df.columns = [
            'Company', 'Total Jobs', 'Unique Roles', 'Avg Salary (LPA)',
            'Positive %', 'Latest Posting'
        ]
        
        # Format columns
        display_df['Avg Salary (LPA)'] = display_df['Avg Salary (LPA)'].apply(
            lambda x: f"₹{x:.1f}L" if pd.notna(x) else "N/A"
        )
        display_df['Positive %'] = display_df['Positive %'].apply(
            lambda x: f"{x:.1f}%" if pd.notna(x) else "0%"
        )
        
        # Color code by job count
        def highlight_rows(row):
            if row['Total Jobs'] >= 20:
                return ['background-color: #d4edda'] * len(row)
            elif row['Total Jobs'] >= 10:
                return ['background-color: #fff3cd'] * len(row)
            else:
                return [''] * len(row)
        
        st.dataframe(
            display_df.style.apply(highlight_rows, axis=1),
            use_container_width=True,
            height=400
        )
        
        st.markdown("---")
        
        # Hiring insights
        st.markdown("#### 💡 Key Insights")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**🔥 Hottest Hiring:**")
            top3 = df.head(3)
            for idx, row in top3.iterrows():
                st.write(f"• **{row['company']}** - {row['total_jobs']} openings")
        
        with col2:
            st.markdown("**💰 Best Paying:**")
            top3_sal = df.nlargest(3, 'avg_salary')
            for idx, row in top3_sal.iterrows():
                st.write(f"• **{row['company']}** - ₹{row['avg_salary']:.1f}L avg")
        
        with col3:
            st.markdown("**😊 Most Positive:**")
            top3_pos = df.nlargest(3, 'positive_pct')
            for idx, row in top3_pos.iterrows():
                st.write(f"• **{row['company']}** - {row['positive_pct']:.0f}% positive")
        
        # Filter options
        st.markdown("---")
        st.markdown("#### 🔍 Filter Companies")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            min_jobs = st.number_input(
                "Minimum Job Openings",
                min_value=1,
                max_value=int(df['total_jobs'].max()),
                value=1
            )
        
        with col2:
            min_salary = st.number_input(
                "Minimum Avg Salary (LPA)",
                min_value=0.0,
                max_value=float(df['avg_salary'].max()),
                value=0.0,
                step=1.0
            )
        
        with col3:
            min_positive = st.slider(
                "Minimum Positive Sentiment %",
                0, 100, 0
            )
        
        # Apply filters
        filtered_df = df[
            (df['total_jobs'] >= min_jobs) &
            (df['avg_salary'] >= min_salary) &
            (df['positive_pct'] >= min_positive)
        ]
        
        st.write(f"**Showing {len(filtered_df)} companies matching filters**")
        
        if not filtered_df.empty:
            st.dataframe(
                filtered_df[[
                    'company', 'total_jobs', 'unique_roles',
                    'avg_salary', 'positive_pct'
                ]].rename(columns={
                    'company': 'Company',
                    'total_jobs': 'Jobs',
                    'unique_roles': 'Roles',
                    'avg_salary': 'Avg Salary',
                    'positive_pct': 'Positive %'
                }),
                use_container_width=True
            )
    
    except Exception as e:
        st.error(f"❌ Error loading hiring data: {e}")

if __name__ == "__main__":
    show()