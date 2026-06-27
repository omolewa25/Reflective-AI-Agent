from fastapi.testclient import TestClient
from reflective_agents.api.main import app
from reflective_agents.platform.security import SecurityGuard
from reflective_agents.platform.prompts import PromptRegistry
from reflective_agents.memory.vectors import InMemoryVectorStore, VectorRecord
from reflective_agents.platform.workflows import WorkflowDefinition, WorkflowRunner

client = TestClient(app)

def test_open_source_endpoints():
    r = client.get('/open-source/extensions')
    assert r.status_code == 200
    assert 'plugin_architecture' in r.json()['capabilities']
    scan = client.post('/security/scan', json={'text':'email me at test@example.com api_key=abc'})
    assert scan.status_code == 200
    assert len(scan.json()['findings']) >= 2
    providers = client.get('/providers')
    assert 'echo' in providers.json()['providers']

def test_prompt_registry_diff():
    reg = PromptRegistry()
    reg.add('x', 'hello')
    reg.add('x', 'hello world')
    assert '-hello' in reg.diff('x', 1, 2)

def test_vector_store_search():
    store = InMemoryVectorStore()
    store.upsert([VectorRecord(id='a', text='alpha', vector=[1,0]), VectorRecord(id='b', text='beta', vector=[0,1])])
    assert store.search([1,0], top_k=1)[0][0].id == 'a'

def test_workflow_runner():
    wf = WorkflowDefinition.from_yaml('''
name: demo
steps:
  - name: first
    action: echo
    config:
      value: ok
''')
    runner = WorkflowRunner({'echo': lambda state, cfg: cfg['value']})
    assert runner.run(wf)['first'] == 'ok'
