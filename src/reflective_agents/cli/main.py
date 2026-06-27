import typer
from rich import print
from reflective_agents.api.deps import engine, memory
from reflective_agents.core.models import TaskRequest

app = typer.Typer(help="ReflectiveAgent CLI")

@app.command()
def run(task: str, domain: str = "healthcare", tenant_id: str = "demo", max_retries: int = 1):
    result = engine.run(TaskRequest(task=task, domain=domain, tenant_id=tenant_id, max_retries=max_retries))
    print("[bold green]Final Answer[/bold green]")
    print(result.final_answer)
    print("\n[bold]Evaluation[/bold]")
    print(result.evaluation.model_dump() if result.evaluation else {})
    print("\n[bold]Reflection[/bold]")
    print(result.reflection.model_dump() if result.reflection else {})

@app.command()
def heuristics(domain: str = "healthcare", tenant_id: str = "demo"):
    items = memory.list_heuristics(tenant_id, domain)
    for h in items:
        print(f"- v{h.version} [{h.memory_type}] {h.text} score={h.quality_score}")

if __name__ == "__main__":
    app()
