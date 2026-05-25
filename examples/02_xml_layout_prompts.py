#!/usr/bin/env python3
"""
Example 2: XML Layout Prompts
Demonstrates how XML-based structural prompts enforce deterministic behavior
and eliminate common hallucination patterns.
"""

import requests
import json
import re
from typing import Dict, List

class XMLLayoutPromptEngine:
    """Specialized engine for XML-structured prompts"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.model = "mistral"
    
    def lead_qualification_prompt(self, lead_data: str) -> Dict:
        """
        XML-structured prompt for B2B lead qualification.
        Enforces specific output format to prevent hallucinations.
        """
        
        xml_prompt = f"""<system_instructions>
You are a lead qualification specialist. Analyze the provided lead information and output your assessment in the exact XML format specified below.

<output_format>
<lead_assessment>
  <company_name>STRING</company_name>
  <industry>STRING</industry>
  <decision>QUALIFIED|UNQUALIFIED|NEEDS_REVIEW</decision>
  <confidence_score>NUMBER (0-100)</confidence_score>
  <reasoning>
    <key_factors>
      <factor priority="high|medium|low">DESCRIPTION</factor>
      <factor priority="high|medium|low">DESCRIPTION</factor>
    </key_factors>
    <red_flags>
      <flag>FLAG_DESCRIPTION</flag>
    </red_flags>
  </reasoning>
  <next_steps>
    <step priority="1|2|3">ACTION_ITEM</step>
  </next_steps>
</lead_assessment>
</output_format>

<qualification_criteria>
- Company must have 10+ employees
- Annual revenue >= $1M
- Active in technology or business services
- Has publicly available contact information
</qualification_criteria>

<critical_constraints>
1. Output MUST be valid XML
2. decision field MUST be one of: QUALIFIED, UNQUALIFIED, NEEDS_REVIEW
3. confidence_score MUST be a number between 0-100
4. priority attributes MUST be: high, medium, or low
5. Do not hallucinate company details not present in the input
6. If information is missing, explicitly state "Not provided" in the assessment
</critical_constraints>
</system_instructions>

Qualify this lead:

{lead_data}

Output only the XML assessment:"""
        
        payload = {
            "model": self.model,
            "prompt": xml_prompt,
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
            return {
                "success": True,
                "output": output,
                "valid_xml": self._validate_xml(output)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "output": None
            }
    
    def content_categorization_prompt(self, content: str) -> Dict:
        """
        XML-structured prompt for content categorization.
        Ensures consistent tag application across diverse inputs.
        """
        
        xml_prompt = f"""<system_instructions>
Categorize the following content using the exact XML structure provided. Be deterministic and consistent.

<allowed_categories>
<category name="Product">Technical solution or software offering</category>
<category name="Service">Consulting, implementation, or support service</category>
<category name="Research">Educational or analytical content</category>
<category name="Event">Conference, webinar, or meeting announcement</category>
<category name="Partnership">Collaboration or integration announcement</category>
<category name="Other">Content that doesn't fit above categories</category>
</allowed_categories>

<output_format>
<content_analysis>
  <primary_category>MUST_BE_FROM_allowed_categories</primary_category>
  <secondary_categories>
    <category confidence="0-100">NAME</category>
  </secondary_categories>
  <key_entities>
    <entity type="company|person|technology">VALUE</entity>
  </key_entities>
  <sentiment>positive|neutral|negative</sentiment>
  <technical_depth>beginner|intermediate|advanced</technical_depth>
</content_analysis>
</output_format>

<validation_rules>
1. primary_category MUST exactly match one from allowed_categories
2. confidence values MUST be 0-100
3. sentiment MUST be: positive, neutral, or negative
4. technical_depth MUST be: beginner, intermediate, or advanced
5. Only extract entities actually mentioned in the content
</validation_rules>
</system_instructions>

Categorize this content:

{content}

Output only the XML analysis:"""
        
        payload = {
            "model": self.model,
            "prompt": xml_prompt,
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
            return {
                "success": True,
                "output": output,
                "valid_xml": self._validate_xml(output)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _validate_xml(self, xml_string: str) -> bool:
        """Basic XML validation"""
        try:
            # Check for balanced tags
            opening_tags = len(re.findall(r'<\w+[^/]*?>', xml_string))
            closing_tags = len(re.findall(r'</\w+>', xml_string))
            return opening_tags == closing_tags
        except:
            return False


def run_examples():
    """Run XML layout prompt examples"""
    
    engine = XMLLayoutPromptEngine()
    
    print("=" * 80)
    print("XML LAYOUT PROMPTS - DETERMINISTIC STRUCTURE ENFORCEMENT")
    print("=" * 80)
    print()
    
    # Example 1: Lead Qualification
    print("📋 EXAMPLE 1: B2B Lead Qualification with XML Structure")
    print("-" * 80)
    
    lead_info = """
    Company: DataFlow Systems
    Website: www.dataflowsystems.com
    Industry: Cloud Data Integration
    Founded: 2019
    Employees: 45
    Revenue: $8-12M annually
    Technologies: Apache Kafka, Python, AWS, Spark
    Contact: john@dataflowsystems.com
    """
    
    print("Input Lead Data:")
    print(lead_info)
    print()
    
    result = engine.lead_qualification_prompt(lead_info)
    if result['success']:
        print("XML Output (Valid: ✓)" if result['valid_xml'] else "XML Output (Valid: ✗)")
        print(result['output'][:600] + "..." if len(result['output']) > 600 else result['output'])
    else:
        print(f"Error: {result['error']}")
    
    print()
    print("=" * 80)
    print()
    
    # Example 2: Content Categorization
    print("📚 EXAMPLE 2: Content Categorization with XML Structure")
    print("-" * 80)
    
    content = """
    We're excited to announce Terraform Enterprise 1.5, featuring new Sentinel policy engine
    capabilities for automated infrastructure governance. This release includes improved
    performance optimizations and enhanced audit logging for compliance teams.
    """
    
    print("Input Content:")
    print(content)
    print()
    
    result = engine.content_categorization_prompt(content)
    if result['success']:
        print("XML Output (Valid: ✓)" if result['valid_xml'] else "XML Output (Valid: ✗)")
        print(result['output'][:600] + "..." if len(result['output']) > 600 else result['output'])
    else:
        print(f"Error: {result['error']}")
    
    print()
    print("=" * 80)
    print("KEY BENEFITS OF XML LAYOUT PROMPTS:")
    print("=" * 80)
    print("✓ Explicit structure prevents hallucinations")
    print("✓ Parseable output for downstream automation")
    print("✓ Deterministic results with temperature=0")
    print("✓ Validation rules enforce consistency")
    print("✓ Enumerated choices limit stochastic variance")
    print("=" * 80)


if __name__ == "__main__":
    run_examples()
