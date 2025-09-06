"""
LLM Service for constraint parsing and suggestion generation
"""

import json
from typing import Dict, List, Any
from google.cloud import aiplatform
from app.core.config import settings


class LLMService:
    """Service for interacting with Vertex AI Gemini"""

    def __init__(self):
        self.project_id = settings.VERTEX_AI_PROJECT_ID
        self.location = settings.VERTEX_AI_LOCATION

        if self.project_id:
            aiplatform.init(project=self.project_id, location=self.location)

    async def parse_constraints(
        self, free_text: str, unit_id: str, available_templates: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Parse natural language constraints into structured DSL
        """
        system_prompt = self._build_constraint_parser_prompt(available_templates)

        user_prompt = f"""
        Parse the following constraint text into the structured DSL format:
        
        Text: "{free_text}"
        Unit ID: {unit_id}
        
        Return only valid JSON that matches the schema exactly.
        """

        response = await self._call_gemini(system_prompt, user_prompt)

        try:
            # Parse JSON response
            result = json.loads(response)
            return result
        except json.JSONDecodeError:
            # Fallback parsing
            return self._fallback_parse(free_text, unit_id)

    async def generate_constraint_suggestions(
        self,
        changes: List[Dict[str, Any]],
        violations: List[Dict[str, Any]],
        history_hints: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Generate constraint suggestions based on manual edits
        """
        system_prompt = self._build_suggestion_prompt()

        user_prompt = f"""
        Based on the following manual edits and violations, suggest new constraint rules:
        
        Changes: {json.dumps(changes, indent=2)}
        Current Violations: {json.dumps(violations, indent=2)}
        History Hints: {json.dumps(history_hints, indent=2)}
        
        Return suggestions in the following format:
        {{
            "suggested_rules": [
                {{
                    "name": "rule_name",
                    "type": "hard|soft",
                    "params": {{...}},
                    "weight": 10,
                    "explanation": "Why this rule is suggested"
                }}
            ],
            "confidence": 0.8
        }}
        """

        response = await self._call_gemini(system_prompt, user_prompt)

        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"suggested_rules": [], "confidence": 0.0}

    async def explain_violation(self, violation: Dict[str, Any], context: Dict[str, Any]) -> str:
        """
        Generate human-readable explanation for a violation
        """
        system_prompt = """
        You are an expert in shift scheduling. Explain constraint violations in simple, actionable terms.
        Focus on what the user can do to fix the issue.
        """

        user_prompt = f"""
        Explain this violation in simple terms:
        
        Violation: {json.dumps(violation, indent=2)}
        Context: {json.dumps(context, indent=2)}
        
        Provide a clear explanation and suggest how to fix it.
        """

        response = await self._call_gemini(system_prompt, user_prompt)
        return response

    def _build_constraint_parser_prompt(self, templates: List[Dict[str, Any]]) -> str:
        """Build system prompt for constraint parsing"""
        templates_json = json.dumps(templates, indent=2)

        return f"""
        You are an expert constraint parser for shift scheduling systems.
        
        Available constraint templates:
        {templates_json}
        
        Parse natural language constraints into this exact JSON schema:
        {{
            "unit_id": "string",
            "hards": [
                {{
                    "name": "template_name",
                    "params": {{...}}
                }}
            ],
            "softs": [
                {{
                    "name": "template_name", 
                    "params": {{...}},
                    "weight": 10
                }}
            ],
            "horizon": {{
                "start": "YYYY-MM-DD",
                "end": "YYYY-MM-DD"
            }},
            "notes": ["any unparseable parts"]
        }}
        
        Rules:
        1. Only use available template names
        2. Map employee references to employee IDs (e1, e2, etc.)
        3. Map shift types to codes (D=Day, E=Evening, N=Night)
        4. If you can't parse something, add it to notes
        5. Return ONLY valid JSON, no other text
        """

    def _build_suggestion_prompt(self) -> str:
        """Build system prompt for constraint suggestions"""
        return """
        You are an expert in shift scheduling optimization. Analyze manual edits 
        and violations to suggest new constraint rules.
        
        Focus on:
        1. Patterns in manual changes that could be automated
        2. Repeated violations that suggest missing constraints
        3. Employee preferences that emerge from edits
        4. Workload balancing opportunities
        
        Suggest practical, actionable constraints that would reduce manual work.
        """

    async def _call_gemini(self, system_prompt: str, user_prompt: str) -> str:
        """Call Gemini API with retry logic"""
        if not self.project_id:
            # Fallback for development
            return self._mock_response(system_prompt, user_prompt)

        try:
            # TODO: Implement actual Gemini API call
            # This is a placeholder for the actual implementation
            return self._mock_response(system_prompt, user_prompt)
        except Exception as e:
            print(f"LLM API call failed: {e}")
            return self._mock_response(system_prompt, user_prompt)

    def _mock_response(self, system_prompt: str, user_prompt: str) -> str:
        """Mock response for development"""
        if "constraint" in user_prompt.lower():
            return json.dumps(
                {
                    "unit_id": "550e8400-e29b-41d4-a716-446655440001",
                    "hards": [
                        {
                            "name": "min_staff_per_shift",
                            "params": {"shift_type": "N", "min": 3},
                        },
                        {
                            "name": "no_consecutive_night",
                            "params": {"employee_ids": "ALL", "max": 1},
                        },
                    ],
                    "softs": [
                        {
                            "name": "prefer_day_shift",
                            "params": {"employee_ids": ["e3", "e7"]},
                            "weight": 10,
                        }
                    ],
                    "horizon": {"start": "2025-01-08", "end": "2025-01-21"},
                    "notes": [],
                }
            )
        elif "suggestion" in user_prompt.lower():
            return json.dumps(
                {
                    "suggested_rules": [
                        {
                            "name": "prefer_day_shift",
                            "type": "soft",
                            "params": {"employee_ids": ["e7"]},
                            "weight": 10,
                            "explanation": "Employee e7 consistently gets moved to day shifts",
                        }
                    ],
                    "confidence": 0.8,
                }
            )
        else:
            return "This is a mock response for development."

    def _fallback_parse(self, free_text: str, unit_id: str) -> Dict[str, Any]:
        """Fallback parsing when LLM fails"""
        return {
            "unit_id": unit_id,
            "hards": [],
            "softs": [],
            "horizon": {"start": "2025-01-08", "end": "2025-01-21"},
            "notes": [f"Could not parse: {free_text}"],
        }
