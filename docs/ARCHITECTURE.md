# Architecture

Mermaid files in [docs/diagrams/](diagrams/) are the source of truth. The same diagrams are embedded in [README.md](../README.md#architecture) and [README.fr.md](../README.fr.md#architecture).

Palette: navy `#1f4e79`, amber `#c47b2b`, white text, labeled arrows. Flowcharts use `classDef`. The sequence, the entity diagram, and the provider flowchart also set Mermaid theme variables to those colors.

`mmdc` is not installed in the stage 4 environment. Compile status: **not verified**. `npm` is present. The Mermaid CLI was not installed.

Eraser namespace: `user-eraser`. `get_me` succeeded. `create_diagram` refused a private file, then refused a new shared file because the plan is at its file limit. The three existing Eraser files belong to other work and were not modified. No `.eraser` source and no rendered image were saved. No Eraser URL is linked from the README.

## What the pictures say

The app on port 8501 and the agent dashboard on port 8502 read `submission.csv`. They do not rewrite it. Training and day-blocked cross-validation use `data/energy_shifts_train.csv` only. The evaluation file is scored and is never used for a metric. Python tools compute every number. The language model routes and phrases. A human decides. The score does not stop a line.

Ports are `APP_PORT=8501` and `AGENT_PORT=8502` in the Makefile. Stage 4 did not start Streamlit.

The state diagram is the human path. `Confirmed` and `Dismissed` are not columns. SOUBAI Zakaria validates those words. See [AUDIT_PLAYBOOK.md](AUDIT_PLAYBOOK.md).

## architecture.mmd

```mermaid
flowchart TD
    classDef navy fill:#1f4e79,color:#ffffff,stroke:#163a5c
    classDef amber fill:#c47b2b,color:#ffffff,stroke:#8d5a1e

    subgraph sources [Official files]
        trainCsv["energy_shifts_train.csv"]
        evalCsv["energy_shifts_evaluation.csv"]
    end

    subgraph scoring [Scoring]
        folds["TimeSeriesSplit, 5 folds, by day"]
        retained["Calibrated logistic regression"]
        rankStep["Rank by descending score"]
    end

    subgraph deliverable [Deliverable]
        submission["submission.csv"]
    end

    subgraph surfaces [Surfaces]
        app["Streamlit app, port 8501"]
        dash["Agent dashboard, port 8502"]
        cli["run_cli.py"]
    end

    subgraph agentBox [Agent]
        llm["LLM routes and phrases"]
        tools["Python tools compute numbers"]
    end

    human["Human auditor"]

    trainCsv -->|"fit and cross-validation only"| folds
    folds -->|"keep if mean PR-AUC is within 0.01"| retained
    evalCsv -->|"score only, no metric"| retained
    retained -->|"probability of yes"| rankStep
    rankStep -->|"sample_id, score, rank, prediction"| submission
    submission -->|"read, do not rewrite"| app
    submission -->|"read, do not rewrite"| dash
    trainCsv -->|"train-only day split"| cli
    evalCsv -->|"top 10 scores, no metric"| cli
    dash -->|"question"| llm
    llm -->|"tool name"| tools
    tools -->|"JSON"| llm
    tools -->|"read scores"| submission
    app -->|"ranked list"| human
    dash -->|"explanation"| human
    human -->|"human decides"| app

    class trainCsv,evalCsv,submission,tools,folds navy
    class retained,rankStep,app,dash,cli,llm,human amber
```

## agent-sequence.mmd

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'actorBkg': '#1f4e79', 'actorTextColor': '#ffffff', 'actorBorder': '#1f4e79', 'signalColor': '#c47b2b', 'signalTextColor': '#1f4e79'}}}%%
sequenceDiagram
    autonumber
    actor Auditor
    participant Dash as Dashboard
    participant Agent as answer
    participant Provider as LLM provider
    participant Tool as Python tool

    Auditor->>Dash: question
    Dash->>Agent: answer question
    Agent->>Provider: route at temperature 0
    alt provider unavailable
        Agent->>Agent: next provider, or keyword router
    end
    Provider-->>Agent: tool name and arguments
    Agent->>Tool: execute
    Tool-->>Agent: JSON computed in Python
    Agent->>Provider: phrase from that JSON
    Provider-->>Agent: sentence
    Agent->>Agent: drop numbers absent from the JSON
    Agent-->>Dash: sentence and provider notice
    Dash-->>Auditor: text, table, optional PDF
```

## schema.mmd

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#1f4e79', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#1f4e79', 'lineColor': '#c47b2b'}}}%%
erDiagram
    TRAIN {
        string sample_id
        string observation_date
        string segment
        float consumption_gap_pct
        float idle_time_pct
        float load_variability_pct
        string target
        string split
    }
    EVALUATION {
        string sample_id
        string observation_date
        string segment
        float consumption_gap_pct
        float idle_time_pct
        float load_variability_pct
        string split
    }
    SUBMISSION {
        string sample_id
        float score
        int rank
        string prediction
    }
    OOF_PREDICTIONS {
        int fold
        string sample_id
        string segment
        float score
        int y
    }
    TRAIN ||--o{ OOF_PREDICTIONS : "day-blocked folds"
    EVALUATION ||--|| SUBMISSION : "same sample_id"
```

## ml-pipeline.mmd

```mermaid
flowchart TD
    classDef navy fill:#1f4e79,color:#ffffff,stroke:#163a5c
    classDef amber fill:#c47b2b,color:#ffffff,stroke:#8d5a1e

    days["Train rows ordered by day"]
    split["TimeSeriesSplit, n_splits 5"]
    dummy["DummyClassifier, strategy prior"]
    logistic["Calibrated logistic, sigmoid, 3 inner folds"]
    boosting["HistGradientBoosting, max_depth 3"]
    compare["Mean PR-AUC across the 5 folds"]
    keep["Retain logistique_calibree"]
    full["Fit on the full train file"]
    scored["Score the evaluation file"]
    yesNode["prediction yes"]
    noNode["prediction no"]

    days -->|"a day is not split"| split
    split --> dummy
    split --> logistic
    split --> boosting
    dummy --> compare
    logistic --> compare
    boosting --> compare
    compare -->|"within 0.01 of the best PR-AUC"| keep
    keep -->|"all training rows"| full
    full -->|"no metric on evaluation"| scored
    scored -->|"score greater than or equal to 0.5"| yesNode
    scored -->|"score below 0.5"| noNode

    class days,split,dummy,boosting,compare,scored navy
    class logistic,keep,full,yesNode,noNode amber
```

## human-validation.mmd

```mermaid
stateDiagram-v2
    classDef navy fill:#1f4e79,color:#ffffff,stroke:#163a5c
    classDef amber fill:#c47b2b,color:#ffffff,stroke:#8d5a1e

    [*] --> Scored
    Scored --> Flagged: score at least 0.5, or the user asks for an audit
    Flagged --> UnderReview: a person opens the shift
    UnderReview --> Confirmed: the person confirms the drift
    UnderReview --> Dismissed: the person dismisses the flag
    Confirmed --> [*]
    Dismissed --> [*]

    class Scored,Flagged navy
    class UnderReview,Confirmed,Dismissed amber
```

## provider-chain.mmd

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'lineColor': '#c47b2b'}}}%%
flowchart TD
    classDef navy fill:#1f4e79,color:#ffffff,stroke:#163a5c
    classDef amber fill:#c47b2b,color:#ffffff,stroke:#8d5a1e

    question["Question"]
    selected{"LLM_PROVIDER"}
    nvidia["NvidiaProvider"]
    ollama["OllamaProvider"]
    rules["NullProvider, rules mode"]
    tool["Python tool"]
    phrase["Phrase from the tool JSON"]
    guard["Drop numbers absent from the JSON"]

    question --> selected
    selected -->|"nvidia"| nvidia
    selected -->|"ollama, or unset"| ollama
    selected -->|"none"| rules
    nvidia -->|"unavailable"| ollama
    ollama -->|"unavailable"| rules
    nvidia -->|"temperature 0"| tool
    ollama -->|"temperature 0"| tool
    rules -->|"keyword router"| tool
    tool -->|"JSON"| phrase
    phrase --> guard

    class question,selected,rules,tool,guard navy
    class nvidia,ollama,phrase amber
```
