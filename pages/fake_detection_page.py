"""
Fake Job Detection Page
Displays fake job detection results and analytics
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from db_utils import fetch_data, safe_int, safe_float

def show():
    """Display fake job detection page"""
    st.title("🚨 Fake Job Detection")
    st.markdown("### AI-Powered Salary Anomaly Detection")
    
    # Fetch fake detection data
    query = """
        SELECT 
            fd.*,
            j.job_description,
            j.skills,
            j.location,
            j.posted_at
        FROM fake_detection fd
        JOIN jobs j ON fd.job_id = j.job_id
        ORDER BY fd.detected_at DESC
        LIMIT 500
    """
    
    try:
        df = fetch_data(query)
        
        if df.empty:
            st.warning("⚠️ No fake detection data available yet. Start the processor to analyze jobs!")
            return
        
        # Convert types
        df['confidence'] = df['confidence'].apply(safe_int)
        df['salary'] = df['salary'].apply(safe_float)
        df['is_fake'] = df['is_fake'].apply(safe_int)
        
        # Summary metrics
        st.markdown("#### 📊 Detection Summary")
        
        col1, col2, col3, col4 = st.columns(4)
        
        total_jobs = len(df)
        fake_count = len(df[df['label'] == 'FAKE'])
        suspicious_count = len(df[df['label'] == 'SUSPICIOUS'])
        legit_count = len(df[df['label'] == 'LEGITIMATE'])
        
        col1.metric(
            "🔴 Fake Jobs",
            f"{fake_count:,}",
            f"{(fake_count/total_jobs*100):.1f}%"
        )
        
        col2.metric(
            "🟡 Suspicious Jobs",
            f"{suspicious_count:,}",
            f"{(suspicious_count/total_jobs*100):.1f}%"
        )
        
        col3.metric(
            "🟢 Legitimate Jobs",
            f"{legit_count:,}",
            f"{(legit_count/total_jobs*100):.1f}%"
        )
        
        col4.metric(
            "📊 Total Analyzed",
            f"{total_jobs:,}"
        )
        
        st.markdown("---")
        
        # Distribution chart
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 📊 Detection Distribution")
            
            label_counts = df['label'].value_counts().reset_index()
            label_counts.columns = ['Label', 'Count']
            
            colors = {
                'FAKE': '#ff4444',
                'SUSPICIOUS': '#ffbb33',
                'LEGITIMATE': '#00C851'
            }
            
            fig = px.pie(
                label_counts,
                values='Count',
                names='Label',
                color='Label',
                color_discrete_map=colors,
                hole=0.4
            )
            
            fig.update_layout(height=350)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### 🎯 Confidence Distribution")
            
            fig = px.histogram(
                df,
                x='confidence',
                nbins=20,
                color='label',
                color_discrete_map=colors,
                labels={'confidence': 'Confidence %', 'count': 'Jobs'}
            )
            
            fig.update_layout(height=350, showlegend=True)
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Fake jobs by company
        st.markdown("#### 🏢 Fake/Suspicious Jobs by Company")
        
        fake_suspicious = df[df['label'].isin(['FAKE', 'SUSPICIOUS'])]
        
        if not fake_suspicious.empty:
            company_stats = fake_suspicious.groupby(['company', 'label']).size().reset_index(name='count')
            company_stats['count'] = company_stats['count'].apply(safe_int)
            
            if company_stats['count'].sum() > 0:
                fig = px.bar(
                    company_stats.nlargest(15, 'count'),
                    x='company',
                    y='count',
                    color='label',
                    color_discrete_map=colors,
                    labels={'count': 'Number of Jobs', 'company': 'Company'},
                    title='Top Companies with Fake/Suspicious Postings'
                )
                
                fig.update_layout(height=400, xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Salary deviation analysis
        st.markdown("#### 💰 Salary Deviation Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Salary comparison by label
            salary_by_label = df.groupby('label')['salary'].mean().reset_index()
            salary_by_label['salary'] = salary_by_label['salary'].apply(safe_float)
            
            fig = px.bar(
                salary_by_label,
                x='label',
                y='salary',
                color='label',
                color_discrete_map=colors,
                labels={'salary': 'Average Salary (LPA)', 'label': 'Detection Label'}
            )
            
            fig.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Role-wise fake detection
            role_fake = df[df['label'] == 'FAKE'].groupby('role').size().reset_index(name='count')
            role_fake['count'] = role_fake['count'].apply(safe_int)
            
            if not role_fake.empty and role_fake['count'].sum() > 0:
                fig = px.bar(
                    role_fake.nlargest(10, 'count'),
                    x='count',
                    y='role',
                    orientation='h',
                    color_discrete_sequence=['#ff4444'],
                    labels={'count': 'Fake Jobs', 'role': 'Role'}
                )
                
                fig.update_layout(height=350)
                st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Detailed fake job listings
        st.markdown("#### 🔴 Detected Fake Jobs (Latest 20)")
        
        fake_jobs = df[df['label'] == 'FAKE'].head(20)
        
        for idx, job in fake_jobs.iterrows():
            with st.expander(
                f"🔴 {job['company']} - {job['role']} | ₹{job['salary']:.1f}L | {job['confidence']}% confidence",
                expanded=False
            ):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**Company:** {job['company']}")
                    st.write(f"**Role:** {job['role']}")
                    st.write(f"**Location:** {job['location']}")
                
                with col2:
                    st.write(f"**Salary:** ₹{job['salary']:.1f}L")
                    st.write(f"**Expected:** {job['expected_range']}")
                    st.write(f"**Deviation:** {job['deviation']}")
                
                with col3:
                    st.write(f"**Label:** {job['label']}")
                    st.write(f"**Confidence:** {job['confidence']}%")
                    st.write(f"**Detected:** {job['detected_at']}")
                
                st.write(f"**🚨 Reason:** {job['reason']}")
        
        st.markdown("---")
        
        # Suspicious jobs
        st.markdown("#### 🟡 Suspicious Jobs (Latest 20)")
        
        suspicious_jobs = df[df['label'] == 'SUSPICIOUS'].head(20)
        
        for idx, job in suspicious_jobs.iterrows():
            with st.expander(
                f"🟡 {job['company']} - {job['role']} | ₹{job['salary']:.1f}L | {job['confidence']}% confidence",
                expanded=False
            ):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Company:** {job['company']}")
                    st.write(f"**Role:** {job['role']}")
                    st.write(f"**Salary:** ₹{job['salary']:.1f}L")
                
                with col2:
                    st.write(f"**Expected Range:** {job['expected_range']}")
                    st.write(f"**Deviation:** {job['deviation']}")
                    st.write(f"**Confidence:** {job['confidence']}%")
                
                st.write(f"**⚠️ Reason:** {job['reason']}")
        
        # Detection methodology
        with st.expander("ℹ️ How Fake Job Detection Works"):
            st.markdown("""
            **Salary Range Analysis Method:**
            
            Our AI detector analyzes salary anomalies to identify fake job postings:
            
            **1. Baseline Salary Ranges:**
            - Each role has an expected salary range based on market data
            - Example: Software Engineer = ₹8-25 LPA
            
            **2. Detection Thresholds:**
            - **FAKE (High):** Salary > 2x maximum normal (e.g., ₹50L+ for Software Engineer)
            - **SUSPICIOUS (High):** Salary > 1.5x maximum normal (e.g., ₹37L+ for Software Engineer)
            - **FAKE (Low):** Salary < 30% minimum normal (e.g., ₹2.4L- for Software Engineer)
            - **SUSPICIOUS (Low):** Salary < 50% minimum normal (e.g., ₹4L- for Software Engineer)
            - **LEGITIMATE:** Within normal range
            
            **3. Confidence Scoring:**
            - Extreme deviations = 90-95% confidence
            - Moderate deviations = 65-70% confidence
            - Normal range = 100% confidence (legitimate)
            
            **4. Why This Works:**
            - Fake job postings often promise unrealistic salaries to attract victims
            - Too-high salaries = scam jobs promising easy money
            - Too-low salaries = exploitation or data harvesting schemes
            
            **Limitations:**
            - Only analyzes salary; doesn't check company legitimacy or description spam
            - Some legitimate outliers (executive positions, startups) may be flagged
            - Regional salary variations not yet accounted for
            """)
    
    except Exception as e:
        st.error(f"❌ Error loading fake detection data: {e}")

if __name__ == "__main__":
    show()