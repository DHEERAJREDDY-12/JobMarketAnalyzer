"""
Skills Demand Page
In-depth skills analysis and demand trends
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from db_utils import fetch_data, get_roles_list, safe_int, safe_float

def show():
    """Display skills demand page"""
    st.title("🛠️ Skills Demand Analysis")
    st.markdown("### Discover the most in-demand technical and professional skills")
    
    # Filters
    st.sidebar.markdown("### 🔍 Filters")
    roles = ["All"] + get_roles_list()
    selected_role = st.sidebar.selectbox("Filter by Role", roles, key="skills_role")
    
    where_clause = f" AND role = '{selected_role}'" if selected_role != "All" else ""
    
    # Top skills overall
    st.markdown("#### 🏆 Most In-Demand Skills")
    
    top_skills = fetch_data(f"""
        SELECT 
            skill_name,
            COUNT(*) as demand_count,
            COUNT(DISTINCT company) as companies_count,
            COUNT(DISTINCT role) as roles_count
        FROM skill_demand
        WHERE 1=1 {where_clause}
        GROUP BY skill_name
        ORDER BY demand_count DESC
        LIMIT 30
    """)
    
    if not top_skills.empty:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Unique Skills", len(top_skills))
        with col2:
            st.metric("Top Skill", top_skills['skill_name'].iloc[0])
        with col3:
            st.metric("Mentions", f"{safe_int(top_skills['demand_count'].iloc[0]):,}")
        
        # Visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            # Convert demand_count to numeric for bar chart
            top_skills_bar = top_skills.head(15).copy()
            top_skills_bar['demand_count'] = top_skills_bar['demand_count'].apply(safe_int)
            
            fig = px.bar(
                top_skills_bar,
                y='skill_name',
                x='demand_count',
                orientation='h',
                title='Top 15 Skills by Demand',
                labels={'demand_count': 'Number of Mentions', 'skill_name': 'Skill'},
                color='demand_count',
                color_continuous_scale='Viridis',
                text='demand_count'
            )
            fig.update_traces(textposition='outside')
            fig.update_layout(showlegend=False, height=600)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Convert to numeric for treemap
            top_skills_chart = top_skills.head(20).copy()
            top_skills_chart['demand_count'] = top_skills_chart['demand_count'].apply(safe_int)
            
            # Only plot if we have non-zero values
            if top_skills_chart['demand_count'].sum() > 0:
                fig = px.treemap(
                    top_skills_chart,
                    path=['skill_name'],
                    values='demand_count',
                    title='Skills Demand Treemap',
                    color='demand_count',
                    color_continuous_scale='RdYlGn'
                )
                fig.update_layout(height=600)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Not enough data for treemap visualization")
    
    st.markdown("---")
    
    # Skills by role
    st.markdown("#### 🎯 Skills Demand by Job Role")
    
    role_skills = fetch_data(f"""
        SELECT 
            role,
            skill_name,
            COUNT(*) as count
        FROM skill_demand
        WHERE 1=1 {where_clause}
        GROUP BY role, skill_name
        HAVING count >= 2
        ORDER BY role, count DESC
    """)
    
    if not role_skills.empty:
        # Convert count to numeric for plotting
        role_skills['count'] = role_skills['count'].apply(safe_int)
        
        # Only plot if we have non-zero values
        if role_skills['count'].sum() > 0:
            # Sunburst chart
            fig = px.sunburst(
                role_skills.head(100),
                path=['role', 'skill_name'],
                values='count',
                title='Skills Distribution by Role (Interactive)',
                color='count',
                color_continuous_scale='Blues'
            )
            fig.update_layout(height=700)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Not enough data for sunburst visualization")
        
        # Top skills per role table
        st.markdown("##### 📊 Top 3 Skills per Role")
        top_per_role = role_skills.groupby('role').head(3).reset_index(drop=True)
        st.dataframe(top_per_role, use_container_width=True, hide_index=True, height=400)
    
    st.markdown("---")
    
    # Skills correlation
    st.markdown("#### 🔗 Skills Co-occurrence Analysis")
    st.info("Skills that frequently appear together in job postings")
    
    # Get jobs with multiple skills
    skill_pairs = fetch_data(f"""
        SELECT 
            s1.skill_name as skill_1,
            s2.skill_name as skill_2,
            COUNT(*) as co_occurrence
        FROM skill_demand s1
        JOIN skill_demand s2 ON s1.job_id = s2.job_id AND s1.skill_name < s2.skill_name
        WHERE 1=1 {where_clause.replace('role', 's1.role')}
        GROUP BY s1.skill_name, s2.skill_name
        HAVING co_occurrence >= 3
        ORDER BY co_occurrence DESC
        LIMIT 20
    """)
    
    if not skill_pairs.empty:
        # Convert to numeric
        skill_pairs['co_occurrence'] = skill_pairs['co_occurrence'].apply(safe_int)
        
        fig = px.bar(
            skill_pairs,
            x='co_occurrence',
            y=[f"{row['skill_1']} + {row['skill_2']}" for _, row in skill_pairs.iterrows()],
            orientation='h',
            title='Top Skill Combinations',
            labels={'co_occurrence': 'Co-occurrence Count', 'y': 'Skill Pair'},
            color='co_occurrence',
            color_continuous_scale='Oranges'
        )
        fig.update_layout(showlegend=False, height=500)
        st.plotly_chart(fig, use_container_width=True)
        
        st.dataframe(skill_pairs, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # Skills by company
    st.markdown("#### 🏢 Skills Demand by Company")
    
    company_skills = fetch_data(f"""
        SELECT 
            company,
            skill_name,
            COUNT(*) as count
        FROM skill_demand
        WHERE 1=1 {where_clause}
        GROUP BY company, skill_name
        HAVING count >= 2
        ORDER BY company, count DESC
    """)
    
    if not company_skills.empty:
        # Convert count to numeric BEFORE pivot
        company_skills['count'] = company_skills['count'].apply(safe_int)
        
        # Heatmap data preparation
        heatmap_data = company_skills.pivot_table(
            index='skill_name',
            columns='company',
            values='count',
            fill_value=0
        )
        
        # Select top 15 skills and top 10 companies
        top_skills_list = company_skills.groupby('skill_name')['count'].sum().nlargest(15).index
        top_companies_list = company_skills.groupby('company')['count'].sum().nlargest(10).index
        
        heatmap_filtered = heatmap_data.loc[top_skills_list, top_companies_list]
        
        fig = px.imshow(
            heatmap_filtered,
            title='Skills Demand Heatmap (Top 15 Skills × Top 10 Companies)',
            labels=dict(x="Company", y="Skill", color="Demand"),
            color_continuous_scale='YlOrRd',
            aspect='auto'
        )
        fig.update_layout(height=600)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Skills growth trend
    st.markdown("#### 📈 Skills Demand Trend Over Time")
    
    skills_timeline = fetch_data(f"""
        SELECT 
            DATE_FORMAT(recorded_date, '%Y-%m-%d') as date,
            skill_name,
            COUNT(*) as daily_count
        FROM skill_demand
        WHERE recorded_date >= NOW() - INTERVAL 7 DAY {where_clause}
        GROUP BY date, skill_name
        HAVING daily_count >= 2
        ORDER BY date, daily_count DESC
    """)
    
    if not skills_timeline.empty:
        # Convert to numeric
        skills_timeline['daily_count'] = skills_timeline['daily_count'].apply(safe_int)
        
        # Get top 5 skills
        top_5_skills = skills_timeline.groupby('skill_name')['daily_count'].sum().nlargest(5).index
        timeline_filtered = skills_timeline[skills_timeline['skill_name'].isin(top_5_skills)]
        
        fig = px.line(
            timeline_filtered,
            x='date',
            y='daily_count',
            color='skill_name',
            title='Top 5 Skills Demand Timeline (Last 7 Days)',
            labels={'daily_count': 'Mentions per Day', 'date': 'Date', 'skill_name': 'Skill'},
            markers=True
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Detailed skills table
    st.markdown("#### 📋 Complete Skills Data")
    
    all_skills_data = fetch_data(f"""
        SELECT 
            skill_name,
            COUNT(*) as total_mentions,
            COUNT(DISTINCT company) as companies,
            COUNT(DISTINCT role) as roles,
            COUNT(DISTINCT job_id) as unique_jobs
        FROM skill_demand
        WHERE 1=1 {where_clause}
        GROUP BY skill_name
        ORDER BY total_mentions DESC
    """)
    
    if not all_skills_data.empty:
        st.dataframe(all_skills_data, use_container_width=True, hide_index=True, height=400)
        
        # Download button
        csv = all_skills_data.to_csv(index=False)
        st.download_button(
            label="📥 Download Skills Data as CSV",
            data=csv,
            file_name='skills_demand_analysis.csv',
            mime='text/csv'
        )