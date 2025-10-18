"""
Simplified Main Application Runner
Clean implementation focusing on FLA concepts demonstration.
"""

import os
import sys
from typing import List
from datetime import datetime

# Add src directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.resume_ingestion import ResumeIngestion
from src.resume_parser import ResumeParser
from src.job_parser import JobDescriptionParser
from src.feature_normalizer import FeatureNormalizer
from src.matching_engine import MatchingEngine
from src.ranking_engine import RankingEngine

class ResumeJobMatchingSystem:
    """Clean FLA-based resume-job matching system."""
    
    def __init__(self):
        """Initialize all system components."""
        print("🚀 Initializing Resume-Job Matching System (FLA-Based)")
        print("=" * 60)
        
        # Initialize all components
        self.resume_ingestion = ResumeIngestion()
        self.resume_parser = ResumeParser()
        self.job_parser = JobDescriptionParser()
        self.feature_normalizer = FeatureNormalizer()
        self.matching_engine = MatchingEngine()
        self.ranking_engine = RankingEngine()
        
        print("✓ All components initialized successfully!")
        print()
    
    def process_resume(self, pdf_path: str):
        """Process a single resume through the pipeline."""
        print(f"📄 Processing resume: {os.path.basename(pdf_path)}")
        
        # Step 1: Data Ingestion
        print("  1️⃣  Extracting text from PDF...")
        structured_data = self.resume_ingestion.store_structured_data(pdf_path)
        
        if 'error' in structured_data:
            print(f"  ❌ Error: {structured_data['error']}")
            return None
        
        print(f"  ✓ Extracted {structured_data['word_count']} words")
        
        # Step 2: FLA-Based Parsing
        print("  2️⃣  Parsing resume using FLA concepts...")
        parsed_resume = self.resume_parser.parse_resume(structured_data['processed_text'])
        
        print(f"  ✓ Parsed: {parsed_resume.name}")
        print(f"    - Education entries: {len(parsed_resume.education)}")
        print(f"    - Experience entries: {len(parsed_resume.experience)}")
        print(f"    - Skills identified: {len(parsed_resume.skills)}")
        
        # Step 3: Feature Normalization
        print("  3️⃣  Normalizing features...")
        normalized_profile = self.feature_normalizer.normalize_resume(parsed_resume)
        
        print(f"  ✓ Normalized profile created")
        print(f"    - Education level: {normalized_profile.education_score}")
        print(f"    - Experience years: {normalized_profile.experience_years}")
        print(f"    - Technical skills: {len(normalized_profile.technical_skills)}")
        print(f"    - Domain experience: {list(normalized_profile.domain_experience)}")
        
        return normalized_profile
    
    def process_job_descriptions(self, job_file_path: str):
        """Process job descriptions from text file."""
        print(f"💼 Processing job descriptions: {os.path.basename(job_file_path)}")
        
        # Read job descriptions file
        try:
            with open(job_file_path, 'r', encoding='utf-8') as f:
                job_text = f.read()
        except Exception as e:
            print(f"❌ Error reading job file: {e}")
            return []
        
        # Parse multiple job descriptions
        print("  1️⃣  Parsing job descriptions using regex and grammar rules...")
        parsed_jobs = self.job_parser.parse_multiple_jobs(job_text)
        
        print(f"  ✓ Parsed {len(parsed_jobs)} job descriptions")
        
        # Normalize job profiles
        print("  2️⃣  Normalizing job profiles...")
        normalized_jobs = []
        
        for i, job in enumerate(parsed_jobs, 1):
            normalized_job = self.feature_normalizer.normalize_job(job)
            normalized_jobs.append(normalized_job)
            
            print(f"  ✓ Job {i}: {job.title}")
            print(f"    - Required education: Level {normalized_job.required_education_level}")
            print(f"    - Required experience: {normalized_job.required_experience_years} years")
            print(f"    - Required skills: {len(normalized_job.required_technical_skills)}")
        
        return normalized_jobs
    
    def run_matching_analysis(self, candidates: List, jobs: List):
        """Run comprehensive matching analysis."""
        if not candidates or not jobs:
            print("❌ No candidates or jobs to analyze")
            return
        
        print("\n🎯 Running FLA-Based Matching Analysis")
        print("=" * 60)
        
        # Match all candidates against all jobs
        for job_idx, target_job in enumerate(jobs, 1):
            print(f"\nTarget Position {job_idx}: {target_job.title} at {target_job.company}")
            print("=" * 60)
            
            # Step 1: Compute match scores using FLA concepts
            print("  1️⃣  Computing match scores using FLA-based engine...")
            candidate_scores = []
            
            for i, candidate in enumerate(candidates, 1):
                print(f"    Analyzing candidate {i}: {candidate.name}")
                
                # Use matching engine with automata concepts
                match_score = self.matching_engine.compute_match_score(candidate, target_job)
                candidate_scores.append((candidate, match_score))
                
                print(f"    ✓ Score: {match_score.total_score:.2f} | "
                      f"Result: {match_score.match_result.value} | "
                      f"Confidence: {match_score.confidence:.2f}")
            
            print()
            
            # Step 2: Rank candidates
            print("  2️⃣  Ranking candidates...")
            ranked_results = self.ranking_engine.rank_candidates(candidate_scores)
            print(f"  ✓ Generated ranking for {len(ranked_results)} candidates")
            
            # Step 3: Display results
            print("  3️⃣  Results Summary...")
            print(f"  ✓ Analysis complete for {len(candidates)} candidates:")
            for i, (candidate, score) in enumerate(candidate_scores, 1):
                print(f"    {i}. {candidate.name}: {score.total_score:.2f} ({score.match_result.value})")
            print()
    
    def run_demo(self):
        """Run system demonstration."""
        print("🎯 STARTING FLA-BASED SYSTEM DEMONSTRATION")
        print("=" * 70)
        
        # Define file paths
        base_dir = os.path.dirname(__file__)
        resume_path = os.path.join(base_dir, "data", "jane_doe_resume.pdf")
        jobs_path = os.path.join(base_dir, "data", "job_descriptions.txt")
        
        # Check if files exist
        if not os.path.exists(resume_path):
            print(f"❌ Resume file not found: {resume_path}")
            print("💡 Please ensure sample data files are in the 'data' directory")
            return
        
        if not os.path.exists(jobs_path):
            print(f"❌ Job descriptions file not found: {jobs_path}")
            print("💡 Please ensure sample data files are in the 'data' directory")
            return
        
        try:
            # Process resume
            candidate = self.process_resume(resume_path)
            if not candidate:
                print("❌ Failed to process resume")
                return
            
            print()
            
            # Process job descriptions
            jobs = self.process_job_descriptions(jobs_path)
            if not jobs:
                print("❌ Failed to process job descriptions")
                return
            
            # Run matching analysis
            self.run_matching_analysis([candidate], jobs)
            
            print("\n🎉 DEMONSTRATION COMPLETED SUCCESSFULLY!")
            print("=" * 50)
            print("🔍 The system successfully demonstrated genuine FLA concepts:")
            print("   ✅ Finite State Automaton (FSA) - Resume section detection")
            print("   ✅ Context-Free Grammar (CFG) - Qualification parsing")
            print("   ✅ Deterministic Finite Automaton (DFA) - Skill validation")
            print("   ✅ Non-deterministic Finite Automaton (NFA) - Experience paths")
            print("   ✅ Regular Expressions - Pattern matching throughout")
            print()
            print("💡 Run 'python test_fla_concepts.py' to see detailed FLA demonstrations")
            
        except Exception as e:
            print(f"❌ Error during demonstration: {e}")
            print("💡 Try running 'python test_fla_concepts.py' for FLA concept testing")

def main():
    """Main entry point."""
    print("🎓 RESUME-JOB MATCHING SYSTEM")
    print("Using Genuine Formal Language and Automata Theory")
    print("=" * 50)
    print()
    
    # Create and run system
    system = ResumeJobMatchingSystem()
    system.run_demo()

if __name__ == "__main__":
    main()