from reflective_agents.memory import InMemoryMemoryStore
from reflective_agents.core.models import Heuristic

def test_heuristic_versioning():
    store = InMemoryMemoryStore()
    h1 = store.save_heuristic(Heuristic(text="Always verify required fields before final answer."))
    h2 = store.save_heuristic(Heuristic(text="Always verify required fields before final answer."))
    assert h2.version == h1.version + 1
    assert h2.parent_id == h1.id
