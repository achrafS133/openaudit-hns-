# Provider evaluation

Same 10 questions as `python -m agent.eval_agent`. Fallback is off, so each row is that provider only. A figure that was not measured is `not run`.

This NVIDIA run set `NVIDIA_TIMEOUT` to 120 seconds. The code default is 60. No HTTP 429 occurred. Ollama was not called: nothing accepted connections on `localhost:11434`.

| provider | model | grounded-answer rate | routing accuracy | median latency (s) | 429 count | note |
| --- | --- | --- | --- | --- | --- | --- |
| none | rules | 10/10 = 100.0% | 10/10 = 100.0% | 0.003794 | 0 |  |
| ollama | llama3.2 | not run | not run | not run | not run | not run: Ollama is not accepting connections at localhost:11434 |
| nvidia | router nvidia/nemotron-3.5-bolt-e4b; phrase nvidia/nemotron-3.5-lightning-30b-a3b | 10/10 = 100.0% | 10/10 = 100.0% | 18.382405 | 0 |  |
