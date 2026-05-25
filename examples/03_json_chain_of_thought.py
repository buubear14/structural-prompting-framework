#!/usr/bin/env python3
"""
Example 3: JSON Chain-of-Thought Prompts
Demonstrates structured reasoning patterns that enforce multi-step thinking
while maintaining deterministic, parseable output.
"""

import requests
import json
from typing import Dict, List, Any

class ChainOfThoughtPromptEngine:
    """Engine for structured Chain-of-Thought prompting with JSON output"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.model = "mistral"
    
    def technical_decision_cot(self, problem_statement: str) -> Dict[str, Any]:
        """
        Chain-of-Thought for technical decisions.
        Forces step-by-step reasoning with JSON output.
        """
        
        cot_prompt = f"""<system>
You are a technical architect making decisions. You MUST output valid JSON that shows your step-by-step reasoning.

<output_schema>
{{
    "problem": "string - restate the problem",
    "reasoning_steps": [
        {{
            "step": "number",
            "description": "string - what are we analyzing?",
            "analysis": "string - detailed analysis",
            "options": [
                {{
                    "option": "string - option name",
                    "pros": ["string"],
                    "cons": ["string"]
                }}
            ]
        }}
    ],
    "decision": "string - final decision",
    "rationale": "string - why this decision",
    "risk_assessment": {{
        "risks": ["string"],
        "mitigation": ["string"]
    }},
    "next_steps": ["string"]
}}
</output_schema>

<rules>
1. reasoning_steps MUST be an array with at least 2-3 steps
2. Each step MUST have: step (number), description, analysis, and options
3. decision MUST be a clear, single statement
4. Output MUST be valid JSON
5. Do not include reasoning outside the JSON structure
</rules>
</system>

Problem to solve:

{problem_statement}

Provide your technical decision with step-by-step reasoning as JSON:"""
        
        payload = {
            "model": self.model,
            "prompt": cot_prompt,
            "stream": False,
            "temperature": 0
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=120
            )
            response.raise_for_status()
            output = response.json()['response']
            
            # Try to parse JSON
            parsed = self._extract_json(output)
            return {
                "success": True,
                "raw_output": output,
                "parsed": parsed,
                "is_valid_json": parsed is not None
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def data_quality_assessment_cot(self, dataset_info: str) -> Dict[str, Any]:
        """
        Chain-of-Thought for data quality assessment.
        Forces systematic evaluation with JSON output.
        """
        
        cot_prompt = f"""<system>
You are a data quality specialist. Assess data quality systematically and output JSON.

<assessment_schema>
{{
    "dataset_name": "string",
    "assessment_phases": [
        {{
            "phase": "number",
            "phase_name": "string (Completeness|Accuracy|Consistency|Validity|Uniqueness)",
            "evaluation": "string - detailed evaluation",
            "findings": [
                {{
                    "issue": "string",
                    "severity": "critical|high|medium|low",
                    "impact": "string"
                }}
            ],
            "score": "0-100"
        }}
    ],
    "overall_quality_score": "0-100",
    "quality_tier": "Production|Staging|Development|Poor",
    "recommendations": [
        {{
            "priority": "P0|P1|P2",
            "action": "string",
            "expected_impact": "string"
        }}
    ]
}}
</assessment_schema>

<mandatory_rules>
1. assessment_phases MUST cover: Completeness, Accuracy, Consistency, Validity, Uniqueness
2. severity MUST be: critical, high, medium, or low
3. quality_tier MUST be: Production, Staging, Development, or Poor
4. priority MUST be: P0, P1, or P2
5. Output MUST be valid JSON
</mandatory_rules>
</system>

Assess the data quality of this dataset:

{dataset_info}

Output as JSON:"""
        
        payload = {
            "model": self.model,
            "prompt": cot_prompt,
            "stream": False,
            "temperature": 0
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=120
            )
            response.raise_for_status()
            output = response.json()['response']
            
            parsed = self._extract_json(output)
            return {
                "success": True,
                "raw_output": output,
                "parsed": parsed,
                "is_valid_json": parsed is not None
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _extract_json(self, text: str) -> Dict[str, Any]:
        """Extract and parse JSON from text"""
        try:
            # Find JSON object boundaries
            json_start = text.find('{')
            json_end = text.rfind('}') + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = text[json_start:json_end]
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass
        
        return None


def run_examples():
    """Run Chain-of-Thought examples"""
    
    engine = ChainOfThoughtPromptEngine()
    
    print("=" * 80)
    print("CHAIN-OF-THOUGHT JSON PROMPTS - STRUCTURED REASONING")
    print("=" * 80)
    print()
    
    # Example 1: Technical Decision
    print("🏗️  EXAMPLE 1: Technical Architecture Decision")
    print("-" * 80)
    
    problem = """
    We need to choose between MongoDB and PostgreSQL for our B2B lead database.
    We have 500K leads, growing to 10M annually. We need complex queries for lead scoring
    and real-time analytics. Current team has SQL expertise.
    """
    
    print("Problem Statement:")
    print(problem)
    print()
    
    result = engine.technical_decision_cot(problem)
    
    if result['success']:
        if result['is_valid_json'] and result['parsed']:
            print("✓ Valid JSON with Chain-of-Thought Reasoning:")
            print(json.dumps(result['parsed'], indent=2))
        else:
            print("Raw Output (parsing failed):")
            print(result['raw_output'][:500])
    else:
        print(f"Error: {result['error']}")
    
    print()
    print("=" * 80)
    print()
    
    # Example 2: Data Quality Assessment
    print("📊 EXAMPLE 2: Data Quality Assessment")
    print("-" * 80)
    
    dataset = """
    Dataset: Company Leads Export
    Size: 50,000 records
    Fields: company_name, industry, employees, revenue, email, phone, website
    Issues: 
    - Missing emails in 15% of records
    - Phone numbers in multiple formats
    - Duplicate entries (estimated 5%)
    - Revenue field contains text descriptions instead of numbers in some cases
    """
    
    print("Dataset Description:")
    print(dataset)
    print()
    
    result = engine.data_quality_assessment_cot(dataset)
    
    if result['success']:
        if result['is_valid_json'] and result['parsed']:
            print("✓ Valid JSON Assessment:")
            print(json.dumps(result['parsed'], indent=2))
        else:
            print("Raw Output (parsing failed):")
            print(result['raw_output'][:500])
    else:
        print(f"Error: {result['error']}")
    
    print()
    print("=" * 80)
    print("KEY BENEFITS OF JSON CHAIN-OF-THOUGHT:")
    print("=" * 80)
    print("✓ Step-by-step reasoning visible and auditable")
    print("✓ JSON output is machine-parseable")
    print("✓ Deterministic structure prevents hallucinations")
    print("✓ Can extract and validate reasoning at each step")
    print("✓ Integrates seamlessly with automation pipelines")
    print("=" * 80)


if __name__ == "__main__":
    run_examples()
