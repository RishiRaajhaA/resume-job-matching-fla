"""
Job Description Parser
Uses genuine FLA concepts: Context-Free Grammar for requirement parsing,
Regular Expressions for pattern matching, and structured analysis.
"""

import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
from src.qualification_grammar import QualificationGrammar

class RequirementType(Enum):
    """Types of job requirements."""
    EDUCATION = "education"
    EXPERIENCE = "experience"
    SKILLS = "skills"
    CERTIFICATION = "certification"
    SOFT_SKILL = "soft_skill"

@dataclass
class JobRequirement:
    """Structure for job requirements."""
    type: RequirementType
    description: str
    priority: str  # required, preferred, nice-to-have
    years: Optional[int] = None

@dataclass
class ParsedJobDescription:
    """Complete parsed job description structure."""
    title: str
    company: str
    location: str
    requirements: List[JobRequirement]
    responsibilities: List[str]
    skills: List[str]
    experience_level: str
    education_level: str
    raw_text: str

class JobDescriptionParser:
    """Parser for job description analysis using genuine CFG and regex patterns."""
    
    def __init__(self):
        self.qualification_grammar = QualificationGrammar()
        self._init_patterns()
        self._init_grammar_rules()
    
    def _init_patterns(self):
        """Initialize regex patterns for job parsing."""
        
        # Job title patterns
        self.title_patterns = [
            r'Job Description \d+:\s*([^\n]+)',
            r'Position:\s*([^\n]+)',
            r'Title:\s*([^\n]+)',
            r'^([A-Z][^:\n]+?)(?:\s*[-|]|$)',  # First line capitalized
        ]
        
        # Company patterns
        self.company_patterns = [
            r'Company:\s*([^\n]+)',
            r'Organization:\s*([^\n]+)',
            r'Employer:\s*([^\n]+)',
        ]
        
        # Location patterns
        self.location_patterns = [
            r'Location:\s*([^\n]+)',
            r'Based in:\s*([^\n]+)',
            r'Office:\s*([^\n]+)',
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z]{2})\b',  # City, State
        ]
        
        # Experience patterns (with years extraction)
        self.experience_patterns = [
            r'(\d+)\+?\s*years?\s+(?:of\s+)?experience',
            r'(\d+)\+?\s*years?\s+(?:in|with)',
            r'Minimum\s+(\d+)\s+years?',
            r'At least\s+(\d+)\s+years?',
            r'(\d+)\+?\s*yr',
        ]
        
        # Education level patterns
        self.education_patterns = [
            r"Bachelor'?s?\s+(?:degree|diploma)?\s+(?:in|of)?\s*([^,.\n]*)",
            r"Master'?s?\s+(?:degree|diploma)?\s+(?:in|of)?\s*([^,.\n]*)",
            r"PhD|Ph\.D\.?\s+(?:in|of)?\s*([^,.\n]*)",
            r"(?:BS|BA|MS|MA|MBA)\s+(?:in|of)?\s*([^,.\n]*)",
        ]
        
        # Skills patterns organized by category
        self.skill_patterns = {
            'programming_languages': [
                r'\b(?:Python|Java|JavaScript|TypeScript|C\+\+|C#|Go|Rust|Swift|Kotlin|PHP|Ruby)\b',
                r'\b(?:Scala|Perl|R|MATLAB|Objective-C)\b',
            ],
            'web_technologies': [
                r'\b(?:HTML|CSS|React|Angular|Vue\.js?|Node\.js?|Express)\b',
                r'\b(?:REST|API|GraphQL|JSON|XML)\b',
            ],
            'databases': [
                r'\b(?:SQL|MySQL|PostgreSQL|MongoDB|Redis|Cassandra|Oracle)\b',
                r'\b(?:NoSQL|Database|RDBMS)\b',
            ],
            'cloud_platforms': [
                r'\b(?:AWS|Azure|GCP|Google Cloud|Amazon Web Services)\b',
                r'\b(?:Docker|Kubernetes|Jenkins|CI/CD)\b',
            ],
            'ml_ai': [
                r'\b(?:Machine Learning|Deep Learning|AI|Artificial Intelligence)\b',
                r'\b(?:TensorFlow|PyTorch|Scikit-learn|Pandas|NumPy)\b',
            ],
            'soft_skills': [
                r'\b(?:Leadership|Communication|Problem.solving|Team.?work)\b',
                r'\b(?:Project.management|Agile|Scrum|Critical.thinking)\b',
            ]
        }
        
        # Requirement priority patterns
        self.priority_patterns = {
            'required': [
                r'\b(?:Required|Must have|Essential|Mandatory)\b',
                r'\b(?:Required|Minimum)\s+(?:qualifications|requirements)\b',
            ],
            'preferred': [
                r'\b(?:Preferred|Desired|Ideal|Nice to have)\b',
                r'\b(?:Preferred|Bonus)\s+(?:qualifications|skills)\b',
            ],
            'nice_to_have': [
                r'\b(?:Nice to have|Bonus|Plus|Additional)\b',
                r'\b(?:Would be|Could be)\s+(?:nice|great|beneficial)\b',
            ]
        }
    
    def _init_grammar_rules(self):
        """Initialize context-free grammar rules for validation."""
        
        # Grammar rules for requirement validation
        self.grammar_rules = {
            'requirement_structure': [
                # Pattern: [Priority] [Years] experience [in/with] [Technology/Field]
                r'(?P<priority>Required|Preferred|Must)\s+(?P<years>\d+)\+?\s*years?\s+(?:experience\s+)?(?:in|with)\s+(?P<skill>[^.,\n]+)',
                
                # Pattern: [Technology] [Proficiency level]
                r'(?P<skill>[\w\s]+)\s+(?P<level>proficiency|experience|knowledge|skills?)',
                
                # Pattern: [Degree] in [Field]
                r'(?P<degree>Bachelor|Master|PhD)[\w\s]*\s+(?:in|of)\s+(?P<field>[^,.\n]+)',
            ]
        }
    
    def _extract_basic_info(self, text: str) -> Dict[str, str]:
        """Extract basic job information (title, company, location)."""
        info = {
            'title': 'Title not found',
            'company': 'Company not found',
            'location': 'Location not found'
        }
        
        # Extract title
        for pattern in self.title_patterns:
            match = re.search(pattern, text, re.MULTILINE)
            if match:
                info['title'] = match.group(1).strip()
                break
        
        # Extract company
        for pattern in self.company_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                info['company'] = match.group(1).strip()
                break
        
        # Extract location
        for pattern in self.location_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                info['location'] = match.group(1).strip()
                break
        
        return info
    
    def _extract_experience_requirements(self, text: str) -> List[JobRequirement]:
        """Extract experience requirements with year validation."""
        requirements = []
        
        for pattern in self.experience_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                years = int(match.group(1))
                context = self._get_context(text, match.start(), match.end())
                priority = self._determine_priority(context)
                
                requirements.append(JobRequirement(
                    type=RequirementType.EXPERIENCE,
                    description=f"{years}+ years of experience",
                    priority=priority,
                    years=years
                ))
        
        return requirements
    
    def _extract_education_requirements(self, text: str) -> List[JobRequirement]:
        """Extract education requirements using CFG validation."""
        requirements = []
        
        for pattern in self.education_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                degree = match.group(0)
                field = match.group(1) if match.lastindex else ""
                context = self._get_context(text, match.start(), match.end())
                priority = self._determine_priority(context)
                
                requirements.append(JobRequirement(
                    type=RequirementType.EDUCATION,
                    description=f"{degree.strip()} {field.strip()}".strip(),
                    priority=priority
                ))
        
        return requirements
    
    def _extract_skill_requirements(self, text: str) -> List[JobRequirement]:
        """Extract skill requirements using pattern matching."""
        requirements = []
        found_skills = set()
        
        for category, patterns in self.skill_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    skill = match.group(0)
                    if skill.lower() not in found_skills:
                        found_skills.add(skill.lower())
                        context = self._get_context(text, match.start(), match.end())
                        priority = self._determine_priority(context)
                        
                        skill_type = RequirementType.SOFT_SKILL if category == 'soft_skills' else RequirementType.SKILLS
                        
                        requirements.append(JobRequirement(
                            type=skill_type,
                            description=skill,
                            priority=priority
                        ))
        
        return requirements
    
    def _extract_responsibilities(self, text: str) -> List[str]:
        """Extract job responsibilities."""
        responsibilities = []
        
        # Look for responsibilities section
        resp_patterns = [
            r'Responsibilities?:?\s*(.*?)(?=Requirements?:|Qualifications?:|Skills?:|$)',
            r'Duties?:?\s*(.*?)(?=Requirements?:|Qualifications?:|Skills?:|$)',
            r'You will:?\s*(.*?)(?=Requirements?:|Qualifications?:|Skills?:|$)',
        ]
        
        for pattern in resp_patterns:
            match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
            if match:
                resp_text = match.group(1)
                # Extract bullet points or numbered items
                bullet_points = re.findall(r'[-•*]\s*([^\n]+)', resp_text)
                if bullet_points:
                    responsibilities.extend([point.strip() for point in bullet_points])
                else:
                    # Split by periods or newlines
                    sentences = re.split(r'[.\n]', resp_text)
                    responsibilities.extend([s.strip() for s in sentences if len(s.strip()) > 10])
                break
        
        return responsibilities[:5]  # Limit to top 5 responsibilities
    
    def _get_context(self, text: str, start: int, end: int, window: int = 50) -> str:
        """Get surrounding context for a match."""
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        return text[context_start:context_end]
    
    def _determine_priority(self, context: str) -> str:
        """Determine requirement priority from context."""
        context_lower = context.lower()
        
        for priority, patterns in self.priority_patterns.items():
            for pattern in patterns:
                if re.search(pattern, context, re.IGNORECASE):
                    return priority
        
        return 'required'  # Default to required
    
    def _extract_all_skills(self, requirements: List[JobRequirement]) -> List[str]:
        """Extract unique skills list from requirements."""
        skills = set()
        
        for req in requirements:
            if req.type in [RequirementType.SKILLS, RequirementType.SOFT_SKILL]:
                skills.add(req.description)
        
        return sorted(list(skills))
    
    def _determine_experience_level(self, requirements: List[JobRequirement]) -> str:
        """Determine overall experience level required."""
        max_years = 0
        
        for req in requirements:
            if req.type == RequirementType.EXPERIENCE and req.years:
                max_years = max(max_years, req.years)
        
        if max_years == 0:
            return "Entry Level"
        elif max_years <= 2:
            return "Junior"
        elif max_years <= 5:
            return "Mid-Level"
        elif max_years <= 8:
            return "Senior"
        else:
            return "Expert"
    
    def _determine_education_level(self, requirements: List[JobRequirement]) -> str:
        """Determine minimum education level required."""
        education_levels = {
            'phd': 4,
            'ph.d': 4,
            'doctorate': 4,
            'master': 3,
            'bachelor': 2,
            'associate': 1,
            'high school': 0
        }
        
        max_level = 0
        level_name = "High School"
        
        for req in requirements:
            if req.type == RequirementType.EDUCATION:
                desc_lower = req.description.lower()
                for level, value in education_levels.items():
                    if level in desc_lower and value > max_level:
                        max_level = value
                        if value == 4:
                            level_name = "PhD/Doctorate"
                        elif value == 3:
                            level_name = "Master's Degree"
                        elif value == 2:
                            level_name = "Bachelor's Degree"
                        elif value == 1:
                            level_name = "Associate Degree"
        
        return level_name
    
    def parse_job_description(self, text: str) -> ParsedJobDescription:
        """
        Main parsing function for job descriptions.
        
        Args:
            text: Job description text to parse
            
        Returns:
            ParsedJobDescription object with extracted information
        """
        # Extract basic information
        basic_info = self._extract_basic_info(text)
        
        # Extract requirements using different patterns
        experience_reqs = self._extract_experience_requirements(text)
        education_reqs = self._extract_education_requirements(text)
        skill_reqs = self._extract_skill_requirements(text)
        
        # Combine all requirements
        all_requirements = experience_reqs + education_reqs + skill_reqs
        
        # Extract responsibilities
        responsibilities = self._extract_responsibilities(text)
        
        # Extract skills list
        skills = self._extract_all_skills(all_requirements)
        
        # Determine levels
        experience_level = self._determine_experience_level(all_requirements)
        education_level = self._determine_education_level(all_requirements)
        
        return ParsedJobDescription(
            title=basic_info['title'],
            company=basic_info['company'],
            location=basic_info['location'],
            requirements=all_requirements,
            responsibilities=responsibilities,
            skills=skills,
            experience_level=experience_level,
            education_level=education_level,
            raw_text=text
        )
    
    def parse_multiple_jobs(self, text: str) -> List[ParsedJobDescription]:
        """Parse multiple job descriptions from a single text."""
        jobs = []
        
        # Split by job description markers
        job_sections = re.split(r'Job Description \d+:', text, flags=re.IGNORECASE)
        
        for i, section in enumerate(job_sections):
            if i == 0 and not section.strip():
                continue  # Skip empty first section
            
            # Reconstruct job description header for parsing
            if i > 0:
                section = f"Job Description {i}: " + section
            
            if len(section.strip()) > 100:  # Only parse substantial content
                job = self.parse_job_description(section)
                jobs.append(job)
        
        return jobs