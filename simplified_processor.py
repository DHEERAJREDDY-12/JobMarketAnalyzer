"""
Simplified Python Processor
Processes job data with sentiment analysis, skills extraction, and fake job detection
"""

import json
import pymysql
from kafka import KafkaConsumer
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import re
from config import KAFKA_CONFIG, MYSQL_CONFIG
from fake_detector import detect_fake_job

# Initialize sentiment analyzer
sentiment_analyzer = SentimentIntensityAnalyzer()

def get_db_connection():
    """Get MySQL connection"""
    return pymysql.connect(**MYSQL_CONFIG)

def analyze_sentiment(text):
    """Analyze sentiment using VADER"""
    scores = sentiment_analyzer.polarity_scores(text)
    compound = scores['compound']
    
    if compound >= 0.05:
        label = 'Positive'
    elif compound <= -0.05:
        label = 'Negative'
    else:
        label = 'Neutral'
    
    return compound, label

def extract_skills(skills_text, description):
    """Extract skills from text"""
    all_text = f"{skills_text} {description}".lower()
    
    # Common tech skills to look for
    skill_patterns = [
        'python', 'java', 'javascript', 'react', 'node', 'aws', 'azure',
        'docker', 'kubernetes', 'sql', 'mongodb', 'postgresql', 'redis',
        'machine learning', 'tensorflow', 'django', 'flask', 'spring'
    ]
    
    found_skills = []
    for skill in skill_patterns:
        if skill in all_text:
            found_skills.append(skill.title())
    
    return found_skills

def calculate_salary_trend(conn, company, role, current_salary):
    """Calculate salary trend"""
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("""
        SELECT AVG(salary) as avg_sal 
        FROM jobs 
        WHERE company = %s AND role = %s
    """, (company, role))
    
    result = cursor.fetchone()
    cursor.close()
    
    if result and result['avg_sal']:
        previous_salary = float(result['avg_sal'])
        change = ((current_salary - previous_salary) / previous_salary) * 100
        
        if change > 5:
            trend = 'Increasing'
        elif change < -5:
            trend = 'Decreasing'
        else:
            trend = 'Stable'
        
        return previous_salary, change, trend
    
    return current_salary, 0, 'Stable'

def save_to_database(job_data):
    """Save job and analytics to database"""
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    
    try:
        # Insert job
        cursor.execute("""
            INSERT INTO jobs (company, role, location, salary, job_description, skills, source)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            job_data['company'],
            job_data['role'],
            job_data['location'],
            job_data['salary'],
            job_data['description'],
            job_data['skills'],
            job_data['source']
        ))
        
        job_id = cursor.lastrowid
        
        # Sentiment analysis
        sentiment_score, sentiment_label = analyze_sentiment(job_data['description'])
        cursor.execute("""
            INSERT INTO sentiment_analysis (job_id, company, role, sentiment_score, sentiment_label)
            VALUES (%s, %s, %s, %s, %s)
        """, (job_id, job_data['company'], job_data['role'], sentiment_score, sentiment_label))
        
        # Skills extraction
        skills = extract_skills(job_data['skills'], job_data['description'])
        for skill in skills:
            cursor.execute("""
                INSERT INTO skill_demand (job_id, company, role, skill_name)
                VALUES (%s, %s, %s, %s)
            """, (job_id, job_data['company'], job_data['role'], skill))
        
        # Salary trends
        prev_salary, change, trend = calculate_salary_trend(
            conn, job_data['company'], job_data['role'], job_data['salary']
        )
        cursor.execute("""
            INSERT INTO salary_trends (company, role, current_salary, previous_salary, 
                                      salary_change_percent, trend_label)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (job_data['company'], job_data['role'], job_data['salary'], 
              prev_salary, change, trend))
        
        # Company reviews
        cursor.execute("""
            INSERT INTO company_reviews (company, role, sentiment_label, salary_trend, 
                                        total_jobs, avg_salary, review_description)
            VALUES (%s, %s, %s, %s, 1, %s, %s)
            ON DUPLICATE KEY UPDATE
                total_jobs = total_jobs + 1,
                avg_salary = (avg_salary * total_jobs + %s) / (total_jobs + 1),
                last_updated = CURRENT_TIMESTAMP
        """, (
            job_data['company'], job_data['role'], sentiment_label, trend,
            job_data['salary'], 
            f"Latest: {sentiment_label} sentiment, {trend} salary trend",
            job_data['salary']
        ))
        
        # Fake job detection
        fake_result = detect_fake_job(
            job_data['company'],
            job_data['role'],
            job_data['salary'],
            job_data['description']
        )
        
        cursor.execute("""
            INSERT INTO fake_detection (job_id, company, role, salary, is_fake, 
                                       confidence, label, reason, expected_range, deviation)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            job_id,
            job_data['company'],
            job_data['role'],
            job_data['salary'],
            1 if fake_result['is_fake'] else 0,
            fake_result['confidence'],
            fake_result['label'],
            fake_result['reason'],
            fake_result['expected_range'],
            fake_result['deviation']
        ))
        
        conn.commit()
        
        # Print status with fake detection
        fake_emoji = "🔴" if fake_result['label'] == "FAKE" else "🟡" if fake_result['label'] == "SUSPICIOUS" else "🟢"
        print(f"✅ Processed: {job_data['company']} - {job_data['role']} - ₹{job_data['salary']}L | "
              f"Sentiment: {sentiment_label} | {fake_emoji} {fake_result['label']}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def main():
    """Main processor loop"""
    print("🚀 Real-Time Job Processor Started")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    print("Features:")
    print("  ✅ Sentiment Analysis (VADER)")
    print("  ✅ Skills Extraction")
    print("  ✅ Salary Trend Tracking")
    print("  ✅ Fake Job Detection")
    print("=" * 60)
    
    # Test MySQL connection
    try:
        conn = get_db_connection()
        conn.close()
        print("✅ MySQL connection successful")
    except Exception as e:
        print(f"❌ MySQL connection error: {e}")
        return
    
    # Connect to Kafka
    try:
        consumer = KafkaConsumer(
            KAFKA_CONFIG['topic_name'],
            bootstrap_servers=KAFKA_CONFIG['bootstrap_servers'],
            value_deserializer=lambda m: json.loads(m.decode('utf-8')),
            auto_offset_reset='latest',
            group_id='job-processor-group'
        )
        print(f"✅ Connected to Kafka topic: {KAFKA_CONFIG['topic_name']}")
        print("⏳ Waiting for messages...")
        print("=" * 60)
    except Exception as e:
        print(f"❌ Kafka connection error: {e}")
        return
    
    # Process messages
    for message in consumer:
        job_data = message.value
        save_to_database(job_data)

if __name__ == "__main__":
    main()