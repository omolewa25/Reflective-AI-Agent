from reflective_agents.enterprise.auth import ApiKeyAuthProvider, RBACPolicy
from reflective_agents.enterprise.observability import Telemetry
from reflective_agents.enterprise.benchmarks import BenchmarkCase, BenchmarkSuite
from reflective_agents.memory.compression import MemoryCompressor
from reflective_agents.core.models import Heuristic
from reflective_agents.enterprise.reviews import HumanReviewQueue, ReviewItem
from reflective_agents.enterprise.marketplace import MarketplaceRegistry, MarketplacePackage
from reflective_agents.enterprise.learning import ERLLearningStrategy


def test_auth_and_rbac():
    principal = ApiKeyAuthProvider().authenticate("dev-key")
    assert RBACPolicy().allowed(principal, "runs:create")


def test_telemetry_records():
    t = Telemetry()
    with t.trace("unit"):
        pass
    t.record_metric("x", 1)
    assert t.summary()["spans"] == 1
    assert t.summary()["metrics"] == 1


def test_memory_compression_merges():
    hs = [Heuristic(text="Always verify medication before summarizing", quality_score=.8), Heuristic(text="Always verify medication before final answer", quality_score=.7)]
    report = MemoryCompressor().compress(hs)
    assert report.original_count == 2
    assert report.compressed_count <= 2


def test_review_marketplace_learning():
    q = HumanReviewQueue()
    item = q.submit(ReviewItem(text="Check allergies"))
    assert q.decide(item.id, "approved").status == "approved"
    reg = MarketplaceRegistry()
    reg.publish(MarketplacePackage(name="demo", kind="agent"))
    assert reg.list("agent")[0].name == "demo"
    assert ERLLearningStrategy().score("verify the final answer") > 0
