from reflective_agents.core.domain import DomainPack
from reflective_agents.core.models import DomainPackSpec

class PLMDomainPack(DomainPack):
    def spec(self) -> DomainPackSpec:
        return DomainPackSpec(
            name="plm",
            description="Product lifecycle management, requirements, fit-gap, traceability, and implementation support.",
            seed_heuristics=[
                "When reviewing PLM requirements, map each URS item to SRS, test evidence, and OOTB fit-gap status.",
                "Before marking a requirement as custom, verify whether an out-of-the-box capability or configuration option already exists.",
                "For regulated PLM workflows, preserve traceability from requirement to design to validation evidence.",
            ],
            evaluation_keywords=["requirement", "traceability", "fit", "validation"],
            required_fields=["requirement", "traceability"],
        )

    def tools(self):
        return {"check_plm_traceability": self.check_plm_traceability}

    def check_plm_traceability(self, payload: dict) -> dict:
        task = payload.get("task", "").lower()
        expected = ["urs", "srs", "test", "ootb", "fit"]
        missing = [x for x in expected if x not in task]
        return {"summary": "PLM traceability check completed. Verify: " + (", ".join(missing) if missing else "all core traceability terms present")}
