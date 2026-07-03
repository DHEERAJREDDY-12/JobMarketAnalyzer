"""
Fake Job Detection Module
Uses salary range analysis to detect fake job postings
"""

# Realistic salary ranges by role (min, max in LPA)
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

def detect_fake_job(company, role, salary, description=''):
    """
    Detect if a job is fake based on salary anomalies
    
    Returns: {
        'is_fake': bool,
        'confidence': int (0-100),
        'reason': str,
        'label': str (LEGITIMATE/SUSPICIOUS/FAKE)
    }
    """
    
    # Get expected salary range for role
    salary_range = SALARY_RANGES.get(role, (8, 25))  # Default range
    min_salary = salary_range[0]
    max_salary = salary_range[1]
    
    # Calculate thresholds
    extremely_high = max_salary * 2  # 2x above max
    very_high = max_salary * 1.5     # 1.5x above max
    very_low = min_salary * 0.5      # 50% below min
    extremely_low = min_salary * 0.3 # 30% below min
    
    # Check salary against thresholds
    if salary >= extremely_high:
        return {
            'is_fake': True,
            'confidence': 95,
            'reason': f'Salary ₹{salary}L is {salary/max_salary:.1f}x higher than normal range (₹{min_salary}-{max_salary}L)',
            'label': 'FAKE',
            'expected_range': f'₹{min_salary}-{max_salary}L',
            'deviation': f'+{((salary - max_salary) / max_salary * 100):.0f}%'
        }
    
    elif salary >= very_high:
        return {
            'is_fake': False,
            'confidence': 70,
            'reason': f'Salary ₹{salary}L is suspiciously high for {role} (normal: ₹{min_salary}-{max_salary}L)',
            'label': 'SUSPICIOUS',
            'expected_range': f'₹{min_salary}-{max_salary}L',
            'deviation': f'+{((salary - max_salary) / max_salary * 100):.0f}%'
        }
    
    elif salary <= extremely_low:
        return {
            'is_fake': True,
            'confidence': 90,
            'reason': f'Salary ₹{salary}L is extremely low for {role} (normal: ₹{min_salary}-{max_salary}L)',
            'label': 'FAKE',
            'expected_range': f'₹{min_salary}-{max_salary}L',
            'deviation': f'-{((min_salary - salary) / min_salary * 100):.0f}%'
        }
    
    elif salary <= very_low:
        return {
            'is_fake': False,
            'confidence': 65,
            'reason': f'Salary ₹{salary}L is suspiciously low for {role} (normal: ₹{min_salary}-{max_salary}L)',
            'label': 'SUSPICIOUS',
            'expected_range': f'₹{min_salary}-{max_salary}L',
            'deviation': f'-{((min_salary - salary) / min_salary * 100):.0f}%'
        }
    
    else:
        # Legitimate salary range
        return {
            'is_fake': False,
            'confidence': 100,
            'reason': f'Salary ₹{salary}L is within normal range for {role}',
            'label': 'LEGITIMATE',
            'expected_range': f'₹{min_salary}-{max_salary}L',
            'deviation': '0%'
        }

def get_fake_job_stats(jobs_list):
    """
    Analyze a list of jobs and return statistics
    
    jobs_list: List of dicts with keys: company, role, salary
    """
    total = len(jobs_list)
    fake_count = 0
    suspicious_count = 0
    legitimate_count = 0
    
    for job in jobs_list:
        result = detect_fake_job(job['company'], job['role'], job['salary'])
        
        if result['label'] == 'FAKE':
            fake_count += 1
        elif result['label'] == 'SUSPICIOUS':
            suspicious_count += 1
        else:
            legitimate_count += 1
    
    return {
        'total_jobs': total,
        'fake_jobs': fake_count,
        'suspicious_jobs': suspicious_count,
        'legitimate_jobs': legitimate_count,
        'fake_percentage': round((fake_count / total) * 100, 1) if total > 0 else 0,
        'suspicious_percentage': round((suspicious_count / total) * 100, 1) if total > 0 else 0,
        'legitimate_percentage': round((legitimate_count / total) * 100, 1) if total > 0 else 0
    }

if __name__ == "__main__":
    # Test cases
    test_jobs = [
        {'company': 'Google', 'role': 'Software Engineer', 'salary': 15.5},  # Normal
        {'company': 'Fake Inc', 'role': 'Software Engineer', 'salary': 60.0},  # Too high
        {'company': 'Scam Ltd', 'role': 'Data Scientist', 'salary': 3.0},  # Too low
        {'company': 'Microsoft', 'role': 'DevOps Engineer', 'salary': 28.0},  # Normal
        {'company': 'Suspicious Co', 'role': 'Frontend Developer', 'salary': 35.0},  # High
    ]
    
    print("=== FAKE JOB DETECTION TESTS ===\n")
    
    for job in test_jobs:
        result = detect_fake_job(job['company'], job['role'], job['salary'])
        print(f"Company: {job['company']}")
        print(f"Role: {job['role']}")
        print(f"Salary: ₹{job['salary']}L")
        print(f"Label: {result['label']} ({result['confidence']}% confidence)")
        print(f"Reason: {result['reason']}")
        print(f"Expected Range: {result['expected_range']}")
        print(f"Deviation: {result['deviation']}")
        print("-" * 60)
    
    # Overall stats
    print("\n=== OVERALL STATISTICS ===")
    stats = get_fake_job_stats(test_jobs)
    for key, value in stats.items():
        print(f"{key}: {value}")