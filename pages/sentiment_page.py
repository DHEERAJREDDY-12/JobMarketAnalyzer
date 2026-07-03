"""
Sentiment Analysis Page
Detailed sentiment analysis and insights
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from db_utils import fetch_data, get_companies_list, get_roles_list, safe_int, safe_float

def show():
    """Display sentiment analysis page"""
    st.title("💼 Hiring Sentiment Analysis")
    st.markdown("### Analyze employer hiring sentiment across companies and roles")
    
    # Filters
    st.sidebar.markdown("### 🔍 Filters")
    companies = ["All"] + get_companies_list()
    roles = ["All"] + get_roles_list()
    
    selected_company = st.sidebar.selectbox("Filter by Company", companies)
    selected_role = st.sidebar.selectbox("Filter by Role", roles)
    
    # Build WHERE clause
    where_conditions = []
    if selected_company != "All":
        where_conditions.append(f"s.company = '{selected_company}'")
    if selected_role != "All":
        where_conditions.append(f"s.role = '{selected_role}'")
    
    where_clause = " AND " + " AND ".join(where_conditions) if where_conditions else ""
    
    # Overall sentiment distribution
    st.markdown("#### 📊 Overall Sentiment Distribution")
    
    sentiment_data = fetch_data(f"""
        SELECT 
            s.sentiment_label,
            COUNT(*) as count,
            AVG(s.sentiment_score) as avg_score
        FROM sentiment_analysis s
        WHERE 1=1 {where_clause}
        GROUP BY s.sentiment_label
    """)
    
    if not sentiment_data.empty:
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.pie(
                sentiment_data,
                values='count',
                names='sentiment_label',
                title='Sentiment Distribution',
                color='sentiment_label',
                color_discrete_map={
                    'Positive': '#2ca02c',
                    'Neutral': '#ff7f0e',
                    'Negative': '#d62728'
                },
                hole=0.4
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = go.Figure(data=[
                go.Bar(
                    x=sentiment_data['sentiment_label'],
                    y=sentiment_data['count'],
                    marker_color=['#2ca02c' if x=='Positive' else '#ff7f0e' if x=='Neutral' else '#d62728' 
                                 for x in sentiment_data['sentiment_label']],
                    text=sentiment_data['count'],
                    textposition='auto'
                )
            ])
            fig.update_layout(
                title='Sentiment Count',
                xaxis_title='Sentiment',
                yaxis_title='Number of Jobs',
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Sentiment by role
    st.markdown("#### 🎯 Sentiment Analysis by Job Role")
    
    role_sentiment = fetch_data(f"""
        SELECT 
            s.role,
            SUM(CASE WHEN s.sentiment_label = 'Positive' THEN 1 ELSE 0 END) as positive,
            SUM(CASE WHEN s.sentiment_label = 'Neutral' THEN 1 ELSE 0 END) as neutral,
            SUM(CASE WHEN s.sentiment_label = 'Negative' THEN 1 ELSE 0 END) as negative,
            COUNT(*) as total,
            AVG(s.sentiment_score) as avg_score
        FROM sentiment_analysis s
        WHERE 1=1 {where_clause}
        GROUP BY s.role
        HAVING total >= 3
        ORDER BY positive DESC
        LIMIT 15
    """)
    
    if not role_sentiment.empty:
        # Stacked bar chart
        fig = go.Figure(data=[
            go.Bar(name='Positive', x=role_sentiment['role'], y=role_sentiment['positive'], marker_color='#2ca02c'),
            go.Bar(name='Neutral', x=role_sentiment['role'], y=role_sentiment['neutral'], marker_color='#ff7f0e'),
            go.Bar(name='Negative', x=role_sentiment['role'], y=role_sentiment['negative'], marker_color='#d62728')
        ])
        fig.update_layout(
            barmode='stack',
            title='Sentiment Distribution by Role',
            xaxis_title='Job Role',
            yaxis_title='Number of Jobs',
            xaxis_tickangle=-45,
            height=500
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Positive percentage by role
        role_sentiment['positive_pct'] = role_sentiment.apply(
            lambda row: round((safe_int(row['positive']) / safe_int(row['total']) * 100), 1) if safe_int(row['total']) > 0 else 0,
            axis=1
        )
        
        fig = px.bar(
            role_sentiment.sort_values('positive_pct', ascending=True),
            x='positive_pct',
            y='role',
            orientation='h',
            title='Positive Sentiment Percentage by Role',
            labels={'positive_pct': 'Positive %', 'role': 'Job Role'},
            color='positive_pct',
            color_continuous_scale='RdYlGn',
            text='positive_pct'
        )
        fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Sentiment by company
    st.markdown("#### 🏢 Sentiment Analysis by Company")
    
    company_sentiment = fetch_data(f"""
        SELECT 
            s.company,
            SUM(CASE WHEN s.sentiment_label = 'Positive' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as positive_pct,
            COUNT(*) as total,
            AVG(s.sentiment_score) as avg_score
        FROM sentiment_analysis s
        WHERE 1=1 {where_clause}
        GROUP BY s.company
        HAVING total >= 3
        ORDER BY positive_pct DESC
        LIMIT 15
    """)
    
    if not company_sentiment.empty:
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.bar(
                company_sentiment,
                x='company',
                y='positive_pct',
                title='Positive Sentiment % by Company',
                labels={'positive_pct': 'Positive %', 'company': 'Company'},
                color='positive_pct',
                color_continuous_scale='Greens',
                text='positive_pct'
            )
            fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
            fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Convert to numeric for plotting
            company_sentiment['total'] = company_sentiment['total'].apply(safe_int)
            company_sentiment['avg_score'] = company_sentiment['avg_score'].apply(safe_float)
            company_sentiment['positive_pct'] = company_sentiment['positive_pct'].apply(safe_float)
            
            fig = px.scatter(
                company_sentiment,
                x='total',
                y='avg_score',
                size='total',
                color='positive_pct',
                hover_data=['company'],
                title='Sentiment Score vs Job Count',
                labels={'total': 'Number of Jobs', 'avg_score': 'Average Sentiment Score'},
                color_continuous_scale='RdYlGn'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Detailed sentiment data
    st.markdown("#### 📋 Detailed Sentiment Data")
    
    detailed_sentiment = fetch_data(f"""
        SELECT 
            s.company,
            s.role,
            s.sentiment_label,
            s.sentiment_score,
            DATE_FORMAT(s.analyzed_date, '%Y-%m-%d %H:%i') as analyzed_time
        FROM sentiment_analysis s
        WHERE 1=1 {where_clause}
        ORDER BY s.analyzed_date DESC
        LIMIT 100
    """)
    
    if not detailed_sentiment.empty:
        st.dataframe(detailed_sentiment, use_container_width=True, hide_index=True, height=400)
        
        # Download button
        csv = detailed_sentiment.to_csv(index=False)
        st.download_button(
            label="📥 Download Sentiment Data as CSV",
            data=csv,
            file_name='sentiment_analysis.csv',
            mime='text/csv'
        )
    else:
        st.info("No sentiment data available with current filters")