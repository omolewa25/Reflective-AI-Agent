from reflective_agents.core import ReflectiveEngine
from reflective_agents.domains import build_domain_registry
from reflective_agents.memory import InMemoryMemoryStore

memory = InMemoryMemoryStore()
engine = ReflectiveEngine(memory=memory, domains=build_domain_registry())
