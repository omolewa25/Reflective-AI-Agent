from reflective_agents.domains.healthcare.pack import HealthcareDomainPack
from reflective_agents.domains.plm.pack import PLMDomainPack

def build_domain_registry():
    return {
        "healthcare": HealthcareDomainPack(),
        "plm": PLMDomainPack(),
    }
