"""
AutoHedge workers: Pydantic output models and agents for thesis
generation, risk assessment, execution, and quantitative analysis.
"""

from datetime import datetime

from swarms import Agent

from autohedge.prompts import (
    DIRECTOR_PROMPT,
    EXECUTION_PROMPT,
    QUANT_PROMPT,
    RISK_PROMPT,
    SENTIMENT_PROMPT,
)
from autohedge.tools.exa_search_tool import exa_search


def _system_suffix() -> str:
    """Return the current-date suffix for agent system prompts."""
    now = datetime.now()
    date_time_line = now.strftime("%A, %B %d, %Y at %H:%M")
    if now.tzinfo:
        date_time_line += f" {now.tzname() or ''}"
    return (
        "\n\nCurrent date and time (use this as now): "
        f"{date_time_line.strip()}"
    )


def build_agents() -> tuple[Agent, list[Agent]]:
    """Build a fresh trading director and its handoff agents.

    Each call creates new ``Agent`` instances with empty conversation
    memory and system prompts stamped with the current date and time, so
    repeated runs cannot reuse earlier output or a stale clock.

    Returns
    -------
    tuple[Agent, list[Agent]]
        The director agent and its handoff agents.
    """
    suffix = _system_suffix()

    sentiment_agent = Agent(
        agent_name="Sentiment-Agent",
        system_prompt=SENTIMENT_PROMPT + suffix,
        model_name="gpt-4o-mini",
        verbose=True,
        max_loops=1,
        tools=[exa_search],
    )

    risk_agent = Agent(
        agent_name="Risk-Manager",
        system_prompt=RISK_PROMPT.strip()
        + "\n\nWhen you receive a message, it will contain:\nStock, Thesis, Quant Analysis.\n\nProvide risk assessment including:\n1. Recommended position size\n2. Maximum drawdown risk\n3. Market risk exposure\n4. Overall risk score"
        + suffix,
        model_name="gpt-4.1",
        output_type="str",
        max_loops=1,
        verbose=True,
        context_length=16000,
    )

    execution_agent = Agent(
        agent_name="Execution-Agent",
        system_prompt=EXECUTION_PROMPT.strip()
        + "\n\nWhen you receive a message, it will contain:\nStock, Thesis, Risk Assessment.\n\nGenerate trade order including:\n1. Order type (market/limit)\n2. Quantity\n3. Entry price\n4. Stop loss\n5. Take profit\n6. Time in force"
        + suffix,
        model_name="gpt-4.1",
        output_type="str",
        max_loops=1,
        verbose=True,
        context_length=16000,
    )

    quant_agent = Agent(
        agent_name="Quant-Analyst",
        system_prompt=QUANT_PROMPT.strip()
        + "\n\nWhen you receive a message, it will contain:\nStock and Thesis from your Director.\n\nGenerate quantitative analysis with: ticker, technical_score (0-1), volume_score (0-1), trend_strength (0-1), volatility, probability_score (0-1), key_levels (support, resistance, pivot)."
        + suffix,
        model_name="gpt-4.1",
        output_type="str",
        max_loops=1,
        verbose=True,
        context_length=16000,
    )

    handoffs = [
        sentiment_agent,
        risk_agent,
        execution_agent,
        quant_agent,
    ]
    director = Agent(
        agent_name="Trading-Director",
        system_prompt=DIRECTOR_PROMPT + suffix,
        model_name="gpt-4.1",
        max_loops=1,
        handoffs=handoffs,
    )
    return director, handoffs


def build_director() -> Agent:
    """Build a fresh trading director with its own handoff agents."""
    director, _ = build_agents()
    return director


# Module-level agents kept for backwards compatibility and ``__main__``.
# ``AutoHedge.run()`` builds fresh agents per run via ``build_director()``
# so conversation memory and the timestamp do not leak between runs.
director_agent, ALL_AGENTS = build_agents()


if __name__ == "__main__":
    output = director_agent.run(
        "Analyze the stock market and provide a thesis on the overall market position and expected trends."
    )
    print(output)
