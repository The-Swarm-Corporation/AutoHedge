from datetime import datetime
from unittest.mock import Mock, patch

import autohedge.main as main_module
from autohedge import workers
from autohedge.main import AutoHedge


def test_build_director_creates_fresh_agent_graph():
    first = workers.build_director()
    second = workers.build_director()

    assert first is not second
    assert first.short_memory is not second.short_memory
    assert len(first.handoffs) == 4
    assert len(second.handoffs) == 4
    for a, b in zip(first.handoffs, second.handoffs):
        assert a is not b
        assert a.agent_name == b.agent_name
        assert a.short_memory is not b.short_memory


def test_fresh_agents_start_without_conversation_history():
    director = workers.build_director()

    for agent in [director, *director.handoffs]:
        roles = {
            message.get("role")
            for message in agent.short_memory.conversation_history
        }
        assert roles <= {"System", agent.agent_name}


def test_system_suffix_uses_current_time_on_each_call():
    fake_datetime = Mock()
    fake_datetime.now.side_effect = [
        datetime(2026, 1, 1, 9, 30),
        datetime(2026, 1, 2, 10, 45),
    ]

    with patch.object(workers, "datetime", fake_datetime):
        first = workers._system_suffix()
        second = workers._system_suffix()

    assert (
        "Current date and time (use this as now): "
        "Thursday, January 01, 2026 at 09:30"
    ) in first
    assert (
        "Current date and time (use this as now): "
        "Friday, January 02, 2026 at 10:45"
    ) in second


def test_run_builds_a_new_director_for_every_call(tmp_path):
    built = []

    class FakeDirector:
        def __init__(self, index):
            self.index = index

        def run(self, task=None):
            return f"result-{self.index}-{task}"

    def fake_build_director():
        director = FakeDirector(len(built))
        built.append(director)
        return director

    with patch.object(
        main_module,
        "build_director",
        side_effect=fake_build_director,
    ):
        system = AutoHedge(output_dir=str(tmp_path))
        first = system.run("first task")
        second = system.run("second task")

    assert len(built) == 2
    assert built[0] is not built[1]
    assert "result-0-first task" in str(first)
    assert "result-1-second task" in str(second)


def test_module_level_agents_remain_available():
    assert workers.director_agent.agent_name == "Trading-Director"
    assert [agent.agent_name for agent in workers.ALL_AGENTS] == [
        "Sentiment-Agent",
        "Risk-Manager",
        "Execution-Agent",
        "Quant-Analyst",
    ]
