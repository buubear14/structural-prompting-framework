#!/usr/bin/env python3
"""
Example 4: Few-Shot Tuning with Structured Prompts
Demonstrates how to use examples to enforce consistent output patterns
and dramatically reduce hallucinations in deterministic systems.
"""

import requests
import json
from typing import Dict, List, Any

class FewShotPromptEngine:
    """Engine for few-shot tuning with structural constraints"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.model = "mistral"
    
    def lead_scoring_few_shot(self, new_lead: str) -> Dict[str, Any]:
        """
        Few-shot learning for lead scoring.
        Shows examples of desired output format with scoring rationale.
        """
        
        few_shot_prompt = f"""<system>
You are a lead scoring specialist. Score leads using the exact JSON format shown in the examples.

<scoring_schema>
{{
    "company_name": "string",
    "lead_score": "0-100",
    "tier": "Hot|Warm|Cold",
    "scoring_breakdown": {{
        "company_size": "0-25",
        "budget_indicator": "0-25",
        "technology_fit": "0-25",
        "engagement_level": "0-25"
    }},
    "reasoning": "string - brief explanation",
    "next_action": "Contact immediately|Schedule demo|Add to nurture|Pass"
}}
</scoring_schema>

<examples>
EXAMPLE 1:
Input: "TechFlow Inc - 200 employees, cloud infrastructure, looking for ML solutions, high engagement"
Output: {{
    "company_name": "TechFlow Inc",
    "lead_score": 85,
    "tier": "Hot",
    "scoring_breakdown": {{
        "company_size": 20,
        "budget_indicator": 25,
        "technology_fit": 25,
        "engagement_level": 15
    }},
    "reasoning": "Large company with clear budget, matching tech stack, actively seeking solutions",
    "next_action": "Contact immediately"
}}

EXAMPLE 2:
Input: "StartupXYZ - 12 people, bootstrapped, interested in learning about our platform"
Output: {{
    "company_name": "StartupXYZ",
    "lead_score": 35,
    "tier": "Cold",
    "scoring_breakdown": {{
        "company_size": 10,
        "budget_indicator": 5,
        "technology_fit": 15,
        "engagement_level": 5
    }},
    "reasoning": "Early stage startup with limited budget, passive interest, requires nurturing",
    "next_action": "Add to nurture"
}}

EXAMPLE 3:
Input: "Enterprise Corp - Fortune 500, $10B+ revenue, uses our solutions already"
Output: {{
    "company_name": "Enterprise Corp",
    "lead_score": 92,
    "tier": "Hot",
    "scoring_breakdown": {{
        "company_size": 25,
        "budget_indicator": 25,
        "technology_fit": 25,
        "engagement_level": 17
    }},
    "reasoning": "Perfect fit - existing customer, enterprise scale, substantial budget",
    "next_action": "Contact immediately"
}}
</examples>

<rules>
1. lead_score MUST be 0-100
2. tier MUST be: Hot, Warm, or Cold
3. Scoring breakdown values MUST sum to lead_score
4. next_action MUST be one of the options shown
5. Output MUST be valid JSON
6. Do not deviate from the schema
</rules>
</system>

Score this lead using the examples as your guide:

{new_lead}

Output only the JSON object:"""
        
        payload = {
            "model": self.model,
            "prompt": few_shot_prompt,
            "stream": False,
            "temperature": 0
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            output = response.json()['response']
            
            parsed = self._extract_json(output)
            return {
                "success": True,
                "raw_output": output,
                "parsed": parsed,
                "is_valid_json": parsed is not None,
                "consistency_check": self._validate_lead_score(parsed)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def content_tag_few_shot(self, content: str) -> Dict[str, Any]:
        """
        Few-shot learning for content tagging.
        Demonstrates consistent tag application through examples.
        """
        
        few_shot_prompt = f"""<system>
You are a content tagger. Analyze content and output tags using the exact format shown in examples.

<tagging_schema>
{{
    "content_type": "Blog|Whitepaper|Case Study|Tutorial|News|Product Announcement|Other",
    "industry_tags": ["array of industries"],
    "technology_tags": ["array of technologies"],
    "difficulty_level": "Beginner|Intermediate|Advanced",
    "estimated_read_time_minutes": "number",
    "ai_relevance_score": "0-100",
    "key_takeaways": ["array of 2-3 main points"],
    "target_audience": "Enterprise|SMB|Startup|Individual|Developer|C-Suite"
}}
</tagging_schema>

<examples>
EXAMPLE 1:
Input: "Building AI Agents with Python - Complete tutorial showing how to use LangChain with GPT-4"
Output: {{
    "content_type": "Tutorial",
    "industry_tags": ["Software Development", "AI/ML"],
    "technology_tags": ["Python", "LangChain", "GPT-4"],
    "difficulty_level": "Intermediate",
    "estimated_read_time_minutes": 15,
    "ai_relevance_score": 95,
    "key_takeaways": ["LangChain simplifies agent creation", "GPT-4 improves reasoning", "Production-ready patterns"],
    "target_audience": "Developer"
}}

EXAMPLE 2:
Input: "Cloud Security 2025 - Industry report on upcoming threats and compliance requirements"
Output: {{
    "content_type": "Whitepaper",
    "industry_tags": ["Cloud Computing", "Security", "Enterprise"],
    "technology_tags": ["AWS", "Azure", "Kubernetes"],
    "difficulty_level": "Advanced",
    "estimated_read_time_minutes": 45,
    "ai_relevance_score": 25,
    "key_takeaways": ["Zero-trust architecture emerging", "AI-powered threat detection", "Compliance automation needed"],
    "target_audience": "C-Suite"
}}

EXAMPLE 3:
Input: "How SaaS Company X increased revenue by 40% using predictive analytics"
Output: {{
    "content_type": "Case Study",
    "industry_tags": ["SaaS", "Analytics"],
    "technology_tags": ["Python", "TensorFlow", "BigQuery"],
    "difficulty_level": "Beginner",
    "estimated_read_time_minutes": 8,
    "ai_relevance_score": 60,
    "key_takeaways": ["Predictive models improve revenue", "Data-driven decisions outperform intuition", "ROI achieved in 6 months"],
    "target_audience": "Enterprise"
}}
</examples>

<rules>
1. content_type MUST match one of the provided options
2. All tags MUST be reasonable and supported by content
3. difficulty_level MUST be: Beginner, Intermediate, or Advanced
4. ai_relevance_score MUST be 0-100
5. target_audience MUST be one of the provided options
6. Output MUST be valid JSON
</rules>
</system>

Tag this content using the examples as your guide:

{content}

Output only the JSON object:"""
        
        payload = {
            "model": self.model,
            "prompt": few_shot_prompt,
            "stream": False,
            "temperature": 0
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=60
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
        """Extract JSON from text"""
        try:
            json_start = text.find('{')
            json_end = text.rfind('}') + 1
            if json_start != -1 and json_end > json_start:
                json_str = text[json_start:json_end]
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass
        return None
    
    def _validate_lead_score(self, parsed: Dict) -> Dict[str, bool]:
        """Validate lead score consistency"""
        if not parsed:
            return {"valid": False}
        
        try:
            breakdown = parsed.get('scoring_breakdown', {})
            total = sum(breakdown.values())
            score = parsed.get('lead_score', 0)
            
            return {
                "valid": total == score,
                "total_from_breakdown": total,
                "lead_score": score,
                "consistent": total == score
            }
        except:
            return {"valid": False}


def run_examples():
    """Run few-shot examples"""
    
    engine = FewShotPromptEngine()
    
    print("=" * 80)
    print("FEW-SHOT TUNING - ENFORCING CONSISTENCY THROUGH EXAMPLES")
    print("=" * 80)
    print()
    
    # Example 1: Lead Scoring
    print("🎯 EXAMPLE 1: Lead Scoring with Few-Shot Learning")
    print("-" * 80)
    
    new_lead = """
    DataViz Pro - 80 employees, Series B funded ($15M), building data visualization platform,
    actively integrating with our API, had initial demo last week, very engaged
    """
    
    print("New Lead:")
    print(new_lead)
    print()
    
    result = engine.lead_scoring_few_shot(new_lead)
    
    if result['success']:
        if result['is_valid_json'] and result['parsed']:
            print("✓ Scored Lead (JSON Valid):")
            print(json.dumps(result['parsed'], indent=2))
            print()
            consistency = result['consistency_check']
            if consistency.get('consistent'):
                print("✓ Consistency Check: PASSED (scoring breakdown sums correctly)")
            else:
                print(f"⚠ Consistency Check: FAILED - Breakdown total: {consistency.get('total_from_breakdown')}, Score: {consistency.get('lead_score')}")
        else:
            print("Raw Output:")
            print(result['raw_output'][:500])
    else:
        print(f"Error: {result['error']}")
    
    print()
    print("=" * 80)
    print()
    
    # Example 2: Content Tagging
    print("🏷️  EXAMPLE 2: Content Tagging with Few-Shot Learning")
    print("-" * 80)
    
    content = """
    Beginner's Guide to Machine Learning with PyTorch
    Learn the fundamentals of neural networks and deep learning using PyTorch.
    This tutorial covers data loading, model training, and deployment strategies.
    Perfect for developers starting their ML journey.
    """
    
    print("Content to Tag:")
    print(content)
    print()
    
    result = engine.content_tag_few_shot(content)
    
    if result['success']:
        if result['is_valid_json'] and result['parsed']:
            print("✓ Tagged Content (JSON Valid):")
            print(json.dumps(result['parsed'], indent=2))
        else:
            print("Raw Output:")
            print(result['raw_output'][:500])
    else:
        print(f"Error: {result['error']}")
    
    print()
    print("=" * 80)
    print("KEY BENEFITS OF FEW-SHOT TUNING:")
    print("=" * 80)
    print("✓ Examples guide model to consistent output patterns")
    print("✓ Reduces hallucinations through demonstration")
    print("✓ Faster than fine-tuning, works with local models")
    print("✓ Easy to update examples as requirements change")
    print("✓ Output remains parseable and validates correctly")
    print("=" * 80)


if __name__ == "__main__":
    run_examples()
