from reflective_agents.api.deps import engine
from reflective_agents.core.models import TaskRequest

run = engine.run(TaskRequest(task="Review patient intake note for missing allergies, medications, chief complaint, and last visit", domain="healthcare"))
print(run.final_answer)
print(run.evaluation)
print(run.reflection)
