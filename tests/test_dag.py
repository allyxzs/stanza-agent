"""DAG: concorrência limitada por semáforo e retries ligados às settings."""

import asyncio

import pytest

from stanza.core.dag import DAGTaskNode, SelfHealingDAGOrchestrator


@pytest.mark.asyncio
async def test_max_concurrency_one_serializes_layer():
    current = {"n": 0, "peak": 0}

    async def slow(ctx):
        current["n"] += 1
        current["peak"] = max(current["peak"], current["n"])
        await asyncio.sleep(0.02)
        current["n"] -= 1
        return True

    dag = SelfHealingDAGOrchestrator(max_concurrency=1)
    for i in range(4):
        dag.add_node(DAGTaskNode(f"n{i}", "slow", slow))
    await dag.execute()
    assert current["peak"] == 1


@pytest.mark.asyncio
async def test_unbounded_concurrency_runs_layer_in_parallel():
    current = {"n": 0, "peak": 0}

    async def slow(ctx):
        current["n"] += 1
        current["peak"] = max(current["peak"], current["n"])
        await asyncio.sleep(0.02)
        current["n"] -= 1
        return True

    dag = SelfHealingDAGOrchestrator()
    for i in range(4):
        dag.add_node(DAGTaskNode(f"n{i}", "slow", slow))
    await dag.execute()
    assert current["peak"] == 4


@pytest.mark.asyncio
async def test_cycle_detection_still_raises():
    async def noop(ctx):
        return True

    dag = SelfHealingDAGOrchestrator()
    dag.add_node(DAGTaskNode("a", "x", noop, dependencies=["b"]))
    dag.add_node(DAGTaskNode("b", "x", noop, dependencies=["a"]))
    with pytest.raises(ValueError, match="Cycle"):
        await dag.execute()
