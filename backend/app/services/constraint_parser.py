"""
Constraint Parser Service - handles constraint parsing and validation
"""

from typing import Dict, List, Any
from sqlalchemy.orm import Session
from app.schemas import ConstraintParseResponse, ConstraintDSL
from app.services.llm_service import LLMService


class ConstraintParserService:
    """Service for parsing and validating constraints"""

    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
        self.available_templates = self._load_constraint_templates()

    async def parse_constraints(self, free_text: str, unit_id: str, db: Session) -> ConstraintParseResponse:
        """
        Parse natural language constraints into structured DSL
        """
        warnings = []
        errors = []

        try:
            # Call LLM to parse constraints
            parsed_result = await self.llm_service.parse_constraints(
                free_text=free_text,
                unit_id=unit_id,
                available_templates=self.available_templates,
            )

            # Validate the parsed result
            dsl = self._validate_dsl(parsed_result, warnings, errors)

            # Check for unparseable parts
            if parsed_result.get("notes"):
                warnings.extend([f"Could not parse: {note}" for note in parsed_result["notes"]])

            return ConstraintParseResponse(dsl=dsl, warnings=warnings, errors=errors)

        except Exception as e:
            errors.append(f"Parsing failed: {str(e)}")
            return ConstraintParseResponse(
                dsl=ConstraintDSL(
                    unit_id=unit_id,
                    hards=[],
                    softs=[],
                    horizon={"start": "2025-01-08", "end": "2025-01-21"},
                ),
                warnings=warnings,
                errors=errors,
            )

    def _validate_dsl(self, parsed_result: Dict[str, Any], warnings: List[str], errors: List[str]) -> ConstraintDSL:
        """Validate and clean the parsed DSL"""
        try:
            # Validate unit_id
            unit_id = parsed_result.get("unit_id")
            if not unit_id:
                errors.append("Missing unit_id")
                unit_id = "unknown"

            # Validate and clean hard constraints
            hards = []
            for hard in parsed_result.get("hards", []):
                validated_hard = self._validate_constraint(hard, "hard", warnings, errors)
                if validated_hard:
                    hards.append(validated_hard)

            # Validate and clean soft constraints
            softs = []
            for soft in parsed_result.get("softs", []):
                validated_soft = self._validate_constraint(soft, "soft", warnings, errors)
                if validated_soft:
                    softs.append(validated_soft)

            # Validate horizon
            horizon = parsed_result.get("horizon", {})
            if not horizon.get("start") or not horizon.get("end"):
                warnings.append("Invalid horizon, using default")
                horizon = {"start": "2025-01-08", "end": "2025-01-21"}

            return ConstraintDSL(unit_id=unit_id, hards=hards, softs=softs, horizon=horizon)

        except Exception as e:
            errors.append(f"DSL validation failed: {str(e)}")
            return ConstraintDSL(
                unit_id=parsed_result.get("unit_id", "unknown"),
                hards=[],
                softs=[],
                horizon={"start": "2025-01-08", "end": "2025-01-21"},
            )

    def _validate_constraint(
        self,
        constraint: Dict[str, Any],
        constraint_type: str,
        warnings: List[str],
        errors: List[str],
    ) -> Dict[str, Any]:
        """Validate a single constraint"""
        try:
            name = constraint.get("name")
            if not name:
                errors.append(f"Missing constraint name in {constraint_type} constraint")
                return None

            # Check if template exists
            template = self._get_template(name)
            if not template:
                warnings.append(f"Unknown constraint template: {name}")
                return constraint  # Return as-is for now

            # Validate parameters
            params = constraint.get("params", {})
            validated_params = self._validate_params(params, template, warnings, errors)

            result = {"name": name, "params": validated_params}

            # Add weight for soft constraints
            if constraint_type == "soft":
                weight = constraint.get("weight", 1)
                if not isinstance(weight, int) or weight <= 0:
                    warnings.append(f"Invalid weight for {name}, using default")
                    weight = 1
                result["weight"] = weight

            return result

        except Exception as e:
            errors.append(f"Constraint validation failed: {str(e)}")
            return None

    def _validate_params(
        self,
        params: Dict[str, Any],
        template: Dict[str, Any],
        warnings: List[str],
        errors: List[str],
    ) -> Dict[str, Any]:
        """Validate constraint parameters against template"""
        validated = {}

        # This is a simplified validation - in production, you'd want more robust validation
        for key, value in params.items():
            if key in template.get("params", {}):
                validated[key] = value
            else:
                warnings.append(f"Unknown parameter '{key}' in constraint")
                validated[key] = value  # Keep it anyway

        return validated

    def _get_template(self, name: str) -> Dict[str, Any]:
        """Get constraint template by name"""
        for template in self.available_templates:
            if template["name"] == name:
                return template
        return None

    def _load_constraint_templates(self) -> List[Dict[str, Any]]:
        """Load available constraint templates"""
        return [
            {
                "name": "min_staff_per_shift",
                "description": "Minimum staff required per shift",
                "params": {"shift_type": "string", "min": "integer"},
            },
            {
                "name": "no_consecutive_night",
                "description": "No consecutive night shifts",
                "params": {"employee_ids": "array|ALL", "max": "integer"},
            },
            {
                "name": "max_shifts_per_week",
                "description": "Maximum shifts per week per employee",
                "params": {"employee_ids": "array|ALL", "max": "integer"},
            },
            {
                "name": "prefer_day_shift",
                "description": "Prefer day shifts for specific employees",
                "params": {"employee_ids": "array", "weight": "integer"},
            },
            {
                "name": "avoid_pair",
                "description": "Avoid pairing specific employees",
                "params": {"a": "string", "b": "string", "weight": "integer"},
            },
        ]
