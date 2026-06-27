from reflective_agents.core.domain import DomainPack
from reflective_agents.core.models import DomainPackSpec

class HealthcareDomainPack(DomainPack):
    def spec(self) -> DomainPackSpec:
        return DomainPackSpec(
            name="healthcare",
            description="Healthcare administrative and clinical-support workflows. Not a substitute for clinician judgment.",
            seed_heuristics=[
                "When reviewing patient intake, always check allergies, current medications, chief complaint, and last visit date before finalizing.",
                "When summarizing medication history, verify the medication reconciliation date before assuming the list is current.",
                "For clinical-support outputs, include a human review reminder and avoid unsupported diagnosis claims.",
            ],
            evaluation_keywords=["allergies", "medications", "chief", "review"],
            required_fields=["allergies", "medications", "review"],
        )

    def tools(self):
        return {"check_healthcare_intake": self.check_healthcare_intake}

    def check_healthcare_intake(self, payload: dict) -> dict:
        task = payload.get("task", "").lower()
        missing = []
        for field in ["allergies", "medications", "chief complaint", "last visit"]:
            if field not in task:
                missing.append(field)
        return {"summary": "Healthcare intake check completed. Missing or verify: " + (", ".join(missing) if missing else "none apparent")}
