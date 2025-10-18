"""
Ranking & Output Generation Module
Ranks candidates based on scores and rule satisfaction,
generates recruiter-friendly reports with detailed match explanations.
"""

import json
from datetime import datetime
from typing import List, Dict, Tuple, Any
from dataclasses import dataclass, asdict
from src.feature_normalizer import NormalizedProfile, NormalizedJobProfile
from src.matching_engine import MatchScore, MatchResult, MatchingEngine

@dataclass
class RankedCandidate:
    """Ranked candidate with detailed information."""
    rank: int
    candidate: NormalizedProfile
    match_score: MatchScore
    recommendation: str
    key_strengths: List[str]
    areas_for_improvement: List[str]
    hiring_notes: str

@dataclass
class MatchingReport:
    """Complete matching report structure."""
    job_title: str
    company: str
    total_candidates: int
    analysis_timestamp: str
    ranked_candidates: List[RankedCandidate]
    summary_statistics: Dict[str, Any]
    recommendations: List[str]

class RankingEngine:
    """Generates candidate rankings and recruiter reports."""
    
    def __init__(self):
        self.matching_engine = MatchingEngine()
        self._init_recommendation_templates()
    
    def _init_recommendation_templates(self):
        """Initialize recommendation templates for different match results."""
        # Use string values instead of enum objects as keys to avoid issues
        self.recommendation_templates = {
            'accept': {
                'high_score': "Excellent candidate - highly recommended for immediate interview",
                'medium_score': "Strong candidate - recommended for interview",
                'default': "Good fit - consider for interview"
            },
            'partial': {
                'high_score': "Promising candidate with some gaps - consider for interview with skill assessment",
                'medium_score': "Decent fit with development potential - consider for junior position",
                'default': "Partial match - may need additional training"
            },
            'reject': {
                'default': "Not a suitable match for this position",
                'near_miss': "Close but doesn't meet minimum requirements",
                'far_miss': "Significant gaps in required qualifications"
            }
        }
    
    def _generate_recommendation(self, match_score: MatchScore) -> str:
        """Generate hiring recommendation based on match score."""
        # Use the enum's string value for dictionary lookup
        result_key = match_score.match_result.value  # This gets 'accept', 'partial', or 'reject'
        templates = self.recommendation_templates[result_key]
        
        if result_key == 'reject':
            if match_score.total_score >= 0.25:
                return templates['near_miss']
            else:
                return templates['far_miss']
        else:
            if match_score.total_score >= 0.85:
                return templates.get('high_score', templates['default'])
            elif match_score.total_score >= 0.65:
                return templates.get('medium_score', templates['default'])
            else:
                return templates['default']
    
    def _identify_key_strengths(self, candidate: NormalizedProfile, 
                              match_score: MatchScore) -> List[str]:
        """Identify candidate's key strengths based on matching analysis."""
        strengths = []
        
        # Education strengths
        if match_score.education_score >= 0.8:
            if candidate.education_score >= 3:
                strengths.append("Advanced degree holder")
            strengths.append("Strong educational background")
        
        # Experience strengths
        if match_score.experience_score >= 0.8:
            strengths.append(f"Extensive experience ({candidate.experience_years} years)")
            
        if candidate.domain_experience:
            strengths.append(f"Relevant domain experience: {', '.join(candidate.domain_experience)}")
        
        # Skills strengths
        matching_features = match_score.detailed_breakdown['matching_features']
        
        if matching_features['required_skills_overlap'] >= 0.8:
            strengths.append("Excellent match for required technical skills")
        
        if matching_features['soft_skills_overlap'] >= 0.7:
            strengths.append("Strong soft skills alignment")
        
        if len(matching_features['extra_skills']) > 3:
            strengths.append("Brings additional valuable skills beyond requirements")
        
        # High-value skills
        high_value_skills = {
            'machine_learning', 'aws', 'kubernetes', 'leadership', 
            'project_management', 'python', 'react'
        }
        
        candidate_high_value = candidate.normalized_skills.intersection(high_value_skills)
        if candidate_high_value:
            strengths.append(f"High-demand skills: {', '.join(candidate_high_value)}")
        
        return strengths[:5]  # Limit to top 5 strengths
    
    def _identify_improvement_areas(self, candidate: NormalizedProfile, 
                                  match_score: MatchScore) -> List[str]:
        """Identify areas where candidate could improve."""
        improvements = []
        
        matching_features = match_score.detailed_breakdown['matching_features']
        
        # Missing critical skills
        if matching_features['missing_skills']:
            missing_list = list(matching_features['missing_skills'])[:3]
            improvements.append(f"Missing key skills: {', '.join(missing_list)}")
        
        # Education gaps
        if match_score.education_score < 0.6:
            improvements.append("Could benefit from additional education/certifications")
        
        # Experience gaps
        if match_score.experience_score < 0.6:
            if matching_features['experience_years_diff'] < 0:
                years_short = abs(matching_features['experience_years_diff'])
                improvements.append(f"Needs {years_short} more years of relevant experience")
        
        # Skills depth
        if matching_features['required_skills_overlap'] < 0.7:
            improvements.append("Should develop stronger proficiency in required technical skills")
        
        # Soft skills
        if match_score.soft_skills_score < 0.6:
            improvements.append("Could strengthen soft skills and communication abilities")
        
        return improvements[:4]  # Limit to top 4 improvement areas
    
    def _generate_hiring_notes(self, candidate: NormalizedProfile, 
                              match_score: MatchScore) -> str:
        """Generate specific hiring notes for recruiters."""
        notes = []
        
        # Confidence note
        if match_score.confidence >= 0.8:
            notes.append("High confidence in match assessment.")
        elif match_score.confidence < 0.6:
            notes.append("Moderate confidence - recommend additional screening.")
        
        # Score breakdown insights
        if match_score.technical_skills_score >= 0.9:
            notes.append("Exceptional technical capabilities.")
        
        if match_score.bonus_score > 0.1:
            notes.append("Candidate brings additional value beyond basic requirements.")
        
        if match_score.penalty_score > 0.1:
            notes.append("Some concerns identified - review detailed breakdown.")
        
        # Specific recommendations
        matching_features = match_score.detailed_breakdown['matching_features']
        
        if matching_features['experience_match'] and matching_features['education_match']:
            notes.append("Meets all baseline qualifications.")
        
        if len(matching_features['extra_skills']) > 5:
            notes.append("Highly skilled candidate with diverse technical background.")
        
        # Final hiring note
        if match_score.match_result == MatchResult.ACCEPT:
            if match_score.total_score >= 0.9:
                notes.append("Top-tier candidate - prioritize for fast-track hiring.")
            else:
                notes.append("Solid candidate - proceed with standard interview process.")
        elif match_score.match_result == MatchResult.PARTIAL:
            notes.append("Consider for modified role or with additional training plan.")
        
        return " ".join(notes)
    
    def rank_candidates(self, candidates_with_scores: List[Tuple[NormalizedProfile, MatchScore]]) -> List[RankedCandidate]:
        """
        Rank candidates based on match scores and generate detailed profiles.
        
        Args:
            candidates_with_scores: List of (candidate, match_score) tuples
            
        Returns:
            List of ranked candidates with detailed information
        """
        # Sort by total score (descending) and confidence (descending)
        sorted_candidates = sorted(
            candidates_with_scores,
            key=lambda x: (x[1].total_score, x[1].confidence),
            reverse=True
        )
        
        ranked_candidates = []
        
        for rank, (candidate, match_score) in enumerate(sorted_candidates, 1):
            # Generate recommendation
            recommendation = self._generate_recommendation(match_score)
            
            # Identify strengths and improvements
            strengths = self._identify_key_strengths(candidate, match_score)
            improvements = self._identify_improvement_areas(candidate, match_score)
            
            # Generate hiring notes
            hiring_notes = self._generate_hiring_notes(candidate, match_score)
            
            ranked_candidate = RankedCandidate(
                rank=rank,
                candidate=candidate,
                match_score=match_score,
                recommendation=recommendation,
                key_strengths=strengths,
                areas_for_improvement=improvements,
                hiring_notes=hiring_notes
            )
            
            ranked_candidates.append(ranked_candidate)
        
        return ranked_candidates
    
    def _calculate_summary_statistics(self, ranked_candidates: List[RankedCandidate]) -> Dict[str, Any]:
        """Calculate summary statistics for the matching analysis."""
        if not ranked_candidates:
            return {}
        
        total_candidates = len(ranked_candidates)
        
        # Score statistics
        scores = [rc.match_score.total_score for rc in ranked_candidates]
        avg_score = sum(scores) / len(scores)
        max_score = max(scores)
        min_score = min(scores)
        
        # Match result distribution
        accept_count = sum(1 for rc in ranked_candidates 
                          if rc.match_score.match_result == MatchResult.ACCEPT)
        partial_count = sum(1 for rc in ranked_candidates 
                           if rc.match_score.match_result == MatchResult.PARTIAL)
        reject_count = sum(1 for rc in ranked_candidates 
                          if rc.match_score.match_result == MatchResult.REJECT)
        
        # Confidence statistics
        confidences = [rc.match_score.confidence for rc in ranked_candidates]
        avg_confidence = sum(confidences) / len(confidences)
        
        # Top candidates (score >= 0.7)
        top_candidates = sum(1 for rc in ranked_candidates 
                           if rc.match_score.total_score >= 0.7)
        
        return {
            'total_candidates': total_candidates,
            'score_statistics': {
                'average_score': round(avg_score, 3),
                'highest_score': round(max_score, 3),
                'lowest_score': round(min_score, 3),
                'average_confidence': round(avg_confidence, 3)
            },
            'match_distribution': {
                'accept': accept_count,
                'partial': partial_count,
                'reject': reject_count,
                'accept_percentage': round((accept_count / total_candidates) * 100, 1),
                'top_candidates_count': top_candidates
            },
            'hiring_insights': {
                'immediate_interviews': accept_count,
                'consider_with_conditions': partial_count,
                'not_recommended': reject_count,
                'strong_pipeline': top_candidates >= total_candidates * 0.3
            }
        }
    
    def _generate_hiring_recommendations(self, ranked_candidates: List[RankedCandidate],
                                       summary_stats: Dict[str, Any]) -> List[str]:
        """Generate strategic hiring recommendations."""
        recommendations = []
        
        total_candidates = len(ranked_candidates)
        if total_candidates == 0:
            return ["No candidates to evaluate."]
        
        # Top candidate recommendations
        top_3 = ranked_candidates[:3]
        excellent_candidates = [rc for rc in top_3 
                              if rc.match_score.total_score >= 0.8]
        
        if excellent_candidates:
            names = [rc.candidate.name for rc in excellent_candidates]
            recommendations.append(
                f"Priority interviews: {', '.join(names)} - exceptional matches"
            )
        
        # Pipeline quality assessment
        accept_percentage = summary_stats['match_distribution']['accept_percentage']
        
        if accept_percentage >= 40:
            recommendations.append("Strong candidate pipeline - multiple viable options")
        elif accept_percentage >= 20:
            recommendations.append("Moderate pipeline quality - selective interviewing recommended")
        else:
            recommendations.append("Limited qualified candidates - consider expanding search criteria")
        
        # Specific hiring strategy
        accept_count = summary_stats['match_distribution']['accept']
        partial_count = summary_stats['match_distribution']['partial']
        
        if accept_count >= 3:
            recommendations.append("Sufficient qualified candidates for competitive selection")
        elif accept_count + partial_count >= 3:
            recommendations.append("Consider partial matches for junior positions or with training")
        else:
            recommendations.append("May need to adjust requirements or expand candidate search")
        
        # Skill gap insights
        common_missing_skills = set()
        for rc in ranked_candidates[:5]:  # Top 5 candidates
            missing = rc.match_score.detailed_breakdown['matching_features']['missing_skills']
            common_missing_skills.update(missing)
        
        if common_missing_skills:
            top_missing = list(common_missing_skills)[:3]
            recommendations.append(
                f"Common skill gaps: {', '.join(top_missing)} - consider training programs"
            )
        
        return recommendations
    
    def generate_report(self, job: NormalizedJobProfile, 
                       ranked_candidates: List[RankedCandidate]) -> MatchingReport:
        """
        Generate comprehensive matching report.
        
        Args:
            job: Normalized job profile
            ranked_candidates: List of ranked candidates
            
        Returns:
            Complete matching report
        """
        # Calculate summary statistics
        summary_stats = self._calculate_summary_statistics(ranked_candidates)
        
        # Generate strategic recommendations
        hiring_recommendations = self._generate_hiring_recommendations(
            ranked_candidates, summary_stats
        )
        
        return MatchingReport(
            job_title=job.title,
            company=job.company,
            total_candidates=len(ranked_candidates),
            analysis_timestamp=datetime.now().isoformat(),
            ranked_candidates=ranked_candidates,
            summary_statistics=summary_stats,
            recommendations=hiring_recommendations
        )
    
    def export_report_json(self, report: MatchingReport, filepath: str):
        """Export report to JSON file."""
        import json
        from dataclasses import asdict, is_dataclass
        
        def serialize_obj(obj, seen=None):
            """Recursively serialize objects to JSON-compatible format."""
            if seen is None:
                seen = set()
            
            # Prevent infinite recursion
            obj_id = id(obj)
            if obj_id in seen:
                return f"<circular reference to {type(obj).__name__}>"
            
            if is_dataclass(obj):
                seen.add(obj_id)
                result = {}
                for field_name, field_value in asdict(obj).items():
                    result[field_name] = serialize_obj(field_value, seen.copy())
                return result
            elif isinstance(obj, (list, tuple)):
                return [serialize_obj(item, seen.copy()) for item in obj]
            elif isinstance(obj, dict):
                return {key: serialize_obj(value, seen.copy()) for key, value in obj.items()}
            elif isinstance(obj, set):
                return list(obj)  # Convert sets to lists
            elif hasattr(obj, '__dict__'):
                # Handle other objects with __dict__
                seen.add(obj_id)
                result = {}
                for key, value in obj.__dict__.items():
                    if not key.startswith('_'):  # Skip private attributes
                        result[key] = serialize_obj(value, seen.copy())
                return result
            else:
                # Handle primitives and other serializable types
                try:
                    json.dumps(obj)  # Test if JSON serializable
                    return obj
                except (TypeError, ValueError):
                    return str(obj)  # Fallback to string representation
        
        report_dict = serialize_obj(report)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report_dict, f, indent=2, ensure_ascii=False)
    
    def export_report_text(self, report: MatchingReport, filepath: str):
        """Export report to human-readable text file."""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            # Header
            f.write("="*80 + "\n")
            f.write(f"CANDIDATE MATCHING REPORT\n")
            f.write(f"Position: {report.job_title}\n")
            f.write(f"Company: {report.company}\n")
            f.write(f"Analysis Date: {report.analysis_timestamp}\n")
            f.write(f"Total Candidates Evaluated: {report.total_candidates}\n")
            f.write("="*80 + "\n\n")
            
            # Summary Statistics
            f.write("EXECUTIVE SUMMARY\n")
            f.write("-" * 40 + "\n")
            stats = report.summary_statistics
            
            if stats:
                f.write(f"Average Match Score: {stats['score_statistics']['average_score']:.2f}\n")
                f.write(f"Highest Score: {stats['score_statistics']['highest_score']:.2f}\n")
                f.write(f"Accept Rate: {stats['match_distribution']['accept_percentage']:.1f}%\n")
                f.write(f"Candidates for Immediate Interview: {stats['match_distribution']['accept']}\n")
                f.write(f"Strong Candidates (Score ≥ 0.7): {stats['match_distribution']['top_candidates_count']}\n\n")
            
            # Strategic Recommendations
            f.write("HIRING RECOMMENDATIONS\n")
            f.write("-" * 40 + "\n")
            for i, rec in enumerate(report.recommendations, 1):
                f.write(f"{i}. {rec}\n")
            f.write("\n")
            
            # Detailed Candidate Rankings
            f.write("DETAILED CANDIDATE ANALYSIS\n")
            f.write("-" * 40 + "\n\n")
            
            for rc in report.ranked_candidates:
                f.write(f"RANK #{rc.rank}: {rc.candidate.name}\n")
                f.write(f"Overall Score: {rc.match_score.total_score:.2f} | ")
                f.write(f"Result: {rc.match_score.match_result.value.upper()} | ")
                f.write(f"Confidence: {rc.match_score.confidence:.2f}\n")
                f.write(f"Contact: {rc.candidate.contact_info.get('email', 'N/A')}\n\n")
                
                f.write(f"Recommendation: {rc.recommendation}\n\n")
                
                # Score breakdown
                f.write("Score Breakdown:\n")
                f.write(f"  • Education: {rc.match_score.education_score:.2f}\n")
                f.write(f"  • Experience: {rc.match_score.experience_score:.2f}\n")
                f.write(f"  • Technical Skills: {rc.match_score.technical_skills_score:.2f}\n")
                f.write(f"  • Soft Skills: {rc.match_score.soft_skills_score:.2f}\n")
                f.write(f"  • Bonus Points: {rc.match_score.bonus_score:.2f}\n\n")
                
                # Key strengths
                f.write("Key Strengths:\n")
                for strength in rc.key_strengths:
                    f.write(f"  ✓ {strength}\n")
                f.write("\n")
                
                # Areas for improvement
                if rc.areas_for_improvement:
                    f.write("Areas for Improvement:\n")
                    for improvement in rc.areas_for_improvement:
                        f.write(f"  • {improvement}\n")
                    f.write("\n")
                
                # Hiring notes
                f.write(f"Hiring Notes: {rc.hiring_notes}\n")
                
                f.write("\n" + "="*60 + "\n\n")
            
            f.write("End of Report\n")