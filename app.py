"""
Main Dashboard - Job Market Sentiment Analyzer
Professional multi-page enterprise dashboard
"""
from pages import (
    overview_page,
    sentiment_page,
    salary_page,
    skills_page,
    reviews_page,
    live_page,
    fake_detection_page,
    top_companies_page
)
import streamlit as st

# Page configuration - MUST BE FIRST
st.set_page_config(
    page_title="Job Market Analyzer Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)



from db_utils import get_summary_stats

# Custom CSS for professional styling
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    
    /* Global styling */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Header styling */
    .main-header {
        font-size: 48px;
        font-weight: 700;
        background: linear-gradient(90deg, #1f77b4 0%, #ff7f0e 50%, #2ca02c 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 20px 0 10px 0;
        margin-bottom: 10px;
    }
    
    .sub-header {
        font-size: 16px;
        color: #666;
        text-align: center;
        margin-bottom: 30px;
        font-weight: 400;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: #f8f9fa;
    }
    
    /* Metric cards */
    [data-testid="stMetricValue"] {
        font-size: 28px;
        font-weight: 700;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Button styling */
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3em;
        background: linear-gradient(90deg, #1f77b4, #145a8c);
        color: white;
        font-weight: 600;
        border: none;
        transition: all 0.3s;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(31, 119, 180, 0.4);
    }
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background-color: #f0f2f6;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #1f77b4, #145a8c);
        color: white;
    }
    
    /* Dataframe styling */
    .dataframe {
        font-size: 14px;
    }
    
    /* Info boxes */
    .stAlert {
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application"""
    
    # Header
    st.markdown('<p class="main-header">📊 Job Market Sentiment Analyzer</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Enterprise-Grade Real-Time Analytics Dashboard | Powered by Kafka • MySQL • Python • Streamlit</p>', unsafe_allow_html=True)
    
    # Sidebar Navigation
    st.sidebar.title("🧭 Navigation")
    st.sidebar.markdown("---")
    
    # Page selection
    page = st.sidebar.radio(
    "Select Dashboard Page",
    [
        "🏠 Overview",
        "🏆 Top Companies Hiring",
        "🚨 Fake Job Detection",
        "💼 Sentiment Analysis",
        "💰 Salary Trends",
        "🛠️ Skills Demand",
        "⭐ Company Reviews",
        "📈 Live Analytics"
    ],
    label_visibility="visible"
)
    
    st.sidebar.markdown("---")
    
    # Quick stats in sidebar
    st.sidebar.markdown("### 📊 Quick Stats")
    
    try:
        stats = get_summary_stats()
        st.sidebar.metric("Total Jobs", f"{stats['total_jobs']:,}")
        st.sidebar.metric("Companies", stats['companies'])
        st.sidebar.metric("Avg Salary", f"₹{stats['avg_salary']:.1f}L")
        st.sidebar.metric("Positive %", f"{stats['positive_pct']}%")
    except:
        st.sidebar.info("Loading stats...")
    
    st.sidebar.markdown("---")
    
    # Quick actions
    st.sidebar.markdown("### ⚡ Quick Actions")
    
    if st.sidebar.button("🔄 Refresh All Data"):
        st.cache_resource.clear()
        st.success("✅ Data cache cleared!")
        st.rerun()
    
    if st.sidebar.button("📥 Export Current View"):
        st.info("Export functionality will be available in selected pages")
    
    st.sidebar.markdown("---")
    
    # System info
    st.sidebar.markdown("### ℹ️ System Information")
    st.sidebar.info("""
    **Technology Stack:**
    - 🔵 Apache Kafka (Streaming)
    - 🟢 Apache ZooKeeper
    - 🔴 MySQL Database
    - 🟡 Python Analytics
    - 🟣 Streamlit Dashboard
    
    **Features:**
    - Real-time data processing
    - Sentiment analysis
    - Salary trend tracking
    - Skills extraction
    - Company reviews
    
    **Version:** 2.0 Enterprise
    """)
    if page == "🏠 Overview":
        overview_page.show()
    elif page == "🏆 Top Companies Hiring":
        top_companies_page.show()
    elif page == "🚨 Fake Job Detection":
        fake_detection_page.show()
    
    elif page == "💼 Sentiment Analysis":
        sentiment_page.show()
    elif page == "💰 Salary Trends":
        salary_page.show()
    elif page == "🛠️ Skills Demand":
        skills_page.show()
    elif page == "⭐ Company Reviews":
        reviews_page.show()
    elif page == "📈 Live Analytics":
        live_page.show()
    
    st.sidebar.markdown("---")
    
    # Footer in sidebar
    st.sidebar.markdown("""
    <div style='text-align: center; padding: 20px; font-size: 12px; color: #666;'>
        <p><strong>Job Market Analyzer</strong></p>
        <p>© 2026 | All Rights Reserved</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Main content area
    st.markdown("---")
    
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #888; padding: 20px; font-size: 14px;'>
        <p><strong>📊 Real-Time Job Market Intelligence Platform</strong></p>
        <p>Analyzing hiring trends • Tracking salaries • Extracting insights • Empowering decisions</p>
        <p style='font-size: 12px; margin-top: 10px;'>
            Built with ❤️ using Apache Kafka, ZooKeeper, MySQL, Python, and Streamlit
        </p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
