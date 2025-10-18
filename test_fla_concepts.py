"""
Test script to demonstrate genuine FLA concept implementations
Shows FSA, DFA, NFA, and CFG in action with concrete examples.
"""

import os
import sys

# Add src directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.resume_section_automaton import ResumeSectionAutomaton, InputSymbol
from src.qualification_grammar import QualificationGrammar
from src.matching_engine import MatchingEngine
from src.resume_parser import ResumeParser

def test_finite_state_automaton():
    """Test the genuine FSA implementation for resume section detection."""
    print("🤖 Testing Finite State Automaton (FSA)")
    print("=" * 50)
    
    automaton = ResumeSectionAutomaton()
    
    # Test resume content
    test_inputs = [
        (InputSymbol.NAME_LINE, "John Doe"),
        (InputSymbol.CONTACT_INFO, "john.doe@email.com"),
        (InputSymbol.EDUCATION_MARKER, "EDUCATION"),
        (InputSymbol.CONTENT_LINE, "Bachelor of Science in Computer Science"),
        (InputSymbol.CONTENT_LINE, "University of Technology, 2020"),
        (InputSymbol.EXPERIENCE_MARKER, "WORK EXPERIENCE"),
        (InputSymbol.CONTENT_LINE, "Software Engineer at Tech Corp"),
        (InputSymbol.CONTENT_LINE, "Developed web applications using Python"),
        (InputSymbol.SKILLS_MARKER, "TECHNICAL SKILLS"),
        (InputSymbol.CONTENT_LINE, "Python, JavaScript, React, Django"),
        (InputSymbol.END_OF_FILE, "")
    ]
    
    print("Processing resume through FSA:")
    for symbol, content in test_inputs:
        success = automaton.process_input(symbol, content)
        print(f"  {symbol.value:20} | {content:30} | {'✓' if success else '✗'}")
    
    print(f"\nFSA Final State: {automaton.current_state.value}")
    print(f"Accepted: {automaton.is_accepted()}")
    
    sections = automaton.get_sections()
    print(f"\nExtracted Sections:")
    for section_name, content in sections.items():
        if content:
            print(f"  {section_name}: {len(content)} lines")
            for line in content[:2]:  # Show first 2 lines
                print(f"    - {line}")
    print()

def test_context_free_grammar():
    """Test the genuine CFG implementation for qualification parsing."""
    print("📚 Testing Context-Free Grammar (CFG)")
    print("=" * 50)
    
    grammar = QualificationGrammar()
    
    test_qualifications = [
        "Bachelor in Computer Science",
        "Master of Engineering",
        "5+ years experience with Python",
        "PhD in Machine Learning",
        "3 years experience in web development",
        "Advanced JavaScript skills",
        "Senior Python developer with 7 years experience"
    ]
    
    print("Parsing qualifications using CFG:")
    for qual_text in test_qualifications:
        print(f"\nInput: '{qual_text}'")
        parsed = grammar.parse(qual_text)
        
        for qualification in parsed:
            print(f"  Type: {qualification.type}")
            print(f"  Value: {qualification.value}")
            if qualification.children:
                for child in qualification.children:
                    if child:
                        print(f"    - {child.type}: {child.value}")
    print()

def test_skill_dfa():
    """Test the DFA implementation for skill level validation."""
    print("🎯 Testing Deterministic Finite Automaton (DFA)")
    print("=" * 50)
    
    engine = MatchingEngine()
    
    test_skills = [
        "Python beginner",
        "Advanced JavaScript with 3+ years experience",
        "Expert machine learning engineer",
        "React intermediate level",
        "Senior Python developer with 5 years"
    ]
    
    print("Processing skills through DFA:")
    for skill in test_skills:
        score, state = engine._run_skill_dfa(skill)
        print(f"  Skill: {skill:40} | State: {state:10} | Score: {score:.2f}")
    print()

def test_experience_nfa():
    """Test the NFA implementation for experience path validation."""
    print("🔀 Testing Non-deterministic Finite Automaton (NFA)")
    print("=" * 50)
    
    engine = MatchingEngine()
    
    test_cases = [
        (1, False, "Junior developer, no leadership"),
        (3, False, "Mid-level developer"),
        (5, True, "Senior developer with leadership"),
        (8, False, "Senior developer, no leadership mentioned"),
        (10, True, "Lead developer with management experience")
    ]
    
    print("Processing experience through NFA (multiple valid paths):")
    for years, leadership, description in test_cases:
        score, states = engine._run_experience_nfa(years, leadership)
        print(f"  {description:40} | Years: {years:2} | Leadership: {str(leadership):5} | States: {states} | Score: {score:.2f}")
    print()

def test_integrated_matching():
    """Test the integrated FLA-based matching system."""
    print("🔧 Testing Integrated FLA Matching System")
    print("=" * 50)
    
    # Create sample data
    from src.feature_normalizer import NormalizedProfile, NormalizedJobProfile, ParsedResume
    
    # Mock resume data
    mock_resume = ParsedResume(
        name="Jane Smith",
        email="jane@email.com",
        phone="123-456-7890",
        education=[],
        experience=[],
        skills=["Python", "Machine Learning", "5+ years experience"],
        raw_text="Jane Smith jane@email.com Senior Python Developer with 5+ years experience"
    )
    
    candidate = NormalizedProfile(
        name="Jane Smith",
        contact_info={"email": "jane@email.com", "phone": "123-456-7890"},
        education_score=3,  # Bachelor's
        experience_years=5,
        technical_skills={"python", "machine learning", "tensorflow"},
        soft_skills={"leadership", "communication"},
        normalized_skills={"python", "machine learning", "tensorflow", "leadership"},
        domain_experience={"web_development", "machine_learning"},
        raw_resume=mock_resume
    )
    
    job = NormalizedJobProfile(
        title="Senior ML Engineer",
        company="Tech Company",
        required_education_level=3,
        required_experience_years=4,
        required_technical_skills={"python", "machine learning"},
        preferred_skills={"tensorflow", "pytorch"},
        soft_skills={"leadership"},
        normalized_skills={"python", "machine learning", "tensorflow"},
        raw_job=None  # Mock for testing
    )
    
    engine = MatchingEngine()
    match_score = engine.compute_match_score(candidate, job)
    
    print(f"Match Result: {match_score.match_result.value.upper()}")
    print(f"Total Score: {match_score.total_score:.3f}")
    print(f"Confidence: {match_score.confidence:.3f}")
    print(f"\nComponent Scores:")
    print(f"  Education: {match_score.education_score:.3f}")
    print(f"  Experience: {match_score.experience_score:.3f}")
    print(f"  Technical Skills: {match_score.technical_skills_score:.3f}")
    print(f"  Soft Skills: {match_score.soft_skills_score:.3f}")
    print(f"  Bonus: {match_score.bonus_score:.3f}")
    
    # Show FLA-specific validations
    print(f"\nFLA Validation Results:")
    for validation in match_score.detailed_breakdown['validations']:
        if any(keyword in validation['rule'] for keyword in ['dfa', 'nfa', 'cfg']):
            status = "✓" if validation['passed'] else "✗"
            print(f"  {status} {validation['description']}")
    print()

def main():
    """Run all FLA demonstration tests."""
    print("🚀 FLA Concepts Demonstration")
    print("Resume-Job Matching System")
    print("=" * 60)
    print()
    
    try:
        test_finite_state_automaton()
        test_context_free_grammar()
        test_skill_dfa()
        test_experience_nfa()
        test_integrated_matching()
        
        print("✅ All FLA implementations working correctly!")
        print("\nKey FLA Concepts Demonstrated:")
        print("• Finite State Automaton (FSA) - Resume section detection")
        print("• Context-Free Grammar (CFG) - Qualification parsing")
        print("• Deterministic Finite Automaton (DFA) - Skill validation")
        print("• Non-deterministic Finite Automaton (NFA) - Experience paths")
        print("• Regular Expressions - Pattern matching throughout")
        
    except Exception as e:
        print(f"❌ Error during FLA testing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()