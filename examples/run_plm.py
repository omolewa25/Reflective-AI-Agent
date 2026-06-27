from reflective_agents.api.deps import engine
from reflective_agents.core.models import TaskRequest

run = engine.run(TaskRequest(task="Review URS requirement and map to SRS, test evidence, OOTB fit-gap, and validation traceability", domain="plm"))
print(run.final_answer)
print(run.evaluation)
print(run.reflection)
