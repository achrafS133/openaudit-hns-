# Ports printed by streamlit: app 8501 (default), agent dashboard 8502.
APP_PORT=8501
AGENT_PORT=8502
PY=.venv/Scripts/python

.PHONY: app agent test reproduce dossier screenshots

app:
	$(PY) -m streamlit run app.py --server.port $(APP_PORT) --server.headless true

agent:
	$(PY) -m streamlit run agent/dashboard.py --server.port $(AGENT_PORT) --server.headless true

test:
	$(PY) -m pytest -q

reproduce:
	$(PY) scripts/export_cv.py
	$(PY) scripts/validate_submission.py

dossier:
	$(PY) scripts/generate_audit_queue.py
	$(PY) scripts/generate_dossier.py

screenshots:
	$(PY) scripts/capture_screenshots.py
