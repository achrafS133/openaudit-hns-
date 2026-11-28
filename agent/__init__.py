"""Energy audit assistant. Numbers come from Python tools, not from the LLM."""

__all__ = ["answer"]


def answer(*args, **kwargs):
    from agent.agent import answer as _answer

    return _answer(*args, **kwargs)
