"""OpenAudit chat. Answers come from submission.csv through the Python tools."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Streamlit puts this folder first on the path, which makes agent.py hide the package.
sys.path.insert(0, str(ROOT))
loaded = sys.modules.get("agent")
if loaded is not None and not hasattr(loaded, "__path__"):
    del sys.modules["agent"]


from ui.theme import hero_html, inject_theme


def _rows_from_result(result: dict) -> list[dict]:
    """Rows the tool read. Scores and ranks are the submission columns."""
    payload = result.get("tool_result") or {}
    if isinstance(payload.get("rows"), list):
        return payload["rows"]
    if payload.get("sample_id") and payload.get("score") is not None:
        return [payload]
    return []


def render() -> None:
    import pandas as pd
    import streamlit as st

    from agent.agent import answer

    st.set_page_config(page_title="OpenAudit · Agent", page_icon="🛡️", layout="centered")
    inject_theme()
    st.markdown(
        hero_html(
            "Open",
            "Audit",
            "Questions en langage naturel — scores et rangs lus dans submission.csv via outils Python.",
            "LLM routes and phrases only · deterministic tools compute numbers",
        ),
        unsafe_allow_html=True,
    )
    if "audit_messages" not in st.session_state:
        st.session_state.audit_messages = []
    for message in st.session_state.audit_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            rows = _rows_from_result(message) if message["role"] == "assistant" else []
            if rows:
                table = pd.DataFrame(rows)
                keep = [
                    column
                    for column in (
                        "model",
                        "segment",
                        "observation_date",
                        "sample_id",
                        "score",
                        "rank",
                        "audit",
                        "audit_source",
                        "prediction",
                    )
                    if column in table.columns
                ]
                st.caption("Modèle, ligne, temps et audit, lus dans submission.csv")
                st.dataframe(table[keep], hide_index=True, width="stretch")
    for index, message in enumerate(st.session_state.audit_messages):
        pdf_path = (message.get("tool_result") or {}).get("pdf_path") if message["role"] == "assistant" else None
        if not pdf_path:
            continue
        path = Path(pdf_path)
        if not path.is_absolute():
            path = ROOT / path
        if path.is_file():
            st.download_button(
                "Télécharger le devis (PDF)",
                data=path.read_bytes(),
                file_name=path.name,
                mime="application/pdf",
                key=f"pdf-{index}",
            )
    prompt = st.chat_input("Écris à OpenAudit")
    if prompt:
        history = []
        for message in st.session_state.audit_messages:
            if message["role"] == "user":
                history.append({"question": message["content"], "answer": ""})
            elif history:
                history[-1]["answer"] = message["content"]
        with st.spinner("OpenAudit lit submission.csv…"):
            result = answer(prompt, history[-3:])
        st.session_state.audit_messages.append({"role": "user", "content": prompt})
        st.session_state.audit_messages.append(
            {
                "role": "assistant",
                "content": result["answer"],
                "tool": result["tool"],
                "tool_result": result["tool_result"],
            }
        )
        st.rerun()


def main() -> None:
    from streamlit.runtime.scriptrunner import get_script_run_ctx

    if get_script_run_ctx() is None:
        from streamlit.web import cli as stcli

        sys.argv = ["streamlit", "run", str(Path(__file__).resolve())]
        stcli.main()
    else:
        render()


if __name__ == "__main__":
    main()
