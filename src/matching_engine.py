"""
Matching Engine using Formal Language and Automata Concepts
Implements genuine FLA concepts: DFA for skill validation, NFA for experience paths,
CFG for qualification parsing, and FSA for matching workflow.
"""

import re
from typing import Dict, List, Tuple, Set, Any, Optional
from dataclasses import dataclass
from enum import Enum
from collections import defaultdict
from src.feature_normalizer import NormalizedProfile, NormalizedJobProfile, FeatureNormalizer
from src.qualification_grammar import QualificationGrammar
from src.resume_section_automaton import ResumeSectionAutomaton

class MatchState(Enum):
    """States for matching automaton."""
    INIT = "init"
    EDUCATION_CHECK = "education_check"
    EXPERIENCE_CHECK = "experience_check"
    SKILLS_CHECK = "skills_check"
    VALIDATION = "validation"
    SCORING = "scoring"
    COMPLETE = "complete"

class MatchResult(Enum):
    """Match validation results."""
    ACCEPT = "accept"
    REJECT = "reject"
    PARTIAL = "partial"

@dataclass
class MatchScore:
    """Comprehensive matching score structure."""
    total_score: float
    education_score: float
    experience_score: float
    technical_skills_score: float
    soft_skills_score: float
    bonus_score: float
    penalty_score: float
    confidence: float
    match_result: MatchResult
    detailed_breakdown: Dict[str, Any]

@dataclass
class RuleValidation:
    """Rule validation result."""
    rule_name: str
    passed: bool
    score_impact: float
    description: str

class MatchingEngine:
    """FLA-based matching engine for resume-job alignment using genuine automata."""
    
    def __init__(self):
        self.current_state = MatchState.INIT
        self.feature_normalizer = FeatureNormalizer()
        self.qualification_grammar = QualificationGrammar()
        self.section_automaton = ResumeSectionAutomaton()
        self._init_scoring_weights()
        self._init_validation_rules()
        self._init_skill_dfa()
        self._init_experience_nfa()
        self._init_matching_fsm()
    
    def _init_scoring_weights(self):
        """Initialize scoring weights for different components."""
        self.weights = {
            'education': 0.20,
            'experience': 0.25,
            'technical_skills': 0.35,
            'soft_skills': 0.15,
            'bonus_factors': 0.05
        }
        
        # Thresholds for match decisions
        self.thresholds = {
            'reject': 0.3,
            'partial': 0.6,
            'accept': 0.8
        }
    
    def _init_validation_rules(self):
        """Initialize rule-based validation automata."""
        
        # Education validation rules (DFA concept)
        self.education_rules = {
            'minimum_education': {
                'description': 'Candidate meets minimum education requirement',
                'weight': 1.0,
                'accept_states': ['bachelor_or_higher', 'exact_match', 'exceeds_requirement']
            },
            'relevant_field': {
                'description': 'Education field is relevant to job',
                'weight': 0.5,
                'accept_states': ['exact_field_match', 'related_field']
            }
        }
        
        # Experience validation rules (NFA concept - multiple paths)
        self.experience_rules = {
            'minimum_years': {
                'description': 'Candidate meets minimum years requirement',
                'weight': 1.0,
                'penalty_factor': 0.1  # Penalty per missing year
            },
            'relevant_experience': {
                'description': 'Experience is relevant to job domain',
                'weight': 0.7,
                'domain_bonus': 0.2
            },
            'progressive_career': {
                'description': 'Shows career progression',
                'weight': 0.3,
                'progression_indicators': ['senior', 'lead', 'manager', 'director']
            }
        }
        
        # Skills validation rules (CFG concept)
        self.skills_rules = {
            'required_skills_coverage': {
                'description': 'Coverage of required technical skills',
                'weight': 1.0,
                'minimum_coverage': 0.7
            },
            'skill_depth': {
                'description': 'Depth of skill expertise',
                'weight': 0.6,
                'expert_indicators': ['expert', 'advanced', 'proficient', '5+ years']
            },
            'skill_breadth': {
                'description': 'Breadth of skill portfolio',
                'weight': 0.4,
                'diversity_bonus': 0.1
            }
        }
    
    def _init_skill_dfa(self):
        """Initialize DFA for skill level validation."""
        from collections import defaultdict
        
        # DFA states for skill proficiency validation
        self.skill_dfa_states = {'q0', 'q1', 'q2', 'q3', 'accept', 'reject'}
        self.skill_dfa_alphabet = {'beginner', 'intermediate', 'advanced', 'expert', 'years'}
        self.skill_dfa_start = 'q0'
        self.skill_dfa_accept = {'accept'}
        
        # Transition function for skill DFA
        self.skill_dfa_transitions = {
            ('q0', 'beginner'): 'q1',
            ('q0', 'intermediate'): 'q2',
            ('q0', 'advanced'): 'q3',
            ('q0', 'expert'): 'accept',
            ('q1', 'years'): 'q2',  # Beginner + experience -> Intermediate
            ('q2', 'years'): 'q3',  # Intermediate + experience -> Advanced
            ('q3', 'years'): 'accept',  # Advanced + experience -> Expert
        }
        
        # Skill level scores
        self.skill_level_scores = {
            'q1': 0.25,  # Beginner
            'q2': 0.50,  # Intermediate
            'q3': 0.75,  # Advanced
            'accept': 1.0  # Expert
        }
    
    def _init_experience_nfa(self):
        """Initialize NFA for experience path validation (multiple valid paths)."""
        
        # NFA allows multiple paths to acceptance
        self.experience_nfa_states = {'start', 'junior', 'mid', 'senior', 'lead', 'accept'}
        self.experience_nfa_alphabet = {'0-2', '2-5', '5-8', '8+', 'leadership', 'management'}
        self.experience_nfa_start = 'start'
        self.experience_nfa_accept = {'accept'}
        
        # NFA transition function (can have multiple transitions for same input)
        self.experience_nfa_transitions = defaultdict(set)
        self.experience_nfa_transitions[('start', '0-2')].add('junior')
        self.experience_nfa_transitions[('start', '2-5')].add('mid')
        self.experience_nfa_transitions[('start', '5-8')].add('senior')
        self.experience_nfa_transitions[('start', '8+')].add('lead')
        
        self.experience_nfa_transitions[('junior', '2-5')].add('mid')
        self.experience_nfa_transitions[('mid', '5-8')].add('senior')
        self.experience_nfa_transitions[('senior', '8+')].add('lead')
        self.experience_nfa_transitions[('senior', 'leadership')].add('accept')
        self.experience_nfa_transitions[('lead', 'management')].add('accept')
        
        # Direct paths to acceptance
        self.experience_nfa_transitions[('mid', 'leadership')].add('accept')
        self.experience_nfa_transitions[('senior', '')].add('accept')  # ε-transition
        self.experience_nfa_transitions[('lead', '')].add('accept')    # ε-transition
        
        # Experience level scores
        self.experience_level_scores = {
            'junior': 0.3,
            'mid': 0.6,
            'senior': 0.8,
            'lead': 1.0,
            'accept': 1.0
        }
    
    def _init_matching_fsm(self):
        """Initialize finite state machine for matching process."""
        
        # FSM transition table for matching workflow
        self.matching_transitions = {
            (MatchState.INIT, 'start_matching'): MatchState.EDUCATION_CHECK,
            (MatchState.EDUCATION_CHECK, 'education_passed'): MatchState.EXPERIENCE_CHECK,
            (MatchState.EDUCATION_CHECK, 'education_failed'): MatchState.COMPLETE,
            (MatchState.EXPERIENCE_CHECK, 'experience_passed'): MatchState.SKILLS_CHECK,
            (MatchState.EXPERIENCE_CHECK, 'experience_failed'): MatchState.VALIDATION,
            (MatchState.SKILLS_CHECK, 'skills_passed'): MatchState.VALIDATION,
            (MatchState.SKILLS_CHECK, 'skills_failed'): MatchState.VALIDATION,
            (MatchState.VALIDATION, 'validation_complete'): MatchState.SCORING,
            (MatchState.SCORING, 'scoring_complete'): MatchState.COMPLETE,
        }
    
    def _transition_state(self, input_symbol: str) -> bool:
        """Process FSM transition based on input symbol."""
        transition_key = (self.current_state, input_symbol)
        if transition_key in self.matching_transitions:
            self.current_state = self.matching_transitions[transition_key]
            return True
        return False
    
    def _run_skill_dfa(self, skill_description: str) -> Tuple[float, str]:
        """Run DFA to determine skill proficiency level."""
        current_state = self.skill_dfa_start
        
        # Parse skill description for proficiency indicators
        skill_lower = skill_description.lower()
        inputs = []
        
        if any(word in skill_lower for word in ['expert', 'advanced', '5+ years', 'senior']):
            inputs.append('expert')
        elif any(word in skill_lower for word in ['advanced', '3+ years', 'proficient']):
            inputs.append('advanced')
        elif any(word in skill_lower for word in ['intermediate', '1-3 years', 'moderate']):
            inputs.append('intermediate')
        else:
            inputs.append('beginner')
        
        # Add years experience if mentioned
        if any(word in skill_lower for word in ['years', 'experience', 'yrs']):
            inputs.append('years')
        
        # Process inputs through DFA
        for input_symbol in inputs:
            if (current_state, input_symbol) in self.skill_dfa_transitions:
                current_state = self.skill_dfa_transitions[(current_state, input_symbol)]
        
        # Return score and final state
        score = self.skill_level_scores.get(current_state, 0.0)
        return score, current_state
    
    def _run_experience_nfa(self, experience_years: int, has_leadership: bool) -> Tuple[float, Set[str]]:
        """Run NFA to validate experience paths (multiple valid paths)."""
        current_states = {'start'}
        
        # Determine experience level input
        if experience_years >= 8:
            exp_input = '8+'
        elif experience_years >= 5:
            exp_input = '5-8'
        elif experience_years >= 2:
            exp_input = '2-5'
        else:
            exp_input = '0-2'
        
        # Process experience years
        next_states = set()
        for state in current_states:
            for next_state in self.experience_nfa_transitions.get((state, exp_input), set()):
                next_states.add(next_state)
        current_states = next_states if next_states else current_states
        
        # Process leadership if present
        if has_leadership:
            next_states = set()
            for state in current_states:
                for next_state in self.experience_nfa_transitions.get((state, 'leadership'), set()):
                    next_states.add(next_state)
                # Also process ε-transitions
                for next_state in self.experience_nfa_transitions.get((state, ''), set()):
                    next_states.add(next_state)
            current_states.update(next_states)
        
        # Calculate best score from reachable states
        best_score = max([self.experience_level_scores.get(state, 0.0) for state in current_states])
        return best_score, current_states
    
    def _parse_qualifications_with_cfg(self, job_description: str) -> List[Dict[str, Any]]:
        """Use CFG parser to extract structured qualifications."""
        return self.qualification_grammar.parse(job_description)
    
    def _validate_education(self, candidate: NormalizedProfile, job: NormalizedJobProfile) -> List[RuleValidation]:
        """Validate education using DFA approach."""
        validations = []
        
        # Rule 1: Minimum education requirement
        education_met = candidate.education_score >= job.required_education_level
        education_validation = RuleValidation(
            rule_name='minimum_education',
            passed=education_met,
            score_impact=1.0 if education_met else -0.3,
            description=f"Education: {candidate.education_score} vs required {job.required_education_level}"
        )
        validations.append(education_validation)
        
        # Rule 2: Over-qualification check
        if candidate.education_score > job.required_education_level + 1:
            over_qual_validation = RuleValidation(
                rule_name='over_qualification',
                passed=True,
                score_impact=0.1,  # Small bonus for over-qualification
                description="Candidate is over-qualified (bonus points)"
            )
            validations.append(over_qual_validation)
        
        return validations
    
    def _validate_experience(self, candidate: NormalizedProfile, job: NormalizedJobProfile) -> List[RuleValidation]:
        """Validate experience using NFA approach (multiple paths)."""
        validations = []
        
        # Rule 1: Minimum years requirement
        years_met = candidate.experience_years >= job.required_experience_years
        years_diff = candidate.experience_years - job.required_experience_years
        
        if years_met:
            score_impact = min(0.2, years_diff * 0.05)  # Bonus for extra experience
        else:
            score_impact = years_diff * 0.1  # Penalty for insufficient experience
        
        years_validation = RuleValidation(
            rule_name='minimum_years',
            passed=years_met,
            score_impact=score_impact,
            description=f"Experience: {candidate.experience_years} vs required {job.required_experience_years} years"
        )
        validations.append(years_validation)
        
        # Rule 2: Domain relevance check
        domain_overlap = len(candidate.domain_experience.intersection(
            {'web_development', 'data_science', 'machine_learning', 'mobile_development', 'devops'}
        ))
        
        domain_validation = RuleValidation(
            rule_name='domain_relevance',
            passed=domain_overlap > 0,
            score_impact=domain_overlap * 0.1,
            description=f"Relevant domain experience: {list(candidate.domain_experience)}"
        )
        validations.append(domain_validation)
        
        return validations
    
    def _validate_skills(self, candidate: NormalizedProfile, job: NormalizedJobProfile) -> List[RuleValidation]:
        """Validate skills using CFG approach."""
        validations = []
        
        # Rule 1: Required skills coverage
        required_coverage = self.feature_normalizer.calculate_skill_overlap(
            candidate.technical_skills, job.required_technical_skills
        )
        
        skills_validation = RuleValidation(
            rule_name='required_skills_coverage',
            passed=required_coverage >= 0.7,
            score_impact=required_coverage - 0.5,  # Base score adjustment
            description=f"Required skills coverage: {required_coverage:.2f}"
        )
        validations.append(skills_validation)
        
        # Rule 2: Soft skills evaluation
        soft_skills_coverage = self.feature_normalizer.calculate_skill_overlap(
            candidate.soft_skills, job.soft_skills
        )
        
        soft_skills_validation = RuleValidation(
            rule_name='soft_skills',
            passed=soft_skills_coverage >= 0.5,
            score_impact=soft_skills_coverage * 0.3,
            description=f"Soft skills coverage: {soft_skills_coverage:.2f}"
        )
        validations.append(soft_skills_validation)
        
        # Rule 3: Skill breadth bonus
        skill_breadth = len(candidate.normalized_skills)
        breadth_bonus = min(0.15, skill_breadth * 0.01)  # Cap bonus at 0.15
        
        breadth_validation = RuleValidation(
            rule_name='skill_breadth',
            passed=True,
            score_impact=breadth_bonus,
            description=f"Skill breadth bonus: {skill_breadth} skills"
        )
        validations.append(breadth_validation)
        
        return validations
    
    def _apply_grammar_validation(self, candidate: NormalizedProfile, job: NormalizedJobProfile) -> float:
        """Apply context-free grammar validation using CFG parser."""
        grammar_score = 0.0
        
        # Use CFG to parse candidate profile text
        if hasattr(candidate.raw_resume, 'raw_text') and candidate.raw_resume.raw_text:
            profile_text = candidate.raw_resume.raw_text
            cfg_results = self.qualification_grammar.parse(profile_text)
            
            # Award points for structured qualifications found
            grammar_score = len(cfg_results) * 0.03  # 0.03 per structured qualification
        
        return min(0.2, grammar_score)  # Cap grammar bonus
    
    def _calculate_component_scores(self, validations: List[RuleValidation], 
                                  candidate: NormalizedProfile, 
                                  job: NormalizedJobProfile) -> Dict[str, float]:
        """Calculate individual component scores."""
        
        # Base scores
        education_score = 0.5  # Neutral start
        experience_score = 0.5
        technical_skills_score = 0.5
        soft_skills_score = 0.5
        bonus_score = 0.0
        penalty_score = 0.0
        
        # Apply validation results
        for validation in validations:
            if validation.rule_name in ['minimum_education', 'over_qualification']:
                education_score += validation.score_impact
            elif validation.rule_name in ['minimum_years', 'domain_relevance']:
                experience_score += validation.score_impact
            elif validation.rule_name in ['required_skills_coverage', 'skill_breadth']:
                technical_skills_score += validation.score_impact
            elif validation.rule_name == 'soft_skills':
                soft_skills_score += validation.score_impact
            
            # Track bonuses and penalties
            if validation.score_impact > 0:
                bonus_score += validation.score_impact
            else:
                penalty_score += abs(validation.score_impact)
        
        # Apply grammar validation
        grammar_bonus = self._apply_grammar_validation(candidate, job)
        bonus_score += grammar_bonus
        
        # Normalize scores to 0-1 range
        scores = {
            'education': max(0.0, min(1.0, education_score)),
            'experience': max(0.0, min(1.0, experience_score)),
            'technical_skills': max(0.0, min(1.0, technical_skills_score)),
            'soft_skills': max(0.0, min(1.0, soft_skills_score)),
            'bonus': max(0.0, min(0.5, bonus_score)),
            'penalty': max(0.0, min(0.5, penalty_score))
        }
        
        return scores
    
    def _calculate_confidence(self, scores: Dict[str, float], validations: List[RuleValidation]) -> float:
        """Calculate confidence score based on validation results."""
        
        # Base confidence from score consistency
        score_variance = sum((score - 0.5) ** 2 for score in scores.values() if score <= 1.0) / len(scores)
        base_confidence = max(0.3, 1.0 - score_variance)
        
        # Adjust based on validation results
        passed_validations = sum(1 for v in validations if v.passed)
        total_validations = len(validations)
        
        validation_confidence = passed_validations / total_validations if total_validations > 0 else 0.5
        
        # Combine confidences
        final_confidence = (base_confidence + validation_confidence) / 2
        
        return max(0.0, min(1.0, final_confidence))
    
    def _determine_match_result(self, total_score: float) -> MatchResult:
        """Determine final match result using threshold automaton."""
        
        if total_score >= self.thresholds['accept']:
            return MatchResult.ACCEPT
        elif total_score >= self.thresholds['partial']:
            return MatchResult.PARTIAL
        else:
            return MatchResult.REJECT
    
    def compute_match_score(self, candidate: NormalizedProfile, job: NormalizedJobProfile) -> MatchScore:
        """
        Main matching function using genuine FLA concepts:
        - FSM for workflow control
        - DFA for skill proficiency validation
        - NFA for experience path validation
        - CFG for qualification parsing
        """
        
        # 1. Initialize Finite State Machine
        self.current_state = MatchState.INIT
        self._transition_state('start_matching')
        
        # 2. Education Check (DFA approach)
        education_validations = self._validate_education(candidate, job)
        education_passed = all(v.passed for v in education_validations if v.rule_name == 'minimum_education')
        transition_signal = 'education_passed' if education_passed else 'education_failed'
        self._transition_state(transition_signal)
        
        # 3. Experience Check (NFA approach - multiple valid paths)
        has_leadership = False
        if hasattr(candidate, 'raw_resume') and candidate.raw_resume and candidate.raw_resume.experience:
            has_leadership = any('lead' in exp.title.lower() or 'manager' in exp.title.lower() or 
                               'senior' in exp.title.lower() or 'director' in exp.title.lower()
                               for exp in candidate.raw_resume.experience)
        
        # Run experience NFA
        exp_score, exp_states = self._run_experience_nfa(candidate.experience_years, has_leadership)
        experience_validations = self._validate_experience(candidate, job)
        
        # Add NFA results to validations
        nfa_validation = RuleValidation(
            rule_name='experience_nfa_path',
            passed='accept' in exp_states,
            score_impact=exp_score * 0.2,
            description=f"NFA Experience Path Analysis: {exp_states}, Score: {exp_score:.2f}"
        )
        experience_validations.append(nfa_validation)
        
        experience_passed = exp_score >= 0.5
        transition_signal = 'experience_passed' if experience_passed else 'experience_failed'
        self._transition_state(transition_signal)
        
        # 4. Skills Check (DFA + CFG approach)
        skills_validations = self._validate_skills(candidate, job)
        
        # Run skill DFA for each technical skill
        skill_scores = []
        for skill in candidate.technical_skills:
            skill_score, skill_state = self._run_skill_dfa(skill)
            skill_scores.append(skill_score)
            
            dfa_validation = RuleValidation(
                rule_name=f'skill_dfa_{skill.replace(" ", "_")}',
                passed=skill_state in self.skill_dfa_accept,
                score_impact=skill_score * 0.1,
                description=f"DFA Skill Analysis for '{skill}': {skill_state}, Score: {skill_score:.2f}"
            )
            skills_validations.append(dfa_validation)
        
        # Use CFG to parse job qualifications
        job_text = f"{job.title} requires {job.required_experience_years} years experience"
        cfg_qualifications = self._parse_qualifications_with_cfg(job_text)
        
        cfg_validation = RuleValidation(
            rule_name='cfg_qualification_parsing',
            passed=len(cfg_qualifications) > 0,
            score_impact=0.05 * len(cfg_qualifications),
            description=f"CFG parsed {len(cfg_qualifications)} qualification patterns"
        )
        skills_validations.append(cfg_validation)
        
        skills_passed = sum(skill_scores) / len(skill_scores) >= 0.5 if skill_scores else False
        transition_signal = 'skills_passed' if skills_passed else 'skills_failed'
        self._transition_state(transition_signal)
        
        # 5. Validation Phase
        self._transition_state('validation_complete')
        
        # Combine all validations
        all_validations = education_validations + experience_validations + skills_validations
        
        # 6. Scoring Phase
        self._transition_state('scoring_complete')
        
        # Calculate component scores using FLA results
        component_scores = self._calculate_component_scores(all_validations, candidate, job)
        
        # Enhanced scoring with FLA contributions
        fla_bonus = 0.0
        fla_bonus += exp_score * 0.1  # NFA contribution
        fla_bonus += (sum(skill_scores) / len(skill_scores) if skill_scores else 0) * 0.1  # DFA contribution
        fla_bonus += len(cfg_qualifications) * 0.02  # CFG contribution
        
        component_scores['bonus'] += fla_bonus
        
        # Calculate weighted total score
        total_score = (
            component_scores['education'] * self.weights['education'] +
            component_scores['experience'] * self.weights['experience'] +
            component_scores['technical_skills'] * self.weights['technical_skills'] +
            component_scores['soft_skills'] * self.weights['soft_skills'] +
            component_scores['bonus'] * self.weights['bonus_factors'] -
            component_scores['penalty'] * 0.1
        )
        
        total_score = max(0.0, min(1.0, total_score))
        
        # Calculate confidence with FLA state information
        confidence = self._calculate_confidence(component_scores, all_validations)
        
        # Determine match result
        match_result = self._determine_match_result(total_score)
        
        # Transition to complete
        self._transition_state(MatchState.COMPLETE)
        
        # Get matching features for detailed breakdown
        matching_features = self.feature_normalizer.get_matching_features(candidate, job)
        
        # Create detailed breakdown
        detailed_breakdown = {
            'validations': [
                {
                    'rule': v.rule_name,
                    'passed': v.passed,
                    'impact': v.score_impact,
                    'description': v.description
                }
                for v in all_validations
            ],
            'component_scores': component_scores,
            'matching_features': matching_features,
            'weights_used': self.weights,
            'automaton_states': [
                'EDUCATION_CHECK',
                'EXPERIENCE_CHECK', 
                'SKILLS_CHECK',
                'SCORING',
                'COMPLETE'
            ]
        }
        
        return MatchScore(
            total_score=total_score,
            education_score=component_scores['education'],
            experience_score=component_scores['experience'],
            technical_skills_score=component_scores['technical_skills'],
            soft_skills_score=component_scores['soft_skills'],
            bonus_score=component_scores['bonus'],
            penalty_score=component_scores['penalty'],
            confidence=confidence,
            match_result=match_result,
            detailed_breakdown=detailed_breakdown
        )
    
    def batch_match(self, candidates: List[NormalizedProfile], 
                   job: NormalizedJobProfile) -> List[Tuple[NormalizedProfile, MatchScore]]:
        """
        Perform batch matching for multiple candidates.
        
        Args:
            candidates: List of normalized candidate profiles
            job: Normalized job profile
            
        Returns:
            List of (candidate, match_score) tuples
        """
        results = []
        
        for candidate in candidates:
            # Reset state for each candidate
            self.current_state = MatchState.INIT
            
            match_score = self.compute_match_score(candidate, job)
            results.append((candidate, match_score))
        
        return results
    
    def explain_match(self, match_score: MatchScore) -> str:
        """
        Generate human-readable explanation of match result.
        
        Args:
            match_score: Match score object
            
        Returns:
            Formatted explanation string
        """
        explanation = f"""
Match Result: {match_score.match_result.value.upper()}
Total Score: {match_score.total_score:.2f}
Confidence: {match_score.confidence:.2f}

Component Breakdown:
- Education: {match_score.education_score:.2f}
- Experience: {match_score.experience_score:.2f}
- Technical Skills: {match_score.technical_skills_score:.2f}
- Soft Skills: {match_score.soft_skills_score:.2f}
- Bonus Points: {match_score.bonus_score:.2f}
- Penalty Points: {match_score.penalty_score:.2f}

Validation Results:
"""
        
        for validation in match_score.detailed_breakdown['validations']:
            status = "✓" if validation['passed'] else "✗"
            explanation += f"{status} {validation['description']} (Impact: {validation['impact']:+.2f})\n"
        
        # Add matching skills info
        matching_features = match_score.detailed_breakdown['matching_features']
        explanation += f"\nSkills Analysis:\n"
        explanation += f"- Matching Skills: {len(matching_features['matching_skills'])} skills\n"
        explanation += f"- Missing Skills: {len(matching_features['missing_skills'])} skills\n"
        explanation += f"- Extra Skills: {len(matching_features['extra_skills'])} skills\n"
        
        return explanation