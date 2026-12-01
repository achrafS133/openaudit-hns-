"""Mission Control dark theme for Streamlit (8501 / 8502)."""

from __future__ import annotations

MISSION_CONTROL_CSS = """
<style>
:root {
  --oa-bg: #0a0a0b;
  --oa-navy: #0f2744;
  --oa-blue: #1f4e79;
  --oa-amber: #f2b45c;
  --oa-muted: #a3a3a3;
  --oa-muted2: #737373;
  --oa-card: #12263f;
  --oa-border: rgba(255, 255, 255, 0.08);
}
.stApp {
  background: linear-gradient(180deg, var(--oa-bg) 0%, #0b1a2d 40%, #0b1a2d 100%);
}
.block-container {
  padding-top: 1.25rem;
  max-width: 1180px;
}
#MainMenu, footer, header { visibility: hidden; }
.oa-hero {
  background: linear-gradient(135deg, var(--oa-navy), var(--oa-blue));
  border: 1px solid var(--oa-border);
  border-radius: 16px;
  padding: 20px 26px;
  color: #fff;
  margin-bottom: 1rem;
}
.oa-hero h1 {
  margin: 0;
  font-size: 1.65rem;
  font-weight: 650;
  letter-spacing: -0.02em;
}
.oa-hero h1 span { color: var(--oa-amber); }
.oa-hero .oa-sub {
  margin: 8px 0 0;
  color: var(--oa-muted);
  font-size: 0.9rem;
  line-height: 1.45;
}
.oa-hero .oa-sub-en {
  margin: 4px 0 0;
  color: var(--oa-muted2);
  font-size: 0.82rem;
}
.oa-badge-hitl {
  display: inline-block;
  margin-top: 10px;
  padding: 4px 10px;
  border-radius: 999px;
  background: rgba(242, 180, 92, 0.15);
  border: 1px solid rgba(242, 180, 92, 0.35);
  color: var(--oa-amber);
  font-size: 0.75rem;
  font-weight: 600;
}
div[data-testid="stMetric"] {
  background: var(--oa-card);
  border: 1px solid var(--oa-border);
  border-radius: 12px;
  padding: 12px 16px;
}
div[data-testid="stTabs"] button {
  font-weight: 600;
}
div[data-testid="stChatMessage"] {
  background: var(--oa-card);
  border-radius: 14px;
  border: 1px solid var(--oa-border);
}
section[data-testid="stSidebar"] {
  background: #0a0f18;
  border-right: 1px solid var(--oa-border);
}
</style>
"""


def inject_theme() -> None:
    """Inject global CSS. Call once after set_page_config."""
    import streamlit as st

    st.markdown(MISSION_CONTROL_CSS, unsafe_allow_html=True)


def hero_html(
    title: str,
    accent: str,
    subtitle_fr: str,
    subtitle_en: str = "",
    hitl: str = "Human-in-the-loop · Décision humaine obligatoire",
) -> str:
    en = f'<p class="oa-sub-en">{subtitle_en}</p>' if subtitle_en else ""
    return f"""
<div class="oa-hero">
  <h1>{title}<span>{accent}</span></h1>
  <p class="oa-sub">{subtitle_fr}</p>
  {en}
  <span class="oa-badge-hitl">{hitl}</span>
</div>
"""