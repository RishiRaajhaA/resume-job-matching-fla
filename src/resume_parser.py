"""
FLA-Based Resume Parser
Uses genuine FLA concepts: FSA for section detection, Regular Expressions
for pattern matching, and structured parsing automata.
"""

import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from src.resume_section_automaton import ResumeSectionAutomaton, InputSymbol

class ParserState(Enum):
    """States for finite automaton-based parsing."""
    START = "start"
    NAME_SECTION = "name_section"
    CONTACT_SECTION = "contact_section"
    EDUCATION_SECTION = "education_section"
    EXPERIENCE_SECTION = "experience_section"
    SKILLS_SECTION = "skills_section"
    END = "end"

@dataclass
class EducationEntry:
    """Structure for education information."""
    degree: str
    institution: str
    year: Optional[str] = None
    gpa: Optional[str] = None

@dataclass
class ExperienceEntry:
    """Structure for work experience."""
    title: str
    company: str
    duration: str
    description: List[str]

@dataclass
class ParsedResume:
    """Complete parsed resume structure."""
    name: str
    email: str
    phone: str
    education: List[EducationEntry]
    experience: List[ExperienceEntry]
    skills: List[str]
    raw_text: str

class ResumeParser:
    """FLA-based parser using genuine finite state automaton for section detection."""
    
    def __init__(self):
        self.current_state = ParserState.START
        self.section_automaton = ResumeSectionAutomaton()
        self._init_patterns()
        self._init_section_markers()
    
    def _init_patterns(self):
        """Initialize regex patterns for information extraction."""
        
        # Name patterns (DFA concept - specific patterns for names)
        self.name_patterns = [
            r'^([A-Z][a-z]+ [A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',  # First Last [Middle]
            r'([A-Z][A-Z\s]{2,})',  # ALL CAPS names
            r'^([A-Z][a-z]+\s+[A-Z][a-z]+)',  # Simple First Last
        ]
        
        # Contact patterns (Regular expressions for structured data)
        self.email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        self.phone_patterns = [
            r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # US phone formats
            r'\+\d{1,3}[-.\s]?\d{3,4}[-.\s]?\d{3,4}[-.\s]?\d{3,4}',  # International
        ]
        
        # Education patterns (Context-free grammar concepts)
        self.degree_patterns = [
            r'\b(?:Bachelor|Master|PhD|Ph\.D|B\.S|M\.S|B\.A|M\.A|B\.Tech|M\.Tech)\b.*?(?:in|of)\s+([^,\n]+)',
            r'\b(Bachelor|Master|PhD|Ph\.D|B\.S|M\.S|B\.A|M\.A|B\.Tech|M\.Tech)[^,\n]*',
            r'\b(?:Degree|Diploma)\s+in\s+([^,\n]+)',
        ]
        
        self.university_patterns = [
            r'\b(?:University|College|Institute|School)\s+of\s+([^,\n]+)',
            r'([^,\n]+(?:University|College|Institute|School))',
        ]
        
        self.year_pattern = r'\b(19|20)\d{2}\b'
        self.gpa_pattern = r'GPA:?\s*(\d+\.?\d*)'
        
        # Experience patterns
        self.job_title_patterns = [
            r'\b(?:Senior|Junior|Lead|Principal)?\s*(?:Software|Data|Machine Learning|Full Stack|Backend|Frontend)\s+(?:Engineer|Developer|Scientist|Analyst)\b',
            r'\b(?:Manager|Director|VP|CTO|CEO|Intern)\b',
            r'\b(?:Consultant|Architect|Specialist|Coordinator)\b',
        ]
        
        self.company_indicators = [
            r'(?:at|@)\s+([^,\n]+?)(?:\s*[-|,]|\s*\d{4})',
            r'Company:\s*([^,\n]+)',
        ]
        
        # Skills patterns (NFA concept - multiple paths to match skills)
        self.skill_categories = {
            'programming': [
                r'\b(?:Python|Java|JavaScript|C\+\+|C#|Go|Rust|Swift|Kotlin)\b',
                r'\b(?:HTML|CSS|SQL|NoSQL|MongoDB|PostgreSQL)\b',
            ],
            'frameworks': [
                r'\b(?:React|Angular|Vue|Django|Flask|Spring|Express)\b',
                r'\b(?:TensorFlow|PyTorch|Scikit-learn|Pandas|NumPy)\b',
            ],
            'tools': [
                r'\b(?:Git|Docker|Kubernetes|AWS|Azure|GCP)\b',
                r'\b(?:Jenkins|CI/CD|Agile|Scrum)\b',
            ],
            'soft_skills': [
                r'\b(?:Leadership|Communication|Problem.solving|Team.work)\b',
                r'\b(?:Project.management|Critical.thinking)\b',
            ]
        }
    
    def _init_section_markers(self):
        """Initialize patterns to identify resume sections."""
        self.section_markers = {
            'education': [
                r'\b(?:EDUCATION|Education|Academic|Qualifications)\b',
                r'\b(?:Educational Background|Academic Background)\b',
            ],
            'experience': [
                r'\b(?:EXPERIENCE|Experience|Employment|Work|Career)\b',
                r'\b(?:Work Experience|Professional Experience|Employment History)\b',
            ],
            'skills': [
                r'\b(?:SKILLS|Skills|Technical Skills|Core Competencies)\b',
                r'\b(?:Technologies|Expertise|Proficiencies)\b',
            ]
        }
    
    def _extract_name(self, text: str) -> str:
        """Extract name using finite automaton approach."""
        lines = text.split('\n')
        
        # State machine approach - check first few lines
        for i, line in enumerate(lines[:5]):
            line = line.strip()
            if not line:
                continue
                
            # Try each name pattern
            for pattern in self.name_patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    return match.group(1).strip()
        
        return "Name not found"
    
    def _extract_contact(self, text: str) -> Tuple[str, str]:
        """Extract email and phone using regex patterns."""
        # Email extraction
        email_match = re.search(self.email_pattern, text, re.IGNORECASE)
        email = email_match.group(0) if email_match else "Email not found"
        
        # Phone extraction
        phone = "Phone not found"
        for pattern in self.phone_patterns:
            phone_match = re.search(pattern, text)
            if phone_match:
                phone = phone_match.group(0)
                break
        
        return email, phone
    
    def _extract_education(self, text: str) -> List[EducationEntry]:
        """Extract education using CFG-like validation."""
        education_entries = []
        
        # Find education section
        education_section = self._find_section(text, 'education')
        if not education_section:
            return education_entries
        
        # Extract degrees
        degrees_found = []
        for pattern in self.degree_patterns:
            matches = re.finditer(pattern, education_section, re.IGNORECASE)
            for match in matches:
                degrees_found.append(match.group(0))
        
        # Extract institutions
        institutions_found = []
        for pattern in self.university_patterns:
            matches = re.finditer(pattern, education_section, re.IGNORECASE)
            for match in matches:
                institutions_found.append(match.group(1) if match.lastindex else match.group(0))
        
        # Extract years and GPAs
        years = re.findall(self.year_pattern, education_section)
        gpas = re.findall(self.gpa_pattern, education_section, re.IGNORECASE)
        
        # Combine extracted data (CFG validation concept)
        for i, degree in enumerate(degrees_found):
            institution = institutions_found[i] if i < len(institutions_found) else "Institution not specified"
            year = years[i] if i < len(years) else None
            gpa = gpas[i] if i < len(gpas) else None
            
            education_entries.append(EducationEntry(
                degree=degree.strip(),
                institution=institution.strip(),
                year=year,
                gpa=gpa
            ))
        
        return education_entries
    
    def _extract_experience(self, text: str) -> List[ExperienceEntry]:
        """Extract work experience using pattern matching."""
        experience_entries = []
        
        # Find experience section
        experience_section = self._find_section(text, 'experience')
        if not experience_section:
            return experience_entries
        
        # Split into potential job entries
        job_blocks = re.split(r'\n(?=[A-Z])', experience_section)
        
        for block in job_blocks:
            if len(block.strip()) < 10:  # Skip very short blocks
                continue
            
            # Extract job title
            title = "Position not specified"
            for pattern in self.job_title_patterns:
                match = re.search(pattern, block, re.IGNORECASE)
                if match:
                    title = match.group(0)
                    break
            
            # Extract company
            company = "Company not specified"
            for pattern in self.company_indicators:
                match = re.search(pattern, block, re.IGNORECASE)
                if match:
                    company = match.group(1).strip()
                    break
            
            # Extract duration - improved patterns
            duration_patterns = [
                r'(\w{3}\s+\d{4}\s*[-–]\s*\w{3}\s+\d{4})',  # Jan 2022 - Dec 2023
                r'(\w{3}\s+\d{4}\s*[-–]\s*Present)',        # Jan 2022 - Present
                r'(\d{4}\s*[-–]\s*\d{4})',                   # 2022 - 2023
                r'(\d{4}\s*[-–]\s*Present)',                 # 2022 - Present
                r'(\w{3}\s+\d{4}\s+\w{3}\s+\d{4})',        # Jan 2022 Dec 2023 (no dash)
                r'(\w{3}\s+\d{4}\s+Present)',               # Jan 2022 Present (no dash)
            ]
            
            duration = "Duration not specified"
            for pattern in duration_patterns:
                duration_match = re.search(pattern, block, re.IGNORECASE)
                if duration_match:
                    duration = duration_match.group(1).strip()
                    break
            
            # Extract description points
            description_lines = [line.strip() for line in block.split('\n') 
                               if line.strip() and not any(x in line.lower() for x in ['company:', 'position:', 'duration:'])]
            
            experience_entries.append(ExperienceEntry(
                title=title,
                company=company,
                duration=duration,
                description=description_lines[:3]  # Limit to top 3 points
            ))
        
        return experience_entries
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract skills using NFA-like multiple pattern matching."""
        skills = set()
        
        # Find skills section
        skills_section = self._find_section(text, 'skills')
        search_text = skills_section if skills_section else text
        
        # Apply NFA concept - multiple paths to find skills
        for category, patterns in self.skill_categories.items():
            for pattern in patterns:
                matches = re.finditer(pattern, search_text, re.IGNORECASE)
                for match in matches:
                    skills.add(match.group(0))
        
        # Additional skill extraction from bullet points
        skill_lines = re.findall(r'[•\-\*]\s*([^•\-\*\n]+)', search_text)
        for line in skill_lines:
            # Clean and add technical-looking terms
            cleaned = re.sub(r'[^\w\s\.\+#]', '', line).strip()
            if len(cleaned) > 2 and len(cleaned) < 30:
                skills.add(cleaned)
        
        return sorted(list(skills))
    
    def _find_section(self, text: str, section_type: str) -> Optional[str]:
        """Find and extract a specific section from resume text."""
        if section_type not in self.section_markers:
            return None
        
        patterns = self.section_markers[section_type]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                start_pos = match.start()
                
                # Find the end of this section (next major section or end of text)
                remaining_text = text[start_pos:]
                
                # Look for next section header
                next_section_patterns = []
                for other_section, other_patterns in self.section_markers.items():
                    if other_section != section_type:
                        next_section_patterns.extend(other_patterns)
                
                end_pos = len(remaining_text)
                for next_pattern in next_section_patterns:
                    next_match = re.search(next_pattern, remaining_text[100:], re.IGNORECASE)  # Skip first 100 chars
                    if next_match:
                        end_pos = min(end_pos, next_match.start() + 100)
                
                return remaining_text[:end_pos]
        
        return None
    
    def parse_resume(self, text: str) -> ParsedResume:
        """
        Main parsing function using genuine FLA concepts:
        - Finite State Automaton for section detection
        - Regular Expressions for pattern matching
        - State machine for parsing workflow
        """
        # Reset FSA for new resume
        self.section_automaton.reset()
        self.current_state = ParserState.START
        
        # Process resume through FSA line by line
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Determine input symbol for FSA
            input_symbol = self._classify_line(line)
            
            # Process through FSA
            success = self.section_automaton.process_input(input_symbol, line)
            
            if not success:
                # FSA rejected - try to recover
                continue
        
        # Process EOF symbol
        self.section_automaton.process_input(InputSymbol.END_OF_FILE)
        
        # Extract sections from FSA
        sections = self.section_automaton.get_sections()
        
        # Parse individual components using regex patterns
        name = self._extract_name(text)
        email, phone = self._extract_contact(text)
        
        # Use FSA-detected sections for better parsing
        education = self._extract_education_from_section(sections.get('education', []))
        experience = self._extract_experience_from_section(sections.get('experience', []))
        skills = self._extract_skills_from_section(sections.get('skills', []))
        
        # Fallback to full text if FSA didn't detect sections
        if not education:
            education = self._extract_education(text)
        if not experience:
            experience = self._extract_experience(text)
        if not skills:
            skills = self._extract_skills(text)
        
        self.current_state = ParserState.END
        
        return ParsedResume(
            name=name,
            email=email,
            phone=phone,
            education=education,
            experience=experience,
            skills=skills,
            raw_text=text
        )
    
    def _classify_line(self, line: str) -> InputSymbol:
        """Classify line to determine FSA input symbol."""
        line_lower = line.lower()
        
        # Check for section markers
        if any(marker in line_lower for marker_list in self.section_markers['education'] 
               for marker in [m.lower().replace('\\b', '').replace('\\b', '') for m in marker_list]):
            return InputSymbol.EDUCATION_MARKER
        
        if any(marker in line_lower for marker_list in self.section_markers['experience'] 
               for marker in [m.lower().replace('\\b', '').replace('\\b', '') for m in marker_list]):
            return InputSymbol.EXPERIENCE_MARKER
        
        if any(marker in line_lower for marker_list in self.section_markers['skills'] 
               for marker in [m.lower().replace('\\b', '').replace('\\b', '') for m in marker_list]):
            return InputSymbol.SKILLS_MARKER
        
        # Check if it looks like a name (first line, title case)
        if re.match(r'^[A-Z][a-z]+ [A-Z][a-z]+', line):
            return InputSymbol.NAME_LINE
        
        # Check for contact info
        if re.search(self.email_pattern, line) or any(re.search(p, line) for p in self.phone_patterns):
            return InputSymbol.CONTACT_INFO
        
        # Default to content line
        return InputSymbol.CONTENT_LINE
    
    def _extract_education_from_section(self, education_lines: List[str]) -> List[EducationEntry]:
        """Extract education from FSA-detected section."""
        if not education_lines:
            return []
        
        section_text = '\n'.join(education_lines)
        return self._extract_education(section_text)
    
    def _extract_experience_from_section(self, experience_lines: List[str]) -> List[ExperienceEntry]:
        """Extract experience from FSA-detected section."""
        if not experience_lines:
            return []
        
        section_text = '\n'.join(experience_lines)
        return self._extract_experience(section_text)
    
    def _extract_skills_from_section(self, skills_lines: List[str]) -> List[str]:
        """Extract skills from FSA-detected section."""
        if not skills_lines:
            return []
        
        section_text = '\n'.join(skills_lines)
        return self._extract_skills(section_text)