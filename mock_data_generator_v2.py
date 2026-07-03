"""
Enhanced Mock Data Generator for Job Market Analyzer
Generates both legitimate and fake job postings
"""

import random
from datetime import datetime, timedelta

# Legitimate companies
COMPANIES = [
    'Google', 'Microsoft', 'Amazon', 'Apple', 'Meta', 'Netflix', 'Tesla',
    'TCS', 'Infosys', 'Wipro', 'HCL', 'Cognizant', 'Accenture',
    'Flipkart', 'Swiggy', 'Zomato', 'Paytm', 'PhonePe'
]

# Fake companies
FAKE_COMPANIES = [
    'Best Jobs Pvt Ltd', 'Top Salary Solutions', 'Easy Money Inc',
    'Quick Hire Consultancy', 'Dream Job Services', 'Fast Cash Ltd',
    'Super Jobs Corp', 'Premium Careers Pvt Ltd', 'Global Opportunities Ltd'
]

ROLES = [
    'Software Engineer', 'Data Scientist', 'Backend Developer',
    'Frontend Developer', 'Full Stack Developer', 'DevOps Engineer',
    'Machine Learning Engineer', 'Cloud Engineer', 'Python Developer',
    'Java Developer', 'React Developer', 'Node.js Developer'
]

LOCATIONS = [
    'Bangalore', 'Hyderabad', 'Pune', 'Mumbai', 'Delhi', 'Chennai',
    'Kolkata', 'Gurgaon', 'Noida', 'Remote'
]

SKILLS = [
    'Python', 'Java', 'JavaScript', 'React', 'Node.js', 'AWS', 'Azure',
    'Docker', 'Kubernetes', 'SQL', 'MongoDB', 'PostgreSQL', 'Redis',
    'Machine Learning', 'TensorFlow', 'PyTorch', 'Django', 'Flask',
    'Spring Boot', 'Angular', 'Vue.js', 'TypeScript', 'Go', 'Rust',
    'CI/CD', 'Git', 'Linux', 'Microservices', 'REST API', 'GraphQL',
    'Kafka', 'RabbitMQ', 'Elasticsearch', 'Jenkins', 'Terraform',
    'Ansible', 'Prometheus', 'Grafana', 'Selenium', 'pytest',
    'JUnit', 'Spark', 'Hadoop', 'Airflow', 'Pandas', 'NumPy',
    'Scikit-learn', 'NLP', 'Computer Vision', 'Deep Learning'
]

SALARY_RANGES = {
    'Software Engineer': (8, 25),
    'Data Scientist': (10, 35),
    'Backend Developer': (8, 24),
    'Frontend Developer': (7, 22),
    'Full Stack Developer': (10, 28),
    'DevOps Engineer': (12, 30),
    'Machine Learning Engineer': (12, 38),
    'Cloud Engineer': (10, 32),
    'Python Developer': (8, 26),
    'Java Developer': (8, 25),
    'React Developer': (7, 23),
    'Node.js Developer': (8, 24)
}

POSITIVE_DESCRIPTIONS = [
    "We are hiring! Join our amazing team and work on cutting-edge technology.",
    "Great opportunity to work with talented engineers on innovative solutions.",
    "Excellent work-life balance and career growth opportunities.",
    "Join our dynamic team and build scalable systems.",
]

NEUTRAL_DESCRIPTIONS = [
    "We are looking for candidates to work on development tasks.",
    "You will maintain systems and implement features.",
    "Work with team on assigned projects.",
]

NEGATIVE_DESCRIPTIONS = [
    "Long working hours expected with high pressure.",
    "Tight deadlines and demanding environment.",
    "Minimal support and high workload role.",
]

FAKE_DESCRIPTIONS = [
    "APPLY NOW!!! URGENT HIRING!!! GUARANTEED HIGH SALARY!!!",
    "$$$ EARN BIG MONEY $$$ NO EXPERIENCE REQUIRED!!!",
    "WORK FROM HOME!!! EASY MONEY!!! APPLY TODAY!!!",
    "LIMITED TIME OFFER!!! INSTANT SALARY!!!",
]


def generate_legitimate_job():
    company = random.choice(COMPANIES)
    role = random.choice(ROLES)
    location = random.choice(LOCATIONS)

    salary_range = SALARY_RANGES.get(role, (8, 25))
    salary = round(random.uniform(*salary_range), 2)

    sentiment = random.random()
    if sentiment < 0.6:
        description = random.choice(POSITIVE_DESCRIPTIONS)
    elif sentiment < 0.85:
        description = random.choice(NEUTRAL_DESCRIPTIONS)
    else:
        description = random.choice(NEGATIVE_DESCRIPTIONS)

    skills = ', '.join(random.sample(SKILLS, random.randint(3, 6)))

    posted_date = (datetime.now() - timedelta(days=random.randint(0, 30))).strftime('%Y-%m-%d')

    return {
        'company': company,
        'role': role,
        'location': location,
        'salary': salary,
        'description': description,
        'skills': skills,
        'source': 'LinkedIn',
        'posted_date': posted_date,
        'is_fake': False
    }


def generate_fake_job():
    company = random.choice(FAKE_COMPANIES)
    role = random.choice(ROLES)
    location = random.choice(LOCATIONS)

    salary_range = SALARY_RANGES.get(role, (8, 25))
    fake_type = random.choice(['too_high', 'too_low'])

    if fake_type == 'too_high':
        salary = round(random.uniform(salary_range[1] * 2, salary_range[1] * 3), 2)
    else:
        salary = round(random.uniform(salary_range[0] * 0.2, salary_range[0] * 0.4), 2)

    description = random.choice(FAKE_DESCRIPTIONS)
    skills = ', '.join(random.sample(SKILLS, random.randint(10, 15)))

    posted_date = (datetime.now() - timedelta(days=random.randint(0, 7))).strftime('%Y-%m-%d')

    return {
        'company': company,
        'role': role,
        'location': location,
        'salary': salary,
        'description': description,
        'skills': skills,
        'source': 'Unknown',
        'posted_date': posted_date,
        'is_fake': True
    }


def generate_job():
    if random.random() < 0.85:
        return generate_legitimate_job()
    else:
        return generate_fake_job()