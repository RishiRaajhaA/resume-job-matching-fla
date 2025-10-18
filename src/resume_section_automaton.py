"""
True Finite State Automaton for Resume Section Detection
Implements proper FSA with transition table and acceptance criteria.
"""

from enum import Enum
from typing import Dict, Tuple, Set, List

class SectionState(Enum):
    START = "start"
    HEADER = "header"
    EDUCATION = "education"
    EXPERIENCE = "experience"
    SKILLS = "skills"
    PROJECTS = "projects"
    ACCEPT = "accept"
    REJECT = "reject"

class InputSymbol(Enum):
    NAME_LINE = "name_line"
    CONTACT_INFO = "contact_info"
    EDUCATION_MARKER = "education_marker"
    EXPERIENCE_MARKER = "experience_marker"
    SKILLS_MARKER = "skills_marker"
    PROJECTS_MARKER = "projects_marker"
    CONTENT_LINE = "content_line"
    END_OF_FILE = "eof"

class ResumeSectionAutomaton:
    """Finite State Automaton for detecting resume sections."""
    
    def __init__(self):
        self.states = {state for state in SectionState}
        self.alphabet = {symbol for symbol in InputSymbol}
        self.current_state = SectionState.START
        self.accept_states = {SectionState.ACCEPT}
        
        # Transition function: (current_state, input) -> next_state
        self.transitions = {
            (SectionState.START, InputSymbol.NAME_LINE): SectionState.HEADER,
            (SectionState.HEADER, InputSymbol.CONTACT_INFO): SectionState.HEADER,
            (SectionState.HEADER, InputSymbol.EDUCATION_MARKER): SectionState.EDUCATION,
            (SectionState.HEADER, InputSymbol.EXPERIENCE_MARKER): SectionState.EXPERIENCE,
            (SectionState.HEADER, InputSymbol.SKILLS_MARKER): SectionState.SKILLS,
            
            (SectionState.EDUCATION, InputSymbol.CONTENT_LINE): SectionState.EDUCATION,
            (SectionState.EDUCATION, InputSymbol.EXPERIENCE_MARKER): SectionState.EXPERIENCE,
            (SectionState.EDUCATION, InputSymbol.SKILLS_MARKER): SectionState.SKILLS,
            (SectionState.EDUCATION, InputSymbol.END_OF_FILE): SectionState.ACCEPT,
            
            (SectionState.EXPERIENCE, InputSymbol.CONTENT_LINE): SectionState.EXPERIENCE,
            (SectionState.EXPERIENCE, InputSymbol.SKILLS_MARKER): SectionState.SKILLS,
            (SectionState.EXPERIENCE, InputSymbol.PROJECTS_MARKER): SectionState.PROJECTS,
            (SectionState.EXPERIENCE, InputSymbol.END_OF_FILE): SectionState.ACCEPT,
            
            (SectionState.SKILLS, InputSymbol.CONTENT_LINE): SectionState.SKILLS,
            (SectionState.SKILLS, InputSymbol.PROJECTS_MARKER): SectionState.PROJECTS,
            (SectionState.SKILLS, InputSymbol.END_OF_FILE): SectionState.ACCEPT,
            
            (SectionState.PROJECTS, InputSymbol.CONTENT_LINE): SectionState.PROJECTS,
            (SectionState.PROJECTS, InputSymbol.END_OF_FILE): SectionState.ACCEPT,
        }
        
        self.section_content = {
            SectionState.EDUCATION: [],
            SectionState.EXPERIENCE: [],
            SectionState.SKILLS: [],
            SectionState.PROJECTS: []
        }
    
    def process_input(self, symbol: InputSymbol, content: str = "") -> bool:
        """Process input symbol and transition to next state."""
        transition_key = (self.current_state, symbol)
        
        if transition_key in self.transitions:
            # Store content for current section
            if self.current_state in self.section_content and content:
                self.section_content[self.current_state].append(content)
            
            # Transition to next state
            self.current_state = self.transitions[transition_key]
            return True
        else:
            # No valid transition - reject
            self.current_state = SectionState.REJECT
            return False
    
    def is_accepted(self) -> bool:
        """Check if current state is an accept state."""
        return self.current_state in self.accept_states
    
    def reset(self):
        """Reset automaton to initial state."""
        self.current_state = SectionState.START
        for section in self.section_content:
            self.section_content[section] = []
    
    def get_sections(self) -> Dict[str, List[str]]:
        """Get extracted section content."""
        return {
            'education': self.section_content[SectionState.EDUCATION],
            'experience': self.section_content[SectionState.EXPERIENCE],
            'skills': self.section_content[SectionState.SKILLS],
            'projects': self.section_content[SectionState.PROJECTS]
        }