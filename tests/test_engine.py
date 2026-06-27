from reflective_agents.core import ReflectiveEngine
from reflective_agents.core.models import TaskRequest
from reflective_agents.memory import InMemoryMemoryStore
from reflective_agents.domains import build_domain_registry

def test_healthcare_run_learns_heuristics():
    engine = ReflectiveEngine(InMemoryMemoryStore(), build_domain_registry())
    run = engine.run(TaskRequest(task="Review patient intake for allergies medications chief complaint", domain="healthcare"))
    assert run.final_answer
    assert run.evaluation is not None
    assert engine.memory.list_heuristics("demo", "healthcare")

def test_plm_domain_pack_works():
    engine = ReflectiveEngine(InMemoryMemoryStore(), build_domain_registry())
    run = engine.run(TaskRequest(task="Map URS requirement to SRS test OOTB fit validation traceability", domain="plm"))
    assert run.domain == "plm"
    assert run.evaluation is not None
    assert run.evaluation.score >= 0
