"""Interactive audit assistant: python -m agent.cli"""

from __future__ import annotations

from agent.agent import answer


def main() -> None:
    print("Energy Audit Agent. Empty line or 'quit' to stop.")
    history: list[dict] = []
    while True:
        try:
            question = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not question or question.lower() in {"quit", "exit"}:
            break
        result = answer(question, history)
        print(result["answer"])
        print()
        history.append({"question": question, "answer": result["answer"]})
        history = history[-3:]


if __name__ == "__main__":
    main()
