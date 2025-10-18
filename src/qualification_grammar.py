"""
Context-Free Grammar Parser for Job Qualifications
Implements actual CFG parsing using recursive descent parser.
"""

from typing import List, Dict, Optional, Union
from dataclasses import dataclass
from enum import Enum

class TokenType(Enum):
    DEGREE = "DEGREE"
    FIELD = "FIELD"
    YEARS = "YEARS"
    EXPERIENCE = "EXPERIENCE"
    SKILL = "SKILL"
    LEVEL = "LEVEL"
    IN = "IN"
    WITH = "WITH"
    OF = "OF"
    PLUS = "PLUS"
    COMMA = "COMMA"
    EOF = "EOF"

@dataclass
class Token:
    type: TokenType
    value: str
    position: int

@dataclass
class QualificationNode:
    type: str
    value: str
    children: List['QualificationNode'] = None

class QualificationGrammar:
    """
    Context-Free Grammar for Job Qualifications:
    
    S -> Qualification | Qualification S
    Qualification -> Education | Experience | Skill
    Education -> Degree IN Field | Degree OF Field
    Experience -> Years PLUS? YEARS EXPERIENCE WITH? Field
    Skill -> SKILL LEVEL? | Field SKILL
    Degree -> BACHELOR | MASTER | PHD
    Field -> IDENTIFIER | IDENTIFIER Field
    Years -> NUMBER
    Level -> BEGINNER | INTERMEDIATE | ADVANCED | EXPERT
    """
    
    def __init__(self):
        self.tokens = []
        self.current = 0
        
        # Token patterns
        self.degree_patterns = {
            'bachelor', 'bachelors', 'bs', 'ba', 'btech', 'bsc',
            'master', 'masters', 'ms', 'ma', 'mtech', 'msc', 'mba',
            'phd', 'ph.d', 'doctorate', 'doctoral'
        }
        
        self.skill_levels = {
            'beginner', 'basic', 'novice',
            'intermediate', 'moderate',
            'advanced', 'proficient', 'expert', 'senior'
        }
        
        self.experience_words = {
            'experience', 'years', 'year', 'yrs', 'yr'
        }
    
    def tokenize(self, text: str) -> List[Token]:
        """Convert text into tokens for parsing."""
        import re
        
        tokens = []
        words = re.findall(r'\w+|\+|,', text.lower())
        
        for i, word in enumerate(words):
            if word in self.degree_patterns:
                tokens.append(Token(TokenType.DEGREE, word, i))
            elif word.isdigit():
                tokens.append(Token(TokenType.YEARS, word, i))
            elif word == '+':
                tokens.append(Token(TokenType.PLUS, word, i))
            elif word == ',':
                tokens.append(Token(TokenType.COMMA, word, i))
            elif word in ['in', 'of']:
                tokens.append(Token(TokenType.IN if word == 'in' else TokenType.OF, word, i))
            elif word in ['with']:
                tokens.append(Token(TokenType.WITH, word, i))
            elif word in self.experience_words:
                tokens.append(Token(TokenType.EXPERIENCE, word, i))
            elif word in self.skill_levels:
                tokens.append(Token(TokenType.LEVEL, word, i))
            else:
                # Default to field or skill
                tokens.append(Token(TokenType.FIELD, word, i))
        
        tokens.append(Token(TokenType.EOF, '', len(words)))
        return tokens
    
    def parse(self, text: str) -> List[QualificationNode]:
        """Parse text using CFG rules."""
        self.tokens = self.tokenize(text)
        self.current = 0
        
        qualifications = []
        while not self._is_at_end():
            qual = self._parse_qualification()
            if qual:
                qualifications.append(qual)
            else:
                self._advance()  # Skip unrecognized tokens
        
        return qualifications
    
    def _parse_qualification(self) -> Optional[QualificationNode]:
        """Parse: Qualification -> Education | Experience | Skill"""
        
        # Try Education pattern
        education = self._parse_education()
        if education:
            return education
        
        # Try Experience pattern
        experience = self._parse_experience()
        if experience:
            return experience
        
        # Try Skill pattern
        skill = self._parse_skill()
        if skill:
            return skill
        
        return None
    
    def _parse_education(self) -> Optional[QualificationNode]:
        """Parse: Education -> Degree IN Field | Degree OF Field"""
        if not self._check(TokenType.DEGREE):
            return None
        
        degree_token = self._advance()
        
        if self._check(TokenType.IN) or self._check(TokenType.OF):
            connector = self._advance()
            field = self._parse_field()
            
            if field:
                return QualificationNode(
                    type="education",
                    value=f"{degree_token.value} {connector.value} {field.value}",
                    children=[
                        QualificationNode("degree", degree_token.value),
                        field
                    ]
                )
        
        # Just degree without field
        return QualificationNode(
            type="education",
            value=degree_token.value,
            children=[QualificationNode("degree", degree_token.value)]
        )
    
    def _parse_experience(self) -> Optional[QualificationNode]:
        """Parse: Experience -> Years PLUS? YEARS EXPERIENCE WITH? Field"""
        if not self._check(TokenType.YEARS):
            return None
        
        years_token = self._advance()
        
        # Optional plus
        plus = ""
        if self._check(TokenType.PLUS):
            plus = self._advance().value
        
        # Look for experience keyword
        if not self._check(TokenType.EXPERIENCE):
            return None
        
        experience_token = self._advance()
        
        # Optional 'with'
        if self._check(TokenType.WITH):
            self._advance()
        
        # Optional field
        field = self._parse_field()
        
        experience_text = f"{years_token.value}{plus} {experience_token.value}"
        if field:
            experience_text += f" with {field.value}"
        
        return QualificationNode(
            type="experience",
            value=experience_text,
            children=[
                QualificationNode("years", years_token.value + plus),
                field if field else None
            ]
        )
    
    def _parse_skill(self) -> Optional[QualificationNode]:
        """Parse: Skill -> SKILL LEVEL? | Field SKILL"""
        if self._check(TokenType.FIELD):
            skill_token = self._advance()
            
            level = None
            if self._check(TokenType.LEVEL):
                level = self._advance()
            
            return QualificationNode(
                type="skill",
                value=f"{skill_token.value}{' ' + level.value if level else ''}",
                children=[
                    QualificationNode("skill_name", skill_token.value),
                    QualificationNode("level", level.value) if level else None
                ]
            )
        
        return None
    
    def _parse_field(self) -> Optional[QualificationNode]:
        """Parse: Field -> IDENTIFIER | IDENTIFIER Field"""
        if not self._check(TokenType.FIELD):
            return None
        
        field_parts = []
        while self._check(TokenType.FIELD):
            field_parts.append(self._advance().value)
        
        return QualificationNode(
            type="field",
            value=" ".join(field_parts)
        )
    
    def _check(self, token_type: TokenType) -> bool:
        """Check if current token matches type."""
        if self._is_at_end():
            return False
        return self._peek().type == token_type
    
    def _advance(self) -> Token:
        """Consume and return current token."""
        if not self._is_at_end():
            self.current += 1
        return self._previous()
    
    def _is_at_end(self) -> bool:
        """Check if at end of tokens."""
        return self._peek().type == TokenType.EOF
    
    def _peek(self) -> Token:
        """Get current token without consuming."""
        return self.tokens[self.current]
    
    def _previous(self) -> Token:
        """Get previous token."""
        return self.tokens[self.current - 1]

# Example usage and testing
if __name__ == "__main__":
    grammar = QualificationGrammar()
    
    test_cases = [
        "Bachelor in Computer Science",
        "5+ years experience with Python",
        "Master of Engineering",
        "3 years experience",
        "Advanced Python skills",
        "PhD in Machine Learning"
    ]
    
    for test in test_cases:
        print(f"\nParsing: '{test}'")
        qualifications = grammar.parse(test)
        for qual in qualifications:
            print(f"  Type: {qual.type}, Value: {qual.value}")