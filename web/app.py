"""
Flask Web Frontend for Resume-Job Matching System
Provides a simple interface to upload resumes and view matching statistics.
"""

import os
import sys
import json
from flask import Flask, request, render_template, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename
from dataclasses import dataclass
from typing import List, Dict, Any

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from src.resume_ingestion import ResumeIngestion
from src.resume_parser import ResumeParser
from src.feature_normalizer import FeatureNormalizer

# Simplified Jobs Database - stored directly in code
JOBS_DATABASE = [
    {
        "id": 1,
        "title": "Senior Software Engineer",
        "company": "TechCorp",
        "required_experience_years": 5,
        "required_education_level": 2,  # Bachelor's
        "required_skills": [
            "python", "javascript", "aws", "machine learning", "tensorflow",
            "rest api", "node.js", "database optimization", "team leadership"
        ],
        "soft_skills": ["leadership", "collaboration", "problem solving"],
        "domain": ["web_development", "machine_learning", "cloud"]
    },
    {
        "id": 2,
        "title": "Full-Stack Developer",
        "company": "StartupTech",
        "required_experience_years": 3,
        "required_education_level": 2,  # Bachelor's
        "required_skills": [
            "javascript", "react", "node.js", "rest api", "ci/cd",
            "docker", "python", "django", "database"
        ],
        "soft_skills": ["adaptability", "collaboration", "time management"],
        "domain": ["web_development", "full_stack"]
    },
    {
        "id": 3,
        "title": "Data Scientist",
        "company": "DataCorp",
        "required_experience_years": 4,
        "required_education_level": 3,  # Master's
        "required_skills": [
            "python", "machine learning", "data analysis", "tensorflow",
            "pandas", "numpy", "statistics", "sql", "visualization"
        ],
        "soft_skills": ["analytical thinking", "communication", "curiosity"],
        "domain": ["data_science", "machine_learning", "analytics"]
    },
    {
        "id": 4,
        "title": "DevOps Engineer",
        "company": "CloudTech",
        "required_experience_years": 4,
        "required_education_level": 2,  # Bachelor's
        "required_skills": [
            "aws", "docker", "kubernetes", "jenkins", "ci/cd",
            "python", "bash", "monitoring", "automation"
        ],
        "soft_skills": ["problem solving", "reliability", "automation mindset"],
        "domain": ["devops", "cloud", "automation"]
    },
    {
        "id": 5,
        "title": "Frontend Developer",
        "company": "WebStudio",
        "required_experience_years": 3,
        "required_education_level": 2,  # Bachelor's
        "required_skills": [
            "javascript", "react", "vue.js", "css", "html",
            "typescript", "webpack", "responsive design", "ui/ux"
        ],
        "soft_skills": ["creativity", "attention to detail", "collaboration"],
        "domain": ["web_development", "frontend", "ui_design"]
    },
    {
        "id": 6,
        "title": "Mobile App Developer",
        "company": "MobileTech",
        "required_experience_years": 3,
        "required_education_level": 2,  # Bachelor's
        "required_skills": [
            "react native", "flutter", "java", "swift", "kotlin",
            "mobile development", "rest api", "ui/ux", "app store"
        ],
        "soft_skills": ["innovation", "user focus", "adaptability"],
        "domain": ["mobile_development", "app_development"]
    },
    {
        "id": 7,
        "title": "AI/ML Engineer",
        "company": "AI Solutions",
        "required_experience_years": 4,
        "required_education_level": 3,  # Master's
        "required_skills": [
            "python", "tensorflow", "pytorch", "machine learning", "deep learning",
            "nlp", "computer vision", "data science", "aws", "model deployment"
        ],
        "soft_skills": ["research mindset", "analytical thinking", "innovation"],
        "domain": ["machine_learning", "artificial_intelligence", "data_science"]
    },
    {
        "id": 8,
        "title": "Backend Developer",
        "company": "ServerTech",
        "required_experience_years": 4,
        "required_education_level": 2,  # Bachelor's
        "required_skills": [
            "python", "java", "node.js", "rest api", "microservices",
            "database", "mongodb", "redis", "docker", "aws"
        ],
        "soft_skills": ["system thinking", "problem solving", "reliability"],
        "domain": ["backend_development", "microservices", "database"]
    },
    {
        "id": 9,
        "title": "Cybersecurity Analyst",
        "company": "SecureTech",
        "required_experience_years": 3,
        "required_education_level": 2,  # Bachelor's
        "required_skills": [
            "cybersecurity", "penetration testing", "network security", "incident response",
            "security frameworks", "risk assessment", "firewall", "encryption"
        ],
        "soft_skills": ["attention to detail", "ethical mindset", "continuous learning"],
        "domain": ["cybersecurity", "network_security", "risk_management"]
    },
    {
        "id": 10,
        "title": "Cloud Architect",
        "company": "CloudMasters",
        "required_experience_years": 6,
        "required_education_level": 2,  # Bachelor's
        "required_skills": [
            "aws", "azure", "gcp", "cloud architecture", "terraform",
            "serverless", "microservices", "security", "cost optimization"
        ],
        "soft_skills": ["strategic thinking", "leadership", "communication"],
        "domain": ["cloud", "architecture", "enterprise"]
    },
    {
        "id": 11,
        "title": "Product Manager",
        "company": "InnovateCorp",
        "required_experience_years": 5,
        "required_education_level": 2,  # Bachelor's
        "required_skills": [
            "product management", "agile", "user research", "data analysis",
            "project management", "stakeholder management", "roadmap planning"
        ],
        "soft_skills": ["leadership", "communication", "strategic thinking", "empathy"],
        "domain": ["product_management", "strategy", "business"]
    },
    {
        "id": 12,
        "title": "QA Engineer",
        "company": "QualityFirst",
        "required_experience_years": 3,
        "required_education_level": 2,  # Bachelor's
        "required_skills": [
            "test automation", "selenium", "cypress", "api testing", "performance testing",
            "bug tracking", "test planning", "ci/cd", "agile testing"
        ],
        "soft_skills": ["attention to detail", "analytical thinking", "communication"],
        "domain": ["quality_assurance", "testing", "automation"]
    },
    {
        "id": 13,
        "title": "Game Developer",
        "company": "GameStudio",
        "required_experience_years": 3,
        "required_education_level": 2,  # Bachelor's
        "required_skills": [
            "unity", "unreal engine", "c#", "c++", "game design",
            "3d modeling", "animation", "physics", "multiplayer"
        ],
        "soft_skills": ["creativity", "teamwork", "passion for gaming"],
        "domain": ["game_development", "entertainment", "3d_graphics"]
    },
    {
        "id": 14,
        "title": "Blockchain Developer",
        "company": "CryptoTech",
        "required_experience_years": 2,
        "required_education_level": 2,  # Bachelor's
        "required_skills": [
            "blockchain", "solidity", "smart contracts", "web3", "ethereum",
            "cryptocurrency", "defi", "javascript", "node.js"
        ],
        "soft_skills": ["innovation", "security mindset", "continuous learning"],
        "domain": ["blockchain", "cryptocurrency", "fintech"]
    },
    {
        "id": 15,
        "title": "UI/UX Designer",
        "company": "DesignHub",
        "required_experience_years": 3,
        "required_education_level": 2,  # Bachelor's
        "required_skills": [
            "ui design", "ux design", "figma", "adobe creative suite", "prototyping",
            "user research", "wireframing", "usability testing", "design systems"
        ],
        "soft_skills": ["creativity", "attention to detail", "user empathy", "communication"],
        "domain": ["design", "ui_ux", "user_experience"]
    }
]

@dataclass
class JobMatchResult:
    """Simple job match result"""
    job_id: int
    job_title: str
    company: str
    match_score: float
    match_percentage: int
    education_match: bool
    experience_match: bool
    skills_match_percentage: int
    recommendation: str

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Allowed file extensions
ALLOWED_EXTENSIONS = {'pdf'}

# Initialize the matching system components
resume_ingestion = ResumeIngestion()
resume_parser = ResumeParser()
feature_normalizer = FeatureNormalizer()

def allowed_file(filename):
    """Check if the uploaded file has an allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def calculate_job_match(candidate, job):
    """Calculate match score for a specific job"""
    
    # Education match (simple boolean)
    education_match = candidate.education_score >= job['required_education_level']
    education_score = 1.0 if education_match else 0.6
    
    # Experience match
    experience_match = candidate.experience_years >= job['required_experience_years']
    if experience_match:
        experience_score = 1.0
    else:
        # Partial credit based on years
        experience_score = min(0.8, candidate.experience_years / job['required_experience_years']) if job['required_experience_years'] > 0 else 0.5
    
    # Skills match
    candidate_skills = set(skill.lower() for skill in candidate.technical_skills)
    required_skills = set(skill.lower() for skill in job['required_skills'])
    
    if required_skills:
        skills_overlap = len(candidate_skills.intersection(required_skills))
        skills_match_percentage = int((skills_overlap / len(required_skills)) * 100)
        skills_score = skills_overlap / len(required_skills)
    else:
        skills_match_percentage = 100
        skills_score = 1.0
    
    # Domain bonus
    candidate_domains = candidate.domain_experience
    job_domains = set(job.get('domain', []))
    domain_bonus = 0.1 if candidate_domains.intersection(job_domains) else 0
    
    # Calculate weighted total score
    total_score = (
        education_score * 0.25 +
        experience_score * 0.35 +
        skills_score * 0.35 +
        domain_bonus * 0.05
    )
    
    # Generate recommendation
    if total_score >= 0.8:
        recommendation = "Excellent match - Highly recommended"
    elif total_score >= 0.65:
        recommendation = "Good match - Recommended"
    elif total_score >= 0.5:
        recommendation = "Fair match - Consider with additional training"
    else:
        recommendation = "Poor match - Not recommended"
    
    return JobMatchResult(
        job_id=job['id'],
        job_title=job['title'],
        company=job['company'],
        match_score=total_score,
        match_percentage=int(total_score * 100),
        education_match=education_match,
        experience_match=experience_match,
        skills_match_percentage=skills_match_percentage,
        recommendation=recommendation
    )

def process_resume_file(file_path):
    """Process uploaded resume file and return analysis results."""
    try:
        # Step 1: Extract text from PDF
        structured_data = resume_ingestion.store_structured_data(file_path)
        
        if 'error' in structured_data:
            return {'error': structured_data['error']}
        
        # Step 2: Parse resume using FLA concepts
        parsed_resume = resume_parser.parse_resume(structured_data['processed_text'])
        
        # Step 3: Normalize features
        candidate = feature_normalizer.normalize_resume(parsed_resume)
        
        # Step 4: Calculate matches for all jobs
        match_results = []
        for job in JOBS_DATABASE:
            match_result = calculate_job_match(candidate, job)
            match_results.append(match_result)
        
        # Sort by match score (highest first)
        match_results.sort(key=lambda x: x.match_score, reverse=True)
        
        # Calculate statistics
        scores = [result.match_score for result in match_results]
        statistics = {
            'total_jobs_analyzed': len(match_results),
            'average_match_score': sum(scores) / len(scores) if scores else 0,
            'highest_match_score': max(scores) if scores else 0,
            'lowest_match_score': min(scores) if scores else 0,
            'excellent_matches': len([s for s in scores if s >= 0.8]),
            'good_matches': len([s for s in scores if 0.65 <= s < 0.8]),
            'fair_matches': len([s for s in scores if 0.5 <= s < 0.65]),
            'poor_matches': len([s for s in scores if s < 0.5]),
        }
        
        return {
            'success': True,
            'candidate_name': candidate.name,
            'candidate_stats': {
                'experience_years': candidate.experience_years,
                'education_level': candidate.education_score,
                'total_skills': len(candidate.technical_skills),
                'domains': list(candidate.domain_experience)
            },
            'candidate_skills': {
                'technical_skills': list(candidate.technical_skills),
                'soft_skills': getattr(candidate, 'soft_skills', []),
                'domain_experience': list(candidate.domain_experience)
            },
            'match_results': match_results,
            'statistics': statistics
        }
        
    except Exception as e:
        return {'error': f'Error processing resume: {str(e)}'}

@app.route('/')
def index():
    """Main page with upload form."""
    return render_template('index.html')

@app.route('/jobs')
def jobs_listing():
    """Display all available job positions."""
    return render_template('jobs.html', jobs=JOBS_DATABASE)

@app.route('/job/<int:job_id>')
def job_details(job_id):
    """Display detailed information for a specific job."""
    job = next((job for job in JOBS_DATABASE if job['id'] == job_id), None)
    if not job:
        flash('Job not found')
        return redirect(url_for('jobs_listing'))
    return render_template('job_details.html', job=job)

@app.route('/about')
def about():
    """About page explaining the FLA-based matching system."""
    return render_template('about.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and process resume."""
    if 'resume' not in request.files:
        flash('No file selected')
        return redirect(request.url)
    
    file = request.files['resume']
    
    if file.filename == '':
        flash('No file selected')
        return redirect(request.url)
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Process the resume
        results = process_resume_file(filepath)
        
        # Clean up uploaded file
        try:
            os.remove(filepath)
        except:
            pass
        
        if 'error' in results:
            flash(f"Error: {results['error']}")
            return redirect(url_for('index'))
        
        return render_template('results_simple.html', results=results)
    
    flash('Invalid file type. Please upload a PDF file.')
    return redirect(url_for('index'))

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API endpoint for resume analysis."""
    if 'resume' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['resume']
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Only PDF files are allowed.'}), 400
    
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    # Process the resume
    results = process_resume_file(filepath)
    
    # Clean up uploaded file
    try:
        os.remove(filepath)
    except:
        pass
    
    if 'error' in results:
        return jsonify({'error': results['error']}), 500
    
    # Format response for API
    api_response = {
        'candidate_name': results['candidate'].name,
        'match_score': {
            'total_score': results['match_score'].total_score,
            'education_score': results['match_score'].education_score,
            'experience_score': results['match_score'].experience_score,
            'technical_skills_score': results['match_score'].technical_skills_score,
            'soft_skills_score': results['match_score'].soft_skills_score,
            'confidence': results['match_score'].confidence,
            'result': results['match_score'].match_result.value
        },
        'job_title': results['job'].title,
        'company': results['job'].company,
        'recommendation': results['report'].ranked_candidates[0].recommendation,
        'key_strengths': results['report'].ranked_candidates[0].key_strengths,
        'areas_for_improvement': results['report'].ranked_candidates[0].areas_for_improvement
    }
    
    return jsonify(api_response)

if __name__ == '__main__':
    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    print("🌐 Starting Resume-Job Matching Web Interface")
    print("📁 Upload folder:", app.config['UPLOAD_FOLDER'])
    print("🎯 Navigate to: http://localhost:5000")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)