# Resume-Job Matching System using Formal Language and Automata

This project implements an intelligent resume-job matching system using **genuine** Formal Language and Automata Theory concepts including Finite State Automata, Regular Expressions, DFA/NFA, and Context-Free Grammars.

## 🎯 **Genuine FLA Implementations**

### **Finite State Automaton (FSA)**
- **Resume Section Detection**: Uses proper FSA with states, transitions, and acceptance criteria
- **Matching Workflow Control**: FSM manages the matching process flow

### **Deterministic Finite Automaton (DFA)**
- **Skill Proficiency Validation**: DFA with defined states (beginner → intermediate → advanced → expert)
- **Education Level Validation**: State-based education requirement checking

### **Non-deterministic Finite Automaton (NFA)**
- **Experience Path Validation**: Multiple valid career progression paths
- **Parallel state processing**: Handles ε-transitions and multiple acceptance paths

### **Context-Free Grammar (CFG)**
- **Qualification Parsing**: Recursive descent parser for job requirements
- **Structured requirement extraction**: Grammar rules for education, experience, skills

### **Regular Expressions**
- **Pattern Matching**: Email, phone, skill extraction
- **Text Classification**: Section markers and content categorization

## Features

- **Resume Data Ingestion**: Extract text from PDF resumes
- **FSA-Based Section Detection**: Genuine finite state automaton for resume parsing
- **DFA Skill Validation**: Deterministic automaton for skill level assessment
- **NFA Experience Analysis**: Non-deterministic paths for career progression
- **CFG Job Parsing**: Context-free grammar for requirement extraction
- **Feature Normalization**: Map and normalize skills and qualifications
- **Intelligent Matching**: Real automata-based candidate scoring
- **Ranking System**: Generate recruiter-friendly match reports

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Main Application
```bash
python main.py
```

### Test FLA Concepts
```bash
python test_fla_concepts.py
```

### Web Interface
```bash
python web\app.py
# or use the batch file:
run_web.bat
```

## 🔧 **FLA Implementation Details**

### **1. Finite State Automaton (FSA)**
```python
# Located in: src/resume_section_automaton.py
class ResumeSectionAutomaton:
    states = {START, HEADER, EDUCATION, EXPERIENCE, SKILLS, PROJECTS, ACCEPT, REJECT}
    transitions = {
        (START, NAME_LINE): HEADER,
        (HEADER, EDUCATION_MARKER): EDUCATION,
        # ... complete transition table
    }
```

### **2. Deterministic Finite Automaton (DFA)**
```python
# Located in: src/matching_engine.py -> _init_skill_dfa()
skill_dfa_transitions = {
    ('q0', 'beginner'): 'q1',
    ('q1', 'years'): 'q2',      # Experience progression
    ('q2', 'years'): 'q3',      # Skill advancement
    ('q3', 'years'): 'accept',  # Expert level
}
```

### **3. Non-deterministic Finite Automaton (NFA)**
```python
# Located in: src/matching_engine.py -> _init_experience_nfa()
# Multiple paths to acceptance (ε-transitions supported)
experience_nfa_transitions = {
    ('start', '2-5'): {'mid'},
    ('mid', 'leadership'): {'accept'},  # Direct path
    ('senior', ''): {'accept'},         # ε-transition
}
```

### **4. Context-Free Grammar (CFG)**
```python
# Located in: src/qualification_grammar.py
# Grammar Rules:
# S -> Qualification | Qualification S
# Qualification -> Education | Experience | Skill
# Education -> Degree IN Field | Degree OF Field
```

## Project Structure

```
FLA_Project/
├── src/                                    # Core FLA implementations
│   ├── resume_section_automaton.py        # ✅ FSA implementation
│   ├── qualification_grammar.py           # ✅ CFG parser  
│   ├── matching_engine.py                 # ✅ DFA/NFA implementations
│   ├── resume_parser.py                   # ✅ FSA-based parsing
│   ├── job_parser.py                      # ✅ CFG-based job analysis
│   ├── feature_normalizer.py              # Feature mapping & normalization
│   ├── resume_ingestion.py                # PDF text extraction
│   └── ranking_engine.py                  # Result ranking & analysis
├── web/                                    # Web interface
│   ├── app.py                             # Flask web application
│   ├── static/                            # CSS styles
│   └── templates/                         # HTML templates
├── data/                                   # Sample input data
├── output/                                # Generated reports
├── main.py                                # 🚀 Main application
├── test_fla_concepts.py                   # 🧪 FLA demonstration & testing
├── requirements.txt                       # Python dependencies
└── README.md                              # This file
```