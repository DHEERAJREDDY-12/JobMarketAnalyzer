"""
Company Reviews Page
Comprehensive company-role reviews and ratings
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from db_utils import fetch_data, get_companies_list, get_roles_list, safe_int, safe_float

def show():
    """Display company reviews page"""
    st.title("⭐ Company-Role Reviews")
    st.markdown("### Comprehensive analysis of hiring opportunities by company and role")
    
    # Filters
    st.sidebar.markdown("### 🔍 Filters")
    companies = ["All"] + get_companies_list()
    roles = ["All"] + get_roles_list()
    sentiments = ["All", "Positive", "Neutral", "Negative"]
    trends = ["All", "Increasing", "Stable", "Decreasing"]
    
    selected_company = st.sidebar.selectbox("Filter by Company", companies, key="review_company")
    selected_role = st.sidebar.selectbox("Filter by Role", roles, key="review_role")
    selected_sentiment = st.sidebar.selectbox("Filter by Sentiment", sentiments)
    selected_trend = st.sidebar.selectbox("Filter by Salary Trend", trends)
    
    where_conditions = []
    if selected_company != "All":
        where_conditions.append(f"company = '{selected_company}'")
    if selected_role != "All":
        where_conditions.append(f"role = '{selected_role}'")
    if selected_sentiment != "All":
        where_conditions.append(f"sentiment_label = '{selected_sentiment}'")
    if selected_trend != "All":
        where_conditions.append(f"salary_trend = '{selected_trend}'")
    
    where_clause = " AND " + " AND ".join(where_conditions) if where_conditions else ""
    
    # Summary metrics
    st.markdown("#### 📊 Review Summary")
    
    summary = fetch_data(f"""
        SELECT 
            COUNT(*) as total_reviews,
            COUNT(DISTINCT company) as unique_companies,
            COUNT(DISTINCT role) as unique_roles,
            AVG(avg_salary) as overall_avg_salary
        FROM company_reviews
        WHERE 1=1 {where_clause}
    """)
    
    if not summary.empty and safe_int(summary['total_reviews'].iloc[0]) > 0:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Reviews", f"{summary['total_reviews'].iloc[0]:,}")
        with col2:
            st.metric("Companies", f"{summary['unique_companies'].iloc[0]:,}")
        with col3:
            st.metric("Roles", f"{summary['unique_roles'].iloc[0]:,}")
        with col4:
            avg_sal = summary['overall_avg_salary'].iloc[0]
            st.metric("Avg Salary", f"₹{avg_sal:.1f}L" if avg_sal else "N/A")
    
    st.markdown("---")
    
    # Review distribution
    st.markdown("#### 📈 Review Distribution")
    
    col1, col2 = st.columns(2)
    
    with col1:
        sentiment_dist = fetch_data(f"""
            SELECT sentiment_label, COUNT(*) as count
            FROM company_reviews
            WHERE 1=1 {where_clause}
            GROUP BY sentiment_label
        """)
        
        if not sentiment_dist.empty:
            fig = px.pie(
                sentiment_dist,
                values='count',
                names='sentiment_label',
                title='Sentiment Distribution',
                color='sentiment_label',
                color_discrete_map={'Positive': '#2ca02c', 'Neutral': '#ff7f0e', 'Negative': '#d62728'},
                hole=0.4
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        trend_dist = fetch_data(f"""
            SELECT salary_trend, COUNT(*) as count
            FROM company_reviews
            WHERE 1=1 {where_clause}
            GROUP BY salary_trend
        """)
        
        if not trend_dist.empty:
            fig = px.pie(
                trend_dist,
                values='count',
                names='salary_trend',
                title='Salary Trend Distribution',
                color='salary_trend',
                color_discrete_map={'Increasing': '#2ca02c', 'Stable': '#ff7f0e', 'Decreasing': '#d62728'},
                hole=0.4
            )
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Top rated company-role combinations
    st.markdown("#### 🏆 Top Rated Opportunities")
    
    top_opportunities = fetch_data(f"""
        SELECT 
            company,
            role,
            sentiment_label,
            salary_trend,
            total_jobs,
            avg_salary,
            review_description
        FROM company_reviews
        WHERE sentiment_label = 'Positive' 
        AND salary_trend IN ('Increasing', 'Stable')
        {where_clause.replace('WHERE 1=1', '')}
        ORDER BY total_jobs DESC, avg_salary DESC
        LIMIT 10
    """)
    
    if not top_opportunities.empty:
        for idx, row in top_opportunities.iterrows():
            avg_sal = safe_float(row['avg_salary'])
            with st.expander(f"✅ {row['company']} - {row['role']} (₹{avg_sal:.1f}L avg)"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"**Sentiment:** {row['sentiment_label']}")
                with col2:
                    st.write(f"**Salary Trend:** {row['salary_trend']}")
                with col3:
                    st.write(f"**Total Jobs:** {row['total_jobs']}")
                
                st.info(f"📝 {row['review_description']}")
    else:
        st.info("No top opportunities match your filters")
    
    st.markdown("---")
    
    # Companies comparison
    st.markdown("#### 🏢 Company Comparison")
    
    company_comparison = fetch_data(f"""
        SELECT 
            company,
            COUNT(*) as total_positions,
            AVG(avg_salary) as avg_company_salary,
            SUM(total_jobs) as total_job_postings,
            SUM(CASE WHEN sentiment_label = 'Positive' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as positive_pct
        FROM company_reviews
        WHERE 1=1 {where_clause}
        GROUP BY company
        HAVING total_positions >= 2
        ORDER BY positive_pct DESC, avg_company_salary DESC
        LIMIT 15
    """)
    
    if not company_comparison.empty:
        # Convert to numeric for plotting
        company_comparison['avg_company_salary'] = company_comparison['avg_company_salary'].apply(safe_float)
        company_comparison['positive_pct'] = company_comparison['positive_pct'].apply(safe_float)
        company_comparison['total_job_postings'] = company_comparison['total_job_postings'].apply(safe_int)
        
        fig = px.scatter(
            company_comparison,
            x='avg_company_salary',
            y='positive_pct',
            size='total_job_postings',
            color='company',
            hover_data=['total_positions'],
            title='Company Performance: Salary vs Positive Sentiment',
            labels={
                'avg_company_salary': 'Average Salary (LPA)',
                'positive_pct': 'Positive Sentiment %',
                'total_job_postings': 'Total Jobs'
            }
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.dataframe(company_comparison, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # Role analysis
    st.markdown("#### 🎯 Role Analysis")
    
    role_analysis = fetch_data(f"""
        SELECT 
            role,
            COUNT(*) as companies_offering,
            AVG(avg_salary) as role_avg_salary,
            SUM(total_jobs) as total_openings,
            SUM(CASE WHEN salary_trend = 'Increasing' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as increasing_pct
        FROM company_reviews
        WHERE 1=1 {where_clause}
        GROUP BY role
        HAVING companies_offering >= 2
        ORDER BY role_avg_salary DESC
        LIMIT 15
    """)
    
    if not role_analysis.empty:
        fig = px.bar(
            role_analysis,
            y='role',
            x='role_avg_salary',
            orientation='h',
            title='Average Salary by Role',
            labels={'role_avg_salary': 'Average Salary (LPA)', 'role': 'Job Role'},
            color='increasing_pct',
            color_continuous_scale='RdYlGn',
            text='role_avg_salary'
        )
        fig.update_traces(texttemplate='₹%{text:.1f}L', textposition='outside')
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
        
        st.dataframe(role_analysis, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # Complete reviews table
    st.markdown("#### 📋 All Company-Role Reviews")
    
    all_reviews = fetch_data(f"""
        SELECT 
            company,
            role,
            sentiment_label,
            salary_trend,
            total_jobs,
            avg_salary,
            review_description,
            DATE_FORMAT(last_updated, '%Y-%m-%d %H:%i') as last_updated
        FROM company_reviews
        WHERE 1=1 {where_clause}
        ORDER BY last_updated DESC, total_jobs DESC
    """)
    
    if not all_reviews.empty:
        # Color code based on sentiment
        def highlight_sentiment(row):
            if row['sentiment_label'] == 'Positive':
                return ['background-color: #d4edda'] * len(row)
            elif row['sentiment_label'] == 'Negative':
                return ['background-color: #f8d7da'] * len(row)
            else:
                return ['background-color: #fff3cd'] * len(row)
        
        styled_df = all_reviews.style.apply(highlight_sentiment, axis=1)
        st.dataframe(styled_df, use_container_width=True, hide_index=True, height=500)
        
        # Download button
        csv = all_reviews.to_csv(index=False)
        st.download_button(
            label="📥 Download Reviews as CSV",
            data=csv,
            file_name='company_role_reviews.csv',
            mime='text/csv'
        )
    else:
        st.info("No reviews available with current filters")
    
    st.markdown("---")
    
    # Insights section
    st.markdown("#### 💡 Key Insights")
    
    # Best company-role combo
    best_combo = fetch_data(f"""
        SELECT company, role, avg_salary, total_jobs
        FROM company_reviews
        WHERE sentiment_label = 'Positive' AND salary_trend = 'Increasing'
        ORDER BY avg_salary DESC
        LIMIT 1
    """)
    
    # Most active company
    most_active = fetch_data(f"""
        SELECT company, SUM(total_jobs) as total
        FROM company_reviews
        GROUP BY company
        ORDER BY total DESC
        LIMIT 1
    """)
    
    # Highest paying role
    highest_role = fetch_data(f"""
        SELECT role, AVG(avg_salary) as avg_sal
        FROM company_reviews
        GROUP BY role
        ORDER BY avg_sal DESC
        LIMIT 1
    """)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if not best_combo.empty:
            avg_sal = safe_float(best_combo['avg_salary'].iloc[0])
            st.success(f"""
            **🌟 Best Opportunity**  
            {best_combo['company'].iloc[0]} - {best_combo['role'].iloc[0]}  
            ₹{avg_sal:.1f}L
            """)
    
    with col2:
        if not most_active.empty:
            st.info(f"""
            **🔥 Most Active Hiring**  
            {most_active['company'].iloc[0]}  
            {most_active['total'].iloc[0]} total jobs
            """)
    
    with col3:
        if not highest_role.empty:
            avg_sal = safe_float(highest_role['avg_sal'].iloc[0])
            st.warning(f"""
            **💎 Highest Paying Role**  
            {highest_role['role'].iloc[0]}  
            ₹{avg_sal:.1f}L avg
            """)