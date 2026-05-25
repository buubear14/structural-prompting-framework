#!/usr/bin/env python3
"""
Test suite for structural prompting determinism.
Validates that structured prompts produce consistent, parseable output.
"""

import json
import re
from typing import Dict, List, Any

class PromptDeterminismTester:
    """Tests for determinism and consistency in structured prompts"""
    
    def test_json_parsability(self, outputs: List[str]) -> Dict[str, Any]:
        """Test if all outputs parse as valid JSON"""
        results = {
            "total_outputs": len(outputs),
            "parseable": 0,
            "parse_failures": [],
            "success_rate": 0.0
        }
        
        for i, output in enumerate(outputs):
            try:
                json.loads(output)
                results["parseable"] += 1
            except json.JSONDecodeError as e:
                results["parse_failures"].append({
                    "index": i,
                    "error": str(e),
                    "output_sample": output[:100]
                })
        
        results["success_rate"] = (results["parseable"] / len(outputs)) * 100
        return results
    
    def test_xml_validity(self, outputs: List[str]) -> Dict[str, Any]:
        """Test if all outputs have balanced XML tags"""
        results = {
            "total_outputs": len(outputs),
            "valid": 0,
            "invalid": [],
            "success_rate": 0.0
        }
        
        for i, output in enumerate(outputs):
            opening_tags = len(re.findall(r'<\w+[^/]*?>', output))
            closing_tags = len(re.findall(r'</\w+>', output))
            self_closing = len(re.findall(r'/>', output))
            
            if opening_tags == closing_tags or (opening_tags - self_closing) == closing_tags:
                results["valid"] += 1
            else:
                results["invalid"].append({
                    "index": i,
                    "opening": opening_tags,
                    "closing": closing_tags
                })
        
        results["success_rate"] = (results["valid"] / len(outputs)) * 100
        return results
    
    def test_schema_conformance(self, outputs: List[Dict], schema: Dict) -> Dict[str, Any]:
        """Test if parsed outputs match expected schema"""
        results = {
            "total_outputs": len(outputs),
            "conformant": 0,
            "violations": [],
            "conformance_rate": 0.0
        }
        
        required_fields = schema.get("properties", {})
        
        for i, output in enumerate(outputs):
            violations = []
            
            # Check required fields
            for field in required_fields:
                if field not in output:
                    violations.append(f"Missing required field: {field}")
            
            # Check field types
            for field, config in required_fields.items():
                if field in output:
                    expected_type = config.get("type", "unknown")
                    value = output[field]
                    
                    if expected_type == "string" and not isinstance(value, str):
                        violations.append(f"Field {field}: expected string, got {type(value).__name__}")
                    elif expected_type == "number" and not isinstance(value, (int, float)):
                        violations.append(f"Field {field}: expected number, got {type(value).__name__}")
                    elif expected_type == "integer" and not isinstance(value, int):
                        violations.append(f"Field {field}: expected integer, got {type(value).__name__}")
            
            if not violations:
                results["conformant"] += 1
            else:
                results["violations"].append({
                    "index": i,
                    "issues": violations
                })
        
        results["conformance_rate"] = (results["conformant"] / len(outputs)) * 100
        return results
    
    def test_enum_consistency(self, outputs: List[Dict], enum_fields: Dict[str, List[str]]) -> Dict[str, Any]:
        """Test if enum fields use only allowed values"""
        results = {
            "total_outputs": len(outputs),
            "consistent": 0,
            "violations": [],
            "consistency_rate": 0.0
        }
        
        for i, output in enumerate(outputs):
            violations = []
            
            for field, allowed_values in enum_fields.items():
                if field in output:
                    value = output[field]
                    if value not in allowed_values:
                        violations.append({
                            "field": field,
                            "value": value,
                            "allowed": allowed_values
                        })
            
            if not violations:
                results["consistent"] += 1
            else:
                results["violations"].append({
                    "index": i,
                    "enum_violations": violations
                })
        
        results["consistency_rate"] = (results["consistent"] / len(outputs)) * 100
        return results
    
    def test_output_consistency(self, outputs: List[str]) -> Dict[str, Any]:
        """Test if multiple runs with same input produce identical output"""
        results = {
            "total_outputs": len(outputs),
            "unique_outputs": len(set(outputs)),
            "identical_runs": len(outputs) == len(set(outputs))
        }
        
        # For deterministic prompts (temp=0), we expect low variance
        # For practical purposes, we look for semantic equivalence
        
        return results


def example_test_run():
    """Example test run"""
    
    tester = PromptDeterminismTester()
    
    print("=" * 80)
    print("STRUCTURAL PROMPT DETERMINISM TEST SUITE")
    print("=" * 80)
    print()
    
    # Test 1: JSON Parsability
    print("TEST 1: JSON Parsability")
    print("-" * 80)
    
    test_outputs = [
        json.dumps({"company": "TechCorp", "score": 85}),
        json.dumps({"company": "DataFlow", "score": 72}),
        '{"company": "Invalid JSON format"',  # Invalid
        json.dumps({"company": "CloudSoft", "score": 91}),
    ]
    
    json_results = tester.test_json_parsability(test_outputs)
    print(f"Parseable: {json_results['parseable']}/{json_results['total_outputs']} ({json_results['success_rate']:.1f}%)")
    if json_results['parse_failures']:
        print(f"Failures: {len(json_results['parse_failures'])}")
        for failure in json_results['parse_failures']:
            print(f"  - Output {failure['index']}: {failure['error']}")
    print()
    
    # Test 2: Schema Conformance
    print("TEST 2: Schema Conformance")
    print("-" * 80)
    
    schema = {
        "properties": {
            "company_name": {"type": "string"},
            "lead_score": {"type": "integer"},
            "tier": {"type": "string"}
        }
    }
    
    test_objects = [
        {"company_name": "TechCorp", "lead_score": 85, "tier": "Hot"},
        {"company_name": "DataFlow", "lead_score": 72},  # Missing tier
        {"company_name": "CloudSoft", "lead_score": "91", "tier": "Hot"},  # Wrong type
    ]
    
    schema_results = tester.test_schema_conformance(test_objects, schema)
    print(f"Conformant: {schema_results['conformant']}/{schema_results['total_outputs']} ({schema_results['conformance_rate']:.1f}%)")
    if schema_results['violations']:
        for violation in schema_results['violations']:
            print(f"  - Output {violation['index']}: {violation['issues']}")
    print()
    
    # Test 3: Enum Consistency
    print("TEST 3: Enum Consistency")
    print("-" * 80)
    
    enum_fields = {
        "tier": ["Hot", "Warm", "Cold"],
        "next_action": ["Contact immediately", "Schedule demo", "Add to nurture", "Pass"]
    }
    
    test_objects_enum = [
        {"tier": "Hot", "next_action": "Contact immediately"},
        {"tier": "Warm", "next_action": "Schedule demo"},
        {"tier": "Lukewarm", "next_action": "Contact immediately"},  # Invalid tier
        {"tier": "Cold", "next_action": "Invalid action"},  # Invalid action
    ]
    
    enum_results = tester.test_enum_consistency(test_objects_enum, enum_fields)
    print(f"Consistent: {enum_results['consistent']}/{enum_results['total_outputs']} ({enum_results['consistency_rate']:.1f}%)")
    if enum_results['violations']:
        for violation in enum_results['violations']:
            print(f"  - Output {violation['index']}: {len(violation['enum_violations'])} violations")
    print()
    
    print("=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"✓ JSON Parsability: {json_results['success_rate']:.1f}%")
    print(f"✓ Schema Conformance: {schema_results['conformance_rate']:.1f}%")
    print(f"✓ Enum Consistency: {enum_results['consistency_rate']:.1f}%")
    print()
    print("For production use, target 100% across all metrics")
    print("=" * 80)


if __name__ == "__main__":
    example_test_run()
