from reflective_agents.core.domain import DomainPack
from reflective_agents.core.models import DomainPackSpec

class CustomerSupportPack(DomainPack):
    def spec(self) -> DomainPackSpec:
        return DomainPackSpec(
            name="customer_support",
            description="Customer support ticket triage and response quality domain pack.",
            seed_heuristics=[
                "Always identify the customer's intent, urgency, and account context before recommending a response.",
                "If a ticket contains billing, security, or cancellation keywords, route it to the correct specialized queue.",
            ],
            evaluation_keywords=["intent", "urgency", "next step", "route"],
            required_fields=["customer", "issue", "priority"]
        )
