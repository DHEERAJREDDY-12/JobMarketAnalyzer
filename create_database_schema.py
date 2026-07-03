"""
Database Schema Creator for Job Market Sentiment Analyzer
Creates all necessary MySQL tables for storing job data and analytics
"""

import pymysql
from config import MYSQL_CONFIG

def create_database_connection():
    """Create connection to MySQL server (without database)"""
    try:
        connection = pymysql.connect(
            host=MYSQL_CONFIG['host'],
            port=MYSQL_CONFIG['port'],
            user=MYSQL_CONFIG['user'],
            password=MYSQL_CONFIG['password']
        )
        print(f"✅ Connected to MySQL server at {MYSQL_CONFIG['host']}")
        return connection
    except Exception as e:
        print(f"❌ Error connecting to MySQL: {e}")
        return None

def create_database(connection):
    """Create database if it doesn't exist"""
    try:
        cursor = connection.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_CONFIG['database']}")
        print(f"✅ Database '{MYSQL_CONFIG['database']}' created/verified")
        cursor.close()
    except Exception as e:
        print(f"❌ Error creating database: {e}")

def get_db_connection():
    """Get connection to the job_market_db database"""
    try:
        connection = pymysql.connect(
            host=MYSQL_CONFIG['host'],
            port=MYSQL_CONFIG['port'],
            user=MYSQL_CONFIG['user'],
            password=MYSQL_CONFIG['password'],
            database=MYSQL_CONFIG['database']
        )
        print(f"✅ Connected to database '{MYSQL_CONFIG['database']}'")
        return connection
    except Exception as e:
        print(f"❌ Error connecting to database: {e}")
        return None

def create_tables(connection):
    """Create all necessary tables"""
    cursor = connection.cursor()
    
    # Table 1: Raw Job Postings
    print("\n📋 Creating table: jobs")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            job_id INT AUTO_INCREMENT PRIMARY KEY,
            company VARCHAR(100) NOT NULL,
            role VARCHAR(100) NOT NULL,
            location VARCHAR(100),
            salary DECIMAL(10, 2),
            job_description TEXT,
            skills TEXT,
            posted_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            source VARCHAR(50) DEFAULT 'mock_generator',
            INDEX idx_company (company),
            INDEX idx_role (role),
            INDEX idx_posted_date (posted_date)
        )
    """)
    print("✅ Table 'jobs' created")
    
    # Table 2: Sentiment Analysis Results
    print("\n📋 Creating table: sentiment_analysis")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sentiment_analysis (
            sentiment_id INT AUTO_INCREMENT PRIMARY KEY,
            job_id INT,
            company VARCHAR(100),
            role VARCHAR(100),
            sentiment_score DECIMAL(5, 3),
            sentiment_label VARCHAR(20),
            analyzed_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (job_id) REFERENCES jobs(job_id) ON DELETE CASCADE,
            INDEX idx_company_role (company, role),
            INDEX idx_sentiment_label (sentiment_label),
            INDEX idx_analyzed_date (analyzed_date)
        )
    """)
    print("✅ Table 'sentiment_analysis' created")
    
    # Table 3: Skill Demand Tracking
    print("\n📋 Creating table: skill_demand")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS skill_demand (
            skill_id INT AUTO_INCREMENT PRIMARY KEY,
            skill_name VARCHAR(50) NOT NULL,
            job_id INT,
            company VARCHAR(100),
            role VARCHAR(100),
            recorded_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (job_id) REFERENCES jobs(job_id) ON DELETE CASCADE,
            INDEX idx_skill_name (skill_name),
            INDEX idx_company_role (company, role),
            INDEX idx_recorded_date (recorded_date)
        )
    """)
    print("✅ Table 'skill_demand' created")
    
    # Table 4: Salary Trends
    print("\n📋 Creating table: salary_trends")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS salary_trends (
            trend_id INT AUTO_INCREMENT PRIMARY KEY,
            company VARCHAR(100) NOT NULL,
            role VARCHAR(100) NOT NULL,
            current_salary DECIMAL(10, 2),
            previous_salary DECIMAL(10, 2),
            salary_change_percent DECIMAL(5, 2),
            trend_label VARCHAR(20),
            recorded_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_company_role (company, role),
            INDEX idx_trend_label (trend_label),
            INDEX idx_recorded_date (recorded_date)
        )
    """)
    print("✅ Table 'salary_trends' created")
    
    # Table 5: Company-Role Overall Reviews
    print("\n📋 Creating table: company_reviews")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS company_reviews (
            review_id INT AUTO_INCREMENT PRIMARY KEY,
            company VARCHAR(100) NOT NULL,
            role VARCHAR(100) NOT NULL,
            sentiment_label VARCHAR(20),
            salary_trend VARCHAR(20),
            overall_review VARCHAR(50),
            review_description TEXT,
            total_jobs INT DEFAULT 0,
            avg_salary DECIMAL(10, 2),
            last_updated DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_company_role (company, role),
            INDEX idx_overall_review (overall_review),
            INDEX idx_last_updated (last_updated),
            UNIQUE KEY unique_company_role (company, role)
        )
    """)
    print("✅ Table 'company_reviews' created")
    
    # Table 6: Historical Salary Data (for trend calculation)
    print("\n📋 Creating table: historical_salaries")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historical_salaries (
            history_id INT AUTO_INCREMENT PRIMARY KEY,
            company VARCHAR(100) NOT NULL,
            role VARCHAR(100) NOT NULL,
            salary DECIMAL(10, 2),
            recorded_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_company_role (company, role),
            INDEX idx_recorded_date (recorded_date)
        )
    """)
    print("✅ Table 'historical_salaries' created")
    
    connection.commit()
    cursor.close()
    print("\n" + "="*60)
    print("✅ All tables created successfully!")
    print("="*60)

def verify_tables(connection):
    """Verify all tables were created"""
    cursor = connection.cursor()
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    
    print("\n📊 Tables in database:")
    for table in tables:
        print(f"   ✓ {table[0]}")
    
    cursor.close()

def insert_sample_historical_data(connection):
    """Insert sample historical salary data for trend calculations"""
    print("\n📥 Inserting sample historical salary data...")
    cursor = connection.cursor()
    
    sample_data = [
        ('TCS', 'Java Developer', 6.0),
        ('TCS', 'Python Developer', 6.5),
        ('Amazon', 'Data Analyst', 18.0),
        ('Amazon', 'Software Engineer', 22.0),
        ('Infosys', 'Java Developer', 5.5),
        ('Infosys', 'Python Developer', 6.0),
        ('Google', 'Machine Learning Engineer', 28.0),
        ('Google', 'Data Scientist', 30.0),
        ('Microsoft', 'Cloud Engineer', 24.0),
        ('Wipro', 'Frontend Developer', 5.0),
    ]
    
    for company, role, salary in sample_data:
        cursor.execute("""
            INSERT INTO historical_salaries (company, role, salary, recorded_date)
            VALUES (%s, %s, %s, DATE_SUB(NOW(), INTERVAL 30 DAY))
        """, (company, role, salary))
    
    connection.commit()
    cursor.close()
    print(f"✅ Inserted {len(sample_data)} historical salary records (30 days old)")

def main():
    """Main function to set up the database"""
    print("="*60)
    print("🚀 Job Market Sentiment Analyzer - Database Setup")
    print("="*60)
    
    # Step 1: Connect to MySQL server
    connection = create_database_connection()
    if not connection:
        return
    
    # Step 2: Create database
    create_database(connection)
    connection.close()
    
    # Step 3: Connect to the specific database
    db_connection = get_db_connection()
    if not db_connection:
        return
    
    # Step 4: Create all tables
    create_tables(db_connection)
    
    # Step 5: Verify tables
    verify_tables(db_connection)
    
    # Step 6: Insert sample historical data
    insert_sample_historical_data(db_connection)
    
    # Close connection
    db_connection.close()
    
    print("\n" + "="*60)
    print("✅ Database setup complete!")
    print("="*60)
    print("\n📌 Next steps:")
    print("   1. Run the Kafka producer to start generating data")
    print("   2. Run the Spark streaming processor")
    print("   3. Launch the Streamlit dashboard")
    print("="*60)

if __name__ == "__main__":
    main()