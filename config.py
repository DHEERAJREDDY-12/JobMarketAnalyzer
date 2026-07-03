"""
Configuration for Job Market Analyzer.

All sensitive values are read from environment variables so the project can be
shared publicly without exposing local credentials.
"""

import os


def _get_int(name, default):
    value = os.getenv(name)
    if value is None or value == "":
        return default
    return int(value)


def _get_list(name, default):
    value = os.getenv(name)
    if not value:
        return default
    return [item.strip() for item in value.split(",") if item.strip()]


MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": _get_int("MYSQL_PORT", 3306),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": os.getenv("MYSQL_DATABASE", "job_market_db"),
}

DATABASE_URL = (
    f"mysql+pymysql://{MYSQL_CONFIG['user']}:{MYSQL_CONFIG['password']}"
    f"@{MYSQL_CONFIG['host']}:{MYSQL_CONFIG['port']}/{MYSQL_CONFIG['database']}"
)

KAFKA_CONFIG = {
    "bootstrap_servers": _get_list("KAFKA_BOOTSTRAP_SERVERS", ["localhost:9092"]),
    "topic_name": os.getenv("KAFKA_TOPIC_NAME", "job-postings"),
    "group_id": os.getenv("KAFKA_GROUP_ID", "job-market-consumer-group"),
    "auto_offset_reset": os.getenv("KAFKA_AUTO_OFFSET_RESET", "latest"),
}

SPARK_CONFIG = {
    "app_name": os.getenv("SPARK_APP_NAME", "JobMarketSentimentAnalyzer"),
    "master": os.getenv("SPARK_MASTER", "local[*]"),
    "kafka_package": os.getenv(
        "SPARK_KAFKA_PACKAGE",
        "org.apache.spark:spark-sql-kafka-0-10_2.13:3.5.0",
    ),
}

DATA_GENERATION = {
    "interval_seconds": _get_int("DATA_INTERVAL_SECONDS", 30),
    "batch_size": _get_int("DATA_BATCH_SIZE", 5),
}

COMPANIES = [
    "TCS",
    "Infosys",
    "Wipro",
    "HCL",
    "Tech Mahindra",
    "Amazon",
    "Google",
    "Microsoft",
    "Meta",
    "Apple",
    "Flipkart",
    "Swiggy",
    "Zomato",
    "Paytm",
    "PhonePe",
    "Accenture",
    "Cognizant",
    "Capgemini",
    "IBM",
    "Oracle",
]

JOB_ROLES = [
    "Data Analyst",
    "Data Scientist",
    "Machine Learning Engineer",
    "Software Engineer",
    "Java Developer",
    "Python Developer",
    "Frontend Developer",
    "Backend Developer",
    "Full Stack Developer",
    "DevOps Engineer",
    "Cloud Engineer",
    "Database Administrator",
    "Business Analyst",
    "Product Manager",
    "QA Engineer",
]

LOCATIONS = [
    "Bangalore",
    "Hyderabad",
    "Pune",
    "Chennai",
    "Mumbai",
    "Delhi",
    "Noida",
    "Gurgaon",
    "Kolkata",
    "Remote",
]

SKILLS_POOL = [
    "Python",
    "Java",
    "JavaScript",
    "React",
    "Angular",
    "Node.js",
    "SQL",
    "MySQL",
    "PostgreSQL",
    "MongoDB",
    "Redis",
    "AWS",
    "Azure",
    "GCP",
    "Docker",
    "Kubernetes",
    "TensorFlow",
    "PyTorch",
    "Scikit-learn",
    "Pandas",
    "NumPy",
    "Git",
    "Jenkins",
    "CI/CD",
    "Agile",
    "Scrum",
    "REST API",
    "Microservices",
    "Machine Learning",
    "Deep Learning",
    "Data Visualization",
    "Tableau",
    "Power BI",
    "Excel",
]

SALARY_RANGES = {
    "Data Analyst": (4, 12),
    "Data Scientist": (8, 25),
    "Machine Learning Engineer": (10, 30),
    "Software Engineer": (5, 18),
    "Java Developer": (4, 15),
    "Python Developer": (5, 16),
    "Frontend Developer": (4, 14),
    "Backend Developer": (5, 17),
    "Full Stack Developer": (6, 20),
    "DevOps Engineer": (6, 22),
    "Cloud Engineer": (7, 24),
    "Database Administrator": (5, 15),
    "Business Analyst": (4, 12),
    "Product Manager": (10, 35),
    "QA Engineer": (3, 10),
}

POSITIVE_KEYWORDS = [
    "exciting opportunity",
    "competitive salary",
    "great benefits",
    "work-life balance",
    "innovative",
    "cutting-edge",
    "growth opportunity",
    "collaborative environment",
    "flexible hours",
    "amazing team",
    "employee-friendly",
    "career advancement",
    "learning opportunities",
]

NEUTRAL_KEYWORDS = [
    "looking for",
    "seeking candidates",
    "requires experience",
    "job opening",
    "position available",
    "immediate hiring",
    "apply now",
    "join our team",
    "responsibilities include",
]

NEGATIVE_KEYWORDS = [
    "high pressure",
    "tight deadlines",
    "overtime expected",
    "stressful environment",
    "limited growth",
    "contract position",
    "unpaid overtime",
    "no work-life balance",
    "high turnover",
]

DASHBOARD_CONFIG = {
    "title": "Real-Time Job Market Sentiment Analyzer",
    "refresh_interval": 10,
    "page_icon": "JMA",
    "layout": "wide",
}

ANALYSIS_CONFIG = {
    "sentiment_threshold": {
        "positive": 0.1,
        "negative": -0.1,
    },
    "salary_change_threshold": {
        "increase": 0.05,
        "decrease": -0.05,
    },
}

REVIEW_CATEGORIES = {
    "excellent": {"sentiment": "Positive", "trend": "Increasing"},
    "good": {"sentiment": "Positive", "trend": "Stable"},
    "improving": {"sentiment": "Neutral", "trend": "Increasing"},
    "average": {"sentiment": "Neutral", "trend": "Stable"},
    "caution": {"sentiment": "Positive", "trend": "Decreasing"},
    "risky": {"sentiment": "Neutral", "trend": "Decreasing"},
    "avoid": {"sentiment": "Negative", "trend": "Decreasing"},
}
