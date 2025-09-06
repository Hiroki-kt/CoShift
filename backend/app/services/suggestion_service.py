"""
Suggestion Service - handles constraint suggestions from manual edits
"""

from typing import Dict, List, Any
from sqlalchemy.orm import Session

from app.schemas import SuggestionResponse
from app.services.llm_service import LLMService


class SuggestionService:
    """Service for generating constraint suggestions"""

    def __init__(self):
        self.llm_service = LLMService()

    async def generate_constraint_suggestions(
        self,
        unit_id: str,
        changes: List[Dict[str, Any]],
        current_violations: List[Dict[str, Any]],
        history_hints: List[Dict[str, Any]],
        db: Session,
    ) -> SuggestionResponse:
        """
        Generate constraint suggestions based on manual edits and violations
        """
        try:
            # Call LLM to generate suggestions
            llm_result = await self.llm_service.generate_constraint_suggestions(
                changes=changes,
                violations=current_violations,
                history_hints=history_hints,
            )

            # Process and validate suggestions
            suggested_rules = llm_result.get("suggested_rules", [])
            confidence = llm_result.get("confidence", 0.0)

            # Filter and validate suggestions
            validated_suggestions = []
            explanations = []

            for suggestion in suggested_rules:
                if self._validate_suggestion(suggestion):
                    validated_suggestions.append(suggestion)
                    explanations.append(suggestion.get("explanation", "No explanation provided"))

            return SuggestionResponse(
                suggested_rules=validated_suggestions,
                explanations=explanations,
                confidence=confidence,
            )

        except Exception as e:
            return SuggestionResponse(
                suggested_rules=[],
                explanations=[f"Error generating suggestions: {str(e)}"],
                confidence=0.0,
            )

    async def generate_optimization_suggestions(
        self,
        unit_id: str,
        changes: List[Dict[str, Any]],
        current_violations: List[Dict[str, Any]],
        history_hints: List[Dict[str, Any]],
        db: Session,
    ) -> Dict[str, Any]:
        """
        Generate optimization suggestions for the current schedule
        """
        try:
            # Analyze patterns in changes
            patterns = self._analyze_change_patterns(changes)

            # Generate optimization suggestions
            suggestions = []

            # Workload balancing suggestions
            if patterns.get("workload_imbalance"):
                suggestions.append(
                    {
                        "type": "workload_balancing",
                        "description": "Consider redistributing shifts to balance workload",
                        "priority": "medium",
                    }
                )

            # Preference-based suggestions
            if patterns.get("preference_violations"):
                suggestions.append(
                    {
                        "type": "preference_optimization",
                        "description": "Add preference constraints to reduce manual adjustments",
                        "priority": "high",
                    }
                )

            # Coverage suggestions
            if patterns.get("coverage_issues"):
                suggestions.append(
                    {
                        "type": "coverage_optimization",
                        "description": "Review minimum staffing requirements",
                        "priority": "high",
                    }
                )

            return {"suggestions": suggestions, "patterns": patterns, "confidence": 0.8}

        except Exception as e:
            return {
                "suggestions": [],
                "patterns": {},
                "confidence": 0.0,
                "error": str(e),
            }

    async def analyze_patterns(self, unit_id: str, db: Session) -> Dict[str, Any]:
        """
        Analyze scheduling patterns for a unit
        """
        try:
            # TODO: Implement pattern analysis
            # This would analyze historical data to identify patterns

            return {
                "employee_preferences": {},
                "workload_distribution": {},
                "violation_patterns": {},
                "optimization_opportunities": [],
            }

        except Exception as e:
            return {"error": str(e)}

    def _validate_suggestion(self, suggestion: Dict[str, Any]) -> bool:
        """Validate a constraint suggestion"""
        required_fields = ["name", "type", "params"]

        for field in required_fields:
            if field not in suggestion:
                return False

        # Validate constraint type
        if suggestion["type"] not in ["hard", "soft"]:
            return False

        # Validate constraint name (should be from known templates)
        known_templates = [
            "min_staff_per_shift",
            "no_consecutive_night",
            "max_shifts_per_week",
            "prefer_day_shift",
            "avoid_pair",
        ]

        if suggestion["name"] not in known_templates:
            return False

        return True

    def _analyze_change_patterns(self, changes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze patterns in manual changes"""
        patterns = {
            "workload_imbalance": False,
            "preference_violations": False,
            "coverage_issues": False,
            "frequent_employees": [],
            "shift_type_changes": {},
        }

        if not changes:
            return patterns

        # Count changes by employee
        employee_changes = {}
        shift_type_changes = {}

        for change in changes:
            from_emp = change.get("from", {}).get("emp")
            to_emp = change.get("to", {}).get("emp")
            shift = change.get("to", {}).get("shift")

            if from_emp:
                employee_changes[from_emp] = employee_changes.get(from_emp, 0) + 1
            if to_emp:
                employee_changes[to_emp] = employee_changes.get(to_emp, 0) + 1

            if shift:
                shift_type_changes[shift] = shift_type_changes.get(shift, 0) + 1

        # Identify frequent changes
        patterns["frequent_employees"] = [
            emp for emp, count in employee_changes.items() if count > len(changes) * 0.3  # More than 30% of changes
        ]

        patterns["shift_type_changes"] = shift_type_changes

        # Detect patterns
        if len(patterns["frequent_employees"]) > 0:
            patterns["workload_imbalance"] = True

        if "D" in shift_type_changes and shift_type_changes["D"] > len(changes) * 0.5:
            patterns["preference_violations"] = True

        return patterns
