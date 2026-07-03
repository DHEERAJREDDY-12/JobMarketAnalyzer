"""
Salary Trends Page
Comprehensive salary analysis and trends
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from db_utils import fetch_data, get_companies_list, get_roles_list, safe_int, safe_float

def show():
    """Display salary trends page"""
    st.title("💰 Salary Trends Analysis")
    st.markdown("### Comprehensive salary insights across companies and roles")
    
    # Filters
    st.sidebar.markdown("### 🔍 Filters")
    companies = ["All"] + get_companies_list()
    roles = ["All"] + get_roles_list()
    
    selected_company = st.sidebar.selectbox("Filter by Company", companies, key="salary_company")
    selected_role = st.sidebar.selectbox("Filter by Role", roles, key="salary_role")
    
    where_conditions = []
    if selected_company != "All":
        where_conditions.append(f"company = '{selected_company}'")
    if selected_role != "All":
        where_conditions.append(f"role = '{selected_role}'")
    
    where_clause = " AND " + " AND ".join(where_conditions) if where_conditions else ""
    
    # Salary distribution overview
    st.markdown("#### 📊 Salary Distribution Overview")
    
    salary_stats = fetch_data(f"""
        SELECT 
            MIN(salary) as min_salary,
            MAX(salary) as max_salary,
            AVG(salary) as avg_salary,
            COUNT(*) as total_jobs
        FROM jobs
        WHERE 1=1 {where_clause}
    """)
    
    if not salary_stats.empty and safe_int(salary_stats['total_jobs'].iloc[0]) > 0:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Minimum Salary", f"₹{salary_stats['min_salary'].iloc[0]:.1f}L")
        with col2:
            st.metric("Maximum Salary", f"₹{salary_stats['max_salary'].iloc[0]:.1f}L")
        with col3:
            st.metric("Average Salary", f"₹{salary_stats['avg_salary'].iloc[0]:.1f}L")
        with col4:
            st.metric("Total Jobs", f"{salary_stats['total_jobs'].iloc[0]:,}")
        
        # Salary distribution histogram
        all_salaries = fetch_data(f"""
            SELECT salary
            FROM jobs
            WHERE 1=1 {where_clause}
        """)
        
        if not all_salaries.empty:
            fig = px.histogram(
                all_salaries,
                x='salary',
                nbins=30,
                title='Salary Distribution (LPA)',
                labels={'salary': 'Salary (LPA)', 'count': 'Number of Jobs'},
                color_discrete_sequence=['#1f77b4']
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Salary by company
    st.markdown("#### 🏢 Average Salary by Company")
    
    company_salary = fetch_data(f"""
        SELECT 
            company,
            AVG(salary) as avg_salary,
            MIN(salary) as min_salary,
            MAX(salary) as max_salary,
            COUNT(*) as job_count
        FROM jobs
        WHERE 1=1 {where_clause}
        GROUP BY company
        HAVING job_count >= 3
        ORDER BY avg_salary DESC
        LIMIT 20
    """)
    
    if not company_salary.empty:
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.bar(
                company_salary,
                x='company',
                y='avg_salary',
                title='Average Salary by Company (LPA)',
                labels={'avg_salary': 'Average Salary (LPA)', 'company': 'Company'},
                color='avg_salary',
                color_continuous_scale='Blues',
                text='avg_salary'
            )
            fig.update_traces(texttemplate='₹%{text:.1f}L', textposition='outside')
            fig.update_layout(xaxis_tickangle=-45, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Box plot for salary range
            fig = go.Figure()
            for idx, row in company_salary.head(10).iterrows():
                fig.add_trace(go.Box(
                    y=[row['min_salary'], row['avg_salary'], row['max_salary']],
                    name=row['company'],
                    boxmean='sd'
                ))
            fig.update_layout(
                title='Salary Range by Top 10 Companies',
                yaxis_title='Salary (LPA)',
                showlegend=True
            )
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Salary by role
    st.markdown("#### 🎯 Average Salary by Job Role")
    
    role_salary = fetch_data(f"""
        SELECT 
            role,
            AVG(salary) as avg_salary,
            MIN(salary) as min_salary,
            MAX(salary) as max_salary,
            COUNT(*) as job_count
        FROM jobs
        WHERE 1=1 {where_clause}
        GROUP BY role
        HAVING job_count >= 3
        ORDER BY avg_salary DESC
        LIMIT 15
    """)
    
    if not role_salary.empty:
        fig = px.bar(
            role_salary,
            y='role',
            x='avg_salary',
            orientation='h',
            title='Average Salary by Role (LPA)',
            labels={'avg_salary': 'Average Salary (LPA)', 'role': 'Job Role'},
            color='avg_salary',
            color_continuous_scale='Greens',
            text='avg_salary'
        )
        fig.update_traces(texttemplate='₹%{text:.1f}L', textposition='outside')
        fig.update_layout(showlegend=False, height=500)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Salary trends over time
    st.markdown("#### 📈 Salary Trends")
    
    trends_data = fetch_data(f"""
        SELECT 
            company,
            role,
            current_salary,
            previous_salary,
            salary_change_percent,
            trend_label,
            DATE_FORMAT(recorded_date, '%Y-%m-%d %H:%i') as recorded_time
        FROM salary_trends
        WHERE 1=1 {where_clause}
        ORDER BY recorded_date DESC
        LIMIT 50
    """)
    
    if not trends_data.empty:
        # Trend summary
        col1, col2, col3 = st.columns(3)
        
        increasing = len(trends_data[trends_data['trend_label'] == 'Increasing'])
        stable = len(trends_data[trends_data['trend_label'] == 'Stable'])
        decreasing = len(trends_data[trends_data['trend_label'] == 'Decreasing'])
        
        with col1:
            st.success(f"**📈 Increasing:** {increasing}")
        with col2:
            st.warning(f"**➡️ Stable:** {stable}")
        with col3:
            st.error(f"**📉 Decreasing:** {decreasing}")
        
        # Detailed trends table
        st.dataframe(trends_data, use_container_width=True, hide_index=True, height=400)
        
        # Trend visualization
        if len(trends_data) >= 5:
            # Convert to numeric for plotting
            trends_data['previous_salary'] = trends_data['previous_salary'].apply(safe_float)
            trends_data['current_salary'] = trends_data['current_salary'].apply(safe_float)
            trends_data['salary_change_percent'] = trends_data['salary_change_percent'].apply(safe_float).abs()
            
            fig = px.scatter(
                trends_data,
                x='previous_salary',
                y='current_salary',
                color='trend_label',
                size='salary_change_percent',
                hover_data=['company', 'role'],
                title='Salary Change: Previous vs Current',
                labels={'previous_salary': 'Previous Salary (LPA)', 'current_salary': 'Current Salary (LPA)'},
                color_discrete_map={'Increasing': '#2ca02c', 'Stable': '#ff7f0e', 'Decreasing': '#d62728'}
            )
            # Add diagonal line (no change)
            max_val = max(trends_data['previous_salary'].max(), trends_data['current_salary'].max())
            fig.add_trace(go.Scatter(
                x=[0, max_val],
                y=[0, max_val],
                mode='lines',
                name='No Change',
                line=dict(dash='dash', color='gray')
            ))
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Not enough historical data for salary trend analysis yet")
    
    st.markdown("---")
    
    # Salary comparison table
    st.markdown("#### 📋 Company-Role Salary Comparison")
    
    comparison = fetch_data(f"""
        SELECT 
            company,
            role,
            AVG(salary) as avg_salary,
            COUNT(*) as job_count
        FROM jobs
        WHERE 1=1 {where_clause}
        GROUP BY company, role
        HAVING job_count >= 2
        ORDER BY avg_salary DESC
        LIMIT 50
    """)
    
    if not comparison.empty:
        # Convert to numeric
        comparison['avg_salary'] = comparison['avg_salary'].apply(safe_float)
        comparison['avg_salary'] = comparison['avg_salary'].round(2)
        st.dataframe(comparison, use_container_width=True, hide_index=True, height=400)
        
        # Download button
        csv = comparison.to_csv(index=False)
        st.download_button(
            label="📥 Download Salary Data as CSV",
            data=csv,
            file_name='salary_comparison.csv',
            mime='text/csv'
        )