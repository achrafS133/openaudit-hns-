# Agent d'audit énergétique

Assistant local pour le sujet Dislog / DMD « Détecter les dérives énergétiques ». Python calcule les chiffres à partir de `submission.csv`. Le modèle local (Ollama, `llama3.2`) choisit un outil et reformule le résultat. Il ne classe pas et n'invente pas de nombre.

Les fichiers sont synthétiques. Le score ne déclenche aucun arrêt : le responsable d'audit décide.

## Lancer

Ollama est optionnel. Sans lui, l'agent répond avec des modèles de phrase et affiche `[mode règles: Ollama indisponible]`.

```bash
ollama serve
ollama pull llama3.2
python -m agent.explain
python -m agent.cli
streamlit run agent/dashboard.py
```

`OLLAMA_MODEL` et `OLLAMA_HOST` changent le modèle et l'adresse (défauts : `llama3.2`, `http://localhost:11434`). `OLLAMA_TIMEOUT` est en secondes (défaut : 60).

## Fournisseurs

Le fournisseur par défaut est Ollama, sur la machine. `LLM_PROVIDER` vaut `ollama`, `nvidia` ou `none`. Si la variable est absente, le choix est `ollama`.

`none` est le mode règles : les phrases modèles, sans appel de modèle. La classe correspondante est `NullProvider`.

NVIDIA est optionnel. Le client envoie `POST {NVIDIA_BASE_URL}/chat/completions` avec `requests`. Le paquet `openai` n'est pas utilisé. La clé est `NVIDIA_API_KEY`. Les identifiants de modèle viennent de `NVIDIA_ROUTER_MODEL` et de `NVIDIA_PHRASE_MODEL`. S'il n'y a pas de modèle de phrase, le routeur est réutilisé. Si le modèle demandé n'est pas défini, l'appel échoue avec un message clair. Aucun identifiant de modèle n'est écrit dans le code. La base par défaut est `https://integrate.api.nvidia.com/v1`.

Le routage et la phrase partent à température 0, sans flux. Les consignes sont réunies dans un seul message système. Un HTTP 429 est rejoué avec un délai exponentiel et une gigue (`NVIDIA_MAX_RETRIES`, défaut 3). `NVIDIA_TIMEOUT` est en secondes (défaut 60).

Repli : NVIDIA, puis Ollama, puis le mode règles. La réponse nomme le fournisseur qui a réellement répondu, par exemple `[provider: ollama]` ou `[mode règles: Ollama indisponible]` avec `[provider: rules]`. Les outils Python ne changent pas. Le modèle ne calcule pas les chiffres.

### Vie privée

Vers NVIDIA ne partent que la question, la consigne système et le JSON de l'outil (agrégats, top-K, explication). Pas le CSV brut. Pas le tableau complet.

### Limites

Les limites de débit dépendent du compte et du modèle. Elles ne sont pas fixées dans ce dépôt.

```mermaid
flowchart TD
    question[Question] --> selected{LLM_PROVIDER}
    selected -->|nvidia| nvidia[NvidiaProvider]
    selected -->|ollama or unset| ollama[OllamaProvider]
    selected -->|none| rules[NullProvider rules mode]
    nvidia -->|failure or missing key| ollama
    ollama -->|failure| rules
    nvidia --> tool[Python tool]
    ollama --> tool
    rules --> tool
    tool --> phrase[Phrase from the tool JSON]
    phrase --> guard[Drop ungrounded numbers]
```

### Variables

| Variable | Role |
| --- | --- |
| `LLM_PROVIDER` | `ollama` (default), `nvidia`, or `none` |
| `NVIDIA_API_KEY` | Bearer token. Empty when unused. |
| `NVIDIA_ROUTER_MODEL` | Routing model. Required for NVIDIA. |
| `NVIDIA_PHRASE_MODEL` | Phrasing model. Falls back to the router model. |
| `NVIDIA_BASE_URL` | Default `https://integrate.api.nvidia.com/v1` |
| `NVIDIA_TIMEOUT` | Seconds. Default 60. |
| `NVIDIA_MAX_RETRIES` | Extra attempts after HTTP 429. Default 3. |
| `OLLAMA_MODEL` | Default `llama3.2` |
| `OLLAMA_HOST` | Default `http://localhost:11434` |
| `OLLAMA_TIMEOUT` | Seconds. Default 60. |

Copy `.env.example` to `.env`. `.env` stays out of git. `scripts/list_nvidia_models.py` prints model ids from `GET /v1/models` and does not print the key.

```bash
python -m agent.eval_agent --provider ollama --provider nvidia --report reports/agent_eval_providers.md
```

Fallback is off during that comparison, so each row is one provider. A provider that was not called is `not run`.

## Providers (English)

The default provider is local Ollama. Set `LLM_PROVIDER` to `ollama`, `nvidia`, or `none`. Unset means `ollama`. `none` is rules mode (`NullProvider`): template sentences, no model call.

NVIDIA is optional. It uses `requests` against the OpenAI-compatible chat completions endpoint. Routing and phrasing use temperature 0, one system message, and no streaming. On failure or a missing key the chain is NVIDIA, then Ollama, then rules mode. The answer states which provider actually answered.

Only the question, the system instruction, and the tool JSON are sent to NVIDIA. Raw CSV text and full dataframes are not. Rate limits depend on the account and the model. Model ids come from the environment, not from the source.

La note HTML est écrite dans `reports/` par l'outil `audit_dashboard`, ou par le bouton du tableau de bord.

## Vérifier

```bash
pytest -q
python -m agent.eval_agent
```

`pytest` ne contacte pas Ollama. Le script d'évaluation pose 10 questions et affiche le taux de réponses ancrées et le taux de bon routage.
