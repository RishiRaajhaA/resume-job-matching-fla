"""
Feature Extraction & Normalization Module
Maps extracted resume fields to job description fields and normalizes synonyms
to build comparable candidate profiles.
"""

import re
from typing import Dict, List, Set, Tuple, Any
from dataclasses import dataclass
from src.resume_parser import ParsedResume, EducationEntry, ExperienceEntry
from src.job_parser import ParsedJobDescription, JobRequirement, RequirementType

@dataclass
class NormalizedProfile:
    """Normalized candidate profile for comparison."""
    name: str
    contact_info: Dict[str, str]
    education_score: float
    experience_years: int
    technical_skills: Set[str]
    soft_skills: Set[str]
    domain_experience: Set[str]
    normalized_skills: Set[str]
    raw_resume: ParsedResume

@dataclass
class NormalizedJobProfile:
    """Normalized job profile for comparison."""
    title: str
    company: str
    required_education_level: int
    required_experience_years: int
    required_technical_skills: Set[str]
    preferred_skills: Set[str]
    soft_skills: Set[str]
    normalized_skills: Set[str]
    raw_job: ParsedJobDescription

class FeatureNormalizer:
    """Handles feature extraction and normalization for matching."""
    
    def __init__(self):
        self._init_skill_synonyms()
        self._init_education_mappings()
        self._init_experience_mappings()
        self._init_domain_keywords()
    
    def _init_skill_synonyms(self):
        """Initialize skill synonym mappings for normalization."""
        self.skill_synonyms = {
            # Programming Languages
            'javascript': {'js', 'javascript', 'ecmascript', 'node.js', 'nodejs'},
            'python': {'python', 'py', 'python3'},
            'java': {'java', 'openjdk', 'jdk'},
            'cpp': {'c++', 'cpp', 'c plus plus', 'cplusplus'},
            'csharp': {'c#', 'csharp', 'c sharp', 'dotnet', '.net'},
            
            # Frameworks & Libraries
            'react': {'react', 'reactjs', 'react.js'},
            'angular': {'angular', 'angularjs', 'angular.js'},
            'vue': {'vue', 'vuejs', 'vue.js'},
            'django': {'django', 'django rest framework', 'drf'},
            'flask': {'flask', 'flask-restful'},
            'spring': {'spring', 'spring boot', 'springframework'},
            
            # Databases
            'sql': {'sql', 'structured query language', 'mysql', 'postgresql', 'sqlite'},
            'nosql': {'nosql', 'mongodb', 'cassandra', 'couchdb', 'dynamodb'},
            'mongodb': {'mongodb', 'mongo', 'mongo db'},
            'postgresql': {'postgresql', 'postgres', 'psql'},
            
            # Cloud & DevOps
            'aws': {'aws', 'amazon web services', 'amazon cloud'},
            'azure': {'azure', 'microsoft azure', 'ms azure'},
            'gcp': {'gcp', 'google cloud platform', 'google cloud'},
            'docker': {'docker', 'containerization', 'containers'},
            'kubernetes': {'kubernetes', 'k8s', 'container orchestration'},
            'jenkins': {'jenkins', 'ci/cd', 'continuous integration'},
            
            # AI/ML
            'machine_learning': {'machine learning', 'ml', 'artificial intelligence', 'ai'},
            'deep_learning': {'deep learning', 'dl', 'neural networks', 'neural nets'},
            'tensorflow': {'tensorflow', 'tf', 'tensor flow'},
            'pytorch': {'pytorch', 'torch'},
            'scikit_learn': {'scikit-learn', 'sklearn', 'scikit learn'},
            
            # Soft Skills
            'leadership': {'leadership', 'team leadership', 'leading teams', 'management'},
            'communication': {'communication', 'verbal communication', 'written communication'},
            'problem_solving': {'problem solving', 'problem-solving', 'analytical thinking'},
            'teamwork': {'teamwork', 'team work', 'collaboration', 'team player'},
            'project_management': {'project management', 'project planning', 'agile', 'scrum'},
        }
        
        # Create reverse mapping for quick lookup
        self.skill_to_canonical = {}
        for canonical, synonyms in self.skill_synonyms.items():
            for synonym in synonyms:
                self.skill_to_canonical[synonym.lower()] = canonical
    
    def _init_education_mappings(self):
        """Initialize education level mappings."""
        self.education_levels = {
            'high_school': 0,
            'associate': 1,
            'bachelor': 2,
            'master': 3,
            'phd': 4,
            'doctorate': 4
        }
        
        self.education_patterns = {
            'high_school': ['high school', 'hs diploma', 'secondary'],
            'associate': ['associate', 'aa', 'as', 'aas'],
            'bachelor': ['bachelor', 'ba', 'bs', 'b.a', 'b.s', 'b.tech', 'b.sc'],
            'master': ['master', 'ma', 'ms', 'm.a', 'm.s', 'm.tech', 'm.sc', 'mba'],
            'phd': ['phd', 'ph.d', 'doctorate', 'doctoral'],
        }
    
    def _init_experience_mappings(self):
        """Initialize experience level mappings."""
        self.experience_levels = {
            'entry': (0, 2),
            'junior': (1, 3),
            'mid': (3, 6),
            'senior': (5, 10),
            'expert': (8, float('inf'))
        }
    
    def _init_domain_keywords(self):
        """Initialize domain-specific keyword mappings."""
        self.domain_keywords = {
            'web_development': [
                'web development', 'frontend', 'backend', 'full stack',
                'html', 'css', 'react', 'angular', 'vue'
            ],
            'data_science': [
                'data science', 'data analysis', 'analytics', 'statistics',
                'pandas', 'numpy', 'matplotlib', 'seaborn'
            ],
            'machine_learning': [
                'machine learning', 'deep learning', 'ai', 'neural networks',
                'tensorflow', 'pytorch', 'scikit-learn'
            ],
            'mobile_development': [
                'mobile development', 'ios', 'android', 'react native',
                'flutter', 'swift', 'kotlin'
            ],
            'devops': [
                'devops', 'ci/cd', 'docker', 'kubernetes', 'jenkins',
                'aws', 'azure', 'cloud'
            ],
            'cybersecurity': [
                'cybersecurity', 'security', 'penetration testing',
                'ethical hacking', 'vulnerability assessment'
            ]
        }
    
    def normalize_skills(self, skills: List[str]) -> Set[str]:
        """
        Normalize skills using synonym mapping.
        
        Args:
            skills: List of raw skills
            
        Returns:
            Set of normalized canonical skill names
        """
        normalized = set()
        
        for skill in skills:
            skill_clean = re.sub(r'[^\w\s]', '', skill.lower().strip())
            
            # Check for direct mapping
            if skill_clean in self.skill_to_canonical:
                normalized.add(self.skill_to_canonical[skill_clean])
            else:
                # Check for partial matches
                for canonical, synonyms in self.skill_synonyms.items():
                    for synonym in synonyms:
                        if synonym.lower() in skill_clean or skill_clean in synonym.lower():
                            normalized.add(canonical)
                            break
                
                # If no mapping found, add cleaned version
                if not any(canonical for canonical, synonyms in self.skill_synonyms.items() 
                          if any(syn.lower() in skill_clean for syn in synonyms)):
                    if len(skill_clean) > 2:  # Avoid very short strings
                        normalized.add(skill_clean)
        
        return normalized
    
    def extract_education_level(self, education: List[EducationEntry]) -> int:
        """
        Extract numerical education level from education entries.
        
        Args:
            education: List of education entries
            
        Returns:
            Numerical education level (0-4)
        """
        max_level = 0
        
        for edu in education:
            degree_text = edu.degree.lower()
            
            for level_name, patterns in self.education_patterns.items():
                for pattern in patterns:
                    if pattern in degree_text:
                        level_value = self.education_levels.get(level_name, 0)
                        max_level = max(max_level, level_value)
                        break
        
        return max_level
    
    def extract_experience_years(self, experience: List[ExperienceEntry]) -> int:
        """
        Extract total years of experience from experience entries.
        
        Args:
            experience: List of experience entries
            
        Returns:
            Total years of experience
        """
        total_years = 0
        
        for exp in experience:
            # Try to extract years from duration
            duration_text = exp.duration.lower()
            
            # Pattern: "jan 2022 present" or "jan 2022 - present"
            month_present_match = re.search(r'(\w{3})\s+(\d{4})\s*[-\s]*(?:present|current)', duration_text, re.IGNORECASE)
            if month_present_match:
                start_year = int(month_present_match.group(2))
                current_year = 2025
                years = current_year - start_year
                total_years += max(0, years)
                continue
            
            # Pattern: "jan 2020 dec 2021" or "jan 2020 - dec 2021"
            month_range_match = re.search(r'(\w{3})\s+(\d{4})\s*[-\s]*(\w{3})\s+(\d{4})', duration_text, re.IGNORECASE)
            if month_range_match:
                start_year = int(month_range_match.group(2))
                end_year = int(month_range_match.group(4))
                years = end_year - start_year + 1  # Include partial years
                total_years += max(0, years)
                continue
            
            # Pattern: "2020-2023" or "2020 to 2023"
            year_range_match = re.search(r'(\d{4})[-\s]*(?:to|-)[-\s]*(\d{4})', duration_text)
            if year_range_match:
                start_year = int(year_range_match.group(1))
                end_year = int(year_range_match.group(2))
                years = end_year - start_year
                total_years += max(0, years)
                continue
            
            # Pattern: "2020-present" or "2020 to present"
            present_match = re.search(r'(\d{4})[-\s]*(?:to|-)[-\s]*(?:present|current)', duration_text)
            if present_match:
                start_year = int(present_match.group(1))
                current_year = 2025  # Updated to current year
                years = current_year - start_year
                total_years += max(0, years)
                continue
            
            # Pattern: "3 years"
            years_match = re.search(r'(\d+)\s*years?', duration_text)
            if years_match:
                years = int(years_match.group(1))
                total_years += years
                continue
        
        return total_years
    
    def extract_domain_experience(self, experience: List[ExperienceEntry], skills: Set[str]) -> Set[str]:
        """
        Extract domain-specific experience.
        
        Args:
            experience: List of experience entries
            skills: Set of normalized skills
            
        Returns:
            Set of identified domains
        """
        domains = set()
        
        # Combine all experience text
        all_text = " ".join([
            f"{exp.title} {exp.company} {' '.join(exp.description)}"
            for exp in experience
        ]).lower()
        
        # Add skills text for domain detection
        skills_text = " ".join(skills).lower()
        combined_text = f"{all_text} {skills_text}"
        
        # Check for domain keywords
        for domain, keywords in self.domain_keywords.items():
            for keyword in keywords:
                if keyword.lower() in combined_text:
                    domains.add(domain)
                    break
        
        return domains
    
    def _extract_experience_from_summary(self, text):
        """Extract experience years from summary/raw text as fallback"""
        if not text:
            return 0
        
        # Look for patterns like "5 years of experience", "5+ years", etc.
        experience_patterns = [
            r'(\d+)\+?\s*years?\s+of\s+experience',
            r'(\d+)\+?\s*years?\s+experience',
            r'(\d+)\+?\s*yrs?\s+of\s+experience',
            r'(\d+)\+?\s*yrs?\s+experience',
            r'over\s+(\d+)\s+years?',
            r'more\s+than\s+(\d+)\s+years?',
        ]
        
        max_years = 0
        for pattern in experience_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                years = int(match.group(1))
                max_years = max(max_years, years)
        
        return max_years
    
    def categorize_skills(self, normalized_skills: Set[str]) -> Tuple[Set[str], Set[str]]:
        """
        Categorize skills into technical and soft skills.
        
        Args:
            normalized_skills: Set of normalized skills
            
        Returns:
            Tuple of (technical_skills, soft_skills)
        """
        soft_skill_indicators = {
            'leadership', 'communication', 'problem_solving', 'teamwork',
            'project_management', 'time_management', 'critical_thinking'
        }
        
        technical_skills = set()
        soft_skills = set()
        
        for skill in normalized_skills:
            if any(soft_indicator in skill for soft_indicator in soft_skill_indicators):
                soft_skills.add(skill)
            else:
                technical_skills.add(skill)
        
        return technical_skills, soft_skills
    
    def normalize_resume(self, resume: ParsedResume) -> NormalizedProfile:
        """
        Create normalized profile from parsed resume.
        
        Args:
            resume: Parsed resume object
            
        Returns:
            Normalized profile for matching
        """
        # Normalize skills
        normalized_skills = self.normalize_skills(resume.skills)
        technical_skills, soft_skills = self.categorize_skills(normalized_skills)
        
        # Extract education level
        education_score = self.extract_education_level(resume.education)
        
        # Extract experience years
        experience_years = self.extract_experience_years(resume.experience)
        
        # Fallback: if no experience years found, try to extract from raw text
        if experience_years == 0 and hasattr(resume, 'raw_text'):
            experience_years = self._extract_experience_from_summary(resume.raw_text)
        
        # Extract domain experience
        domain_experience = self.extract_domain_experience(resume.experience, normalized_skills)
        
        return NormalizedProfile(
            name=resume.name,
            contact_info={'email': resume.email, 'phone': resume.phone},
            education_score=education_score,
            experience_years=experience_years,
            technical_skills=technical_skills,
            soft_skills=soft_skills,
            domain_experience=domain_experience,
            normalized_skills=normalized_skills,
            raw_resume=resume
        )
    
    def normalize_job(self, job: ParsedJobDescription) -> NormalizedJobProfile:
        """
        Create normalized profile from parsed job description.
        
        Args:
            job: Parsed job description object
            
        Returns:
            Normalized job profile for matching
        """
        # Extract required education level
        required_education = 0
        for req in job.requirements:
            if req.type == RequirementType.EDUCATION:
                level = self._extract_education_level_from_text(req.description)
                required_education = max(required_education, level)
        
        # Extract required experience years
        required_experience = 0
        for req in job.requirements:
            if req.type == RequirementType.EXPERIENCE and req.years:
                required_experience = max(required_experience, req.years)
        
        # Categorize skills by priority
        required_skills = set()
        preferred_skills = set()
        soft_skills = set()
        
        for req in job.requirements:
            if req.type in [RequirementType.SKILLS, RequirementType.SOFT_SKILL]:
                normalized_skill = self.normalize_skills([req.description])
                
                if req.type == RequirementType.SOFT_SKILL:
                    soft_skills.update(normalized_skill)
                elif req.priority == 'required':
                    required_skills.update(normalized_skill)
                else:
                    preferred_skills.update(normalized_skill)
        
        # Normalize all job skills
        all_job_skills = required_skills.union(preferred_skills).union(soft_skills)
        normalized_skills = self.normalize_skills(list(all_job_skills))
        
        return NormalizedJobProfile(
            title=job.title,
            company=job.company,
            required_education_level=required_education,
            required_experience_years=required_experience,
            required_technical_skills=required_skills,
            preferred_skills=preferred_skills,
            soft_skills=soft_skills,
            normalized_skills=normalized_skills,
            raw_job=job
        )
    
    def _extract_education_level_from_text(self, text: str) -> int:
        """Extract education level from requirement text."""
        text_lower = text.lower()
        
        for level_name, patterns in self.education_patterns.items():
            for pattern in patterns:
                if pattern in text_lower:
                    return self.education_levels.get(level_name, 0)
        
        return 0
    
    def calculate_skill_overlap(self, candidate_skills: Set[str], job_skills: Set[str]) -> float:
        """
        Calculate skill overlap percentage.
        
        Args:
            candidate_skills: Candidate's normalized skills
            job_skills: Job's required skills
            
        Returns:
            Overlap percentage (0.0 to 1.0)
        """
        if not job_skills:
            return 1.0  # If no skills required, full match
        
        overlapping_skills = candidate_skills.intersection(job_skills)
        overlap_ratio = len(overlapping_skills) / len(job_skills)
        
        return min(1.0, overlap_ratio)  # Cap at 100%
    
    def get_matching_features(self, candidate: NormalizedProfile, job: NormalizedJobProfile) -> Dict[str, Any]:
        """
        Extract matching features for scoring.
        
        Args:
            candidate: Normalized candidate profile
            job: Normalized job profile
            
        Returns:
            Dictionary of matching features
        """
        return {
            'education_match': candidate.education_score >= job.required_education_level,
            'education_score_diff': candidate.education_score - job.required_education_level,
            'experience_match': candidate.experience_years >= job.required_experience_years,
            'experience_years_diff': candidate.experience_years - job.required_experience_years,
            'required_skills_overlap': self.calculate_skill_overlap(
                candidate.technical_skills, job.required_technical_skills
            ),
            'preferred_skills_overlap': self.calculate_skill_overlap(
                candidate.technical_skills, job.preferred_skills
            ),
            'soft_skills_overlap': self.calculate_skill_overlap(
                candidate.soft_skills, job.soft_skills
            ),
            'total_skills_overlap': self.calculate_skill_overlap(
                candidate.normalized_skills, job.normalized_skills
            ),
            'matching_skills': candidate.normalized_skills.intersection(job.normalized_skills),
            'missing_skills': job.normalized_skills - candidate.normalized_skills,
            'extra_skills': candidate.normalized_skills - job.normalized_skills,
        }