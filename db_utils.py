"""
Database Utility Module
Handles all database connections and queries
"""

import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text
from config import MYSQL_CONFIG

def get_engine():
    """Get SQLAlchemy engine"""
    try:
        url = (
            f"mysql+pymysql://{MYSQL_CONFIG['user']}:{MYSQL_CONFIG['password']}"
            f"@{MYSQL_CONFIG['host']}:{MYSQL_CONFIG['port']}/{MYSQL_CONFIG['database']}"
        )
        engine = create_engine(url)
        return engine
    except Exception as e:
        print(f"❌ Engine Error: {e}")
        return None

def fetch_data(query, params=None):
    """Execute SQL query and return DataFrame"""
    engine = get_engine()
    if engine:
        try:
            with engine.connect() as conn:
                df = pd.read_sql_query(text(query), conn, params=params)
            return df
        except Exception as e:
            print(f"❌ Query Error: {e}")
            return pd.DataFrame()
    return pd.DataFrame()

def execute_query(query, params=None):
    """Execute non-SELECT query"""
    engine = get_engine()
    if engine:
        try:
            with engine.connect() as conn:
                conn.execute(text(query), params or {})
                conn.commit()
            return True
        except Exception as e:
            print(f"❌ Execution Error: {e}")
            return False
    return False

def safe_int(value, default=0):
    """Safely convert value to integer"""
    try:
        if pd.isna(value):
            return default
        return int(value)
    except (ValueError, TypeError):
        return default

def safe_float(value, default=0.0):
    """Safely convert value to float"""
    try:
        if pd.isna(value):
            return default
        return float(value)
    except (ValueError, TypeError):
        return default

def get_summary_stats():
    """Get summary statistics for dashboard"""
    stats = {}

    # Total jobs
    total_jobs = fetch_data("SELECT COUNT(*) as count FROM jobs")
    stats['total_jobs'] = safe_int(total_jobs['count'].iloc[0] if not total_jobs.empty else 0)

    # Jobs in last hour
    recent_jobs = fetch_data("SELECT COUNT(*) as count FROM jobs WHERE posted_date >= NOW() - INTERVAL 1 HOUR")
    stats['recent_jobs'] = safe_int(recent_jobs['count'].iloc[0] if not recent_jobs.empty else 0)

    # Jobs in last 24 hours
    daily_jobs = fetch_data("SELECT COUNT(*) as count FROM jobs WHERE posted_date >= NOW() - INTERVAL 24 HOUR")
    stats['daily_jobs'] = safe_int(daily_jobs['count'].iloc[0] if not daily_jobs.empty else 0)

    # Unique companies
    companies = fetch_data("SELECT COUNT(DISTINCT company) as count FROM jobs")
    stats['companies'] = safe_int(companies['count'].iloc[0] if not companies.empty else 0)

    # Unique roles
    roles = fetch_data("SELECT COUNT(DISTINCT role) as count FROM jobs")
    stats['roles'] = safe_int(roles['count'].iloc[0] if not roles.empty else 0)

    # Average salary
    avg_salary = fetch_data("SELECT AVG(salary) as avg_sal FROM jobs")
    stats['avg_salary'] = round(safe_float(avg_salary['avg_sal'].iloc[0] if not avg_salary.empty else 0), 2)

    # Median salary
    count_query = fetch_data("SELECT COUNT(*) as cnt FROM jobs")
    job_count = safe_int(count_query['cnt'].iloc[0] if not count_query.empty else 0)
    if job_count > 0:
        offset_val = job_count // 2
        median_salary = fetch_data(f"SELECT salary FROM jobs ORDER BY salary LIMIT 1 OFFSET {offset_val}")
        stats['median_salary'] = round(safe_float(median_salary['salary'].iloc[0] if not median_salary.empty else 0), 2)
    else:
        stats['median_salary'] = 0.0

    # Positive sentiment percentage
    sentiment = fetch_data("""
        SELECT
            (SUM(CASE WHEN sentiment_label = 'Positive' THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) as positive_pct
        FROM sentiment_analysis
    """)
    stats['positive_pct'] = round(safe_float(sentiment['positive_pct'].iloc[0] if not sentiment.empty else 0), 1)

    # Top paying company
    top_company = fetch_data("""
        SELECT company, AVG(salary) as avg_sal
        FROM jobs
        GROUP BY company
        ORDER BY avg_sal DESC
        LIMIT 1
    """)
    if not top_company.empty:
        stats['top_company'] = str(top_company['company'].iloc[0])
        stats['top_company_salary'] = round(safe_float(top_company['avg_sal'].iloc[0]), 2)
    else:
        stats['top_company'] = "N/A"
        stats['top_company_salary'] = 0.0

    # Most in-demand skill
    top_skill = fetch_data("""
        SELECT skill_name, COUNT(*) as count
        FROM skill_demand
        GROUP BY skill_name
        ORDER BY count DESC
        LIMIT 1
    """)
    if not top_skill.empty:
        stats['top_skill'] = str(top_skill['skill_name'].iloc[0])
        stats['top_skill_count'] = safe_int(top_skill['count'].iloc[0])
    else:
        stats['top_skill'] = "N/A"
        stats['top_skill_count'] = 0

    return stats

def get_companies_list():
    """Get list of all companies"""
    companies = fetch_data("SELECT DISTINCT company FROM jobs ORDER BY company")
    return companies['company'].tolist() if not companies.empty else []

def get_roles_list():
    """Get list of all roles"""
    roles = fetch_data("SELECT DISTINCT role FROM jobs ORDER BY role")
    return roles['role'].tolist() if not roles.empty else []

def get_locations_list():
    """Get list of all locations"""
    locations = fetch_data("SELECT DISTINCT location FROM jobs ORDER BY location")
    return locations['location'].tolist() if not locations.empty else []


def execute_query(query, params=None):
    """Execute non-SELECT query"""
    conn = get_mysql_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            cursor.close()
            return True
        except Exception as e:
            st.error(f"❌ Execution Error: {e}")
            return False
    return False

def safe_int(value, default=0):
    """Safely convert value to integer"""
    try:
        if pd.isna(value):
            return default
        return int(value)
    except (ValueError, TypeError):
        return default

def safe_float(value, default=0.0):
    """Safely convert value to float"""
    try:
        if pd.isna(value):
            return default
        return float(value)
    except (ValueError, TypeError):
        return default

def get_summary_stats():
    """Get summary statistics for dashboard"""
    stats = {}
    
    # Total jobs
    total_jobs = fetch_data("SELECT COUNT(*) as count FROM jobs")
    stats['total_jobs'] = safe_int(total_jobs['count'].iloc[0] if not total_jobs.empty else 0)
    
    # Jobs in last hour
    recent_jobs = fetch_data("SELECT COUNT(*) as count FROM jobs WHERE posted_date >= NOW() - INTERVAL 1 HOUR")
    stats['recent_jobs'] = safe_int(recent_jobs['count'].iloc[0] if not recent_jobs.empty else 0)
    
    # Jobs in last 24 hours
    daily_jobs = fetch_data("SELECT COUNT(*) as count FROM jobs WHERE posted_date >= NOW() - INTERVAL 24 HOUR")
    stats['daily_jobs'] = safe_int(daily_jobs['count'].iloc[0] if not daily_jobs.empty else 0)
    
    # Unique companies
    companies = fetch_data("SELECT COUNT(DISTINCT company) as count FROM jobs")
    stats['companies'] = safe_int(companies['count'].iloc[0] if not companies.empty else 0)
    
    # Unique roles
    roles = fetch_data("SELECT COUNT(DISTINCT role) as count FROM jobs")
    stats['roles'] = safe_int(roles['count'].iloc[0] if not roles.empty else 0)
    
    # Average salary
    avg_salary = fetch_data("SELECT AVG(salary) as avg_sal FROM jobs")
    stats['avg_salary'] = round(safe_float(avg_salary['avg_sal'].iloc[0] if not avg_salary.empty else 0), 2)
    
    # Median salary (MariaDB compatible)
    count_query = fetch_data("SELECT COUNT(*) as cnt FROM jobs")
    job_count = safe_int(count_query['cnt'].iloc[0] if not count_query.empty else 0)
    
    if job_count > 0:
        offset_val = job_count // 2
        median_salary = fetch_data(f"SELECT salary FROM jobs ORDER BY salary LIMIT 1 OFFSET {offset_val}")
        stats['median_salary'] = round(safe_float(median_salary['salary'].iloc[0] if not median_salary.empty else 0), 2)
    else:
        stats['median_salary'] = 0.0
    
    # Positive sentiment percentage
    sentiment = fetch_data("""
        SELECT 
            (SUM(CASE WHEN sentiment_label = 'Positive' THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) as positive_pct
        FROM sentiment_analysis
    """)
    stats['positive_pct'] = round(safe_float(sentiment['positive_pct'].iloc[0] if not sentiment.empty else 0), 1)
    
    # Top paying company
    top_company = fetch_data("""
        SELECT company, AVG(salary) as avg_sal 
        FROM jobs 
        GROUP BY company 
        ORDER BY avg_sal DESC 
        LIMIT 1
    """)
    if not top_company.empty:
        stats['top_company'] = str(top_company['company'].iloc[0])
        stats['top_company_salary'] = round(safe_float(top_company['avg_sal'].iloc[0]), 2)
    else:
        stats['top_company'] = "N/A"
        stats['top_company_salary'] = 0.0
    
    # Most in-demand skill
    top_skill = fetch_data("""
        SELECT skill_name, COUNT(*) as count 
        FROM skill_demand 
        GROUP BY skill_name 
        ORDER BY count DESC 
        LIMIT 1
    """)
    if not top_skill.empty:
        stats['top_skill'] = str(top_skill['skill_name'].iloc[0])
        stats['top_skill_count'] = safe_int(top_skill['count'].iloc[0])
    else:
        stats['top_skill'] = "N/A"
        stats['top_skill_count'] = 0
    
    return stats

def get_companies_list():
    """Get list of all companies"""
    companies = fetch_data("SELECT DISTINCT company FROM jobs ORDER BY company")
    return companies['company'].tolist() if not companies.empty else []

def get_roles_list():
    """Get list of all roles"""
    roles = fetch_data("SELECT DISTINCT role FROM jobs ORDER BY role")
    return roles['role'].tolist() if not roles.empty else []

def get_locations_list():
    """Get list of all locations"""
    locations = fetch_data("SELECT DISTINCT location FROM jobs ORDER BY location")
    return locations['location'].tolist() if not locations.empty else []