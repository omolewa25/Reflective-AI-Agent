from reflective_agents.core.domain import DomainPack
from reflective_agents.core.models import Evaluation

class EvaluatorAgent:
    def evaluate(self, task: str, final_answer: str, domain_pack: DomainPack) -> Evaluation:
        return domain_pack.evaluate(task, final_answer)
