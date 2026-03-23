# Sumario dos Codigos

## Codigos comparados

- `../AutoGen/examples/01_basic_agent_chat.py` vs `agentscope_equivalents/01_basic_agent_chat.py`
  Leitura: mesma saida final; vantagem AutoGen pelo replay nativo.
- `../AutoGen/examples/02_tools_file_explorer.py` vs `agentscope_equivalents/02_tools_file_explorer.py`
  Leitura: mesma saida final; vantagem AgentScope na explicitacao de Toolkit e blocos de ferramenta.
- `../AutoGen/examples/04_multi_agent_handoff.py` vs `agentscope_equivalents/04_multi_agent_handoff.py`
  Leitura: mesma saida final; sem vencedor absoluto, porque AutoGen ganha em concisao e AgentScope ganha em topologia explicita.
- `../AutoGen/examples/05_planner_executor.py` vs `agentscope_equivalents/05_planner_executor.py`
  Leitura: mesma saida final; sem vencedor absoluto, porque o trade-off real e concisao versus controle arquitetural.
- `../AutoGen/examples/06_reflection_loop.py` vs `agentscope_equivalents/06_reflection_loop.py`
  Leitura: mesma saida final; vantagem AutoGen porque o padrao ja existia pronto no recorte analisado.
- `../AutoGen/examples/09_human_in_the_loop.py` vs `agentscope_equivalents/09_human_in_the_loop.py`
  Leitura: mesma saida final; sem vantagem clara neste exemplo isolado.

## Infraestrutura usada na comparacao

- AutoGen:
  - `../AutoGen/src/autogen_infrastructure/agents_factory.py`
  - `../AutoGen/src/autogen_infrastructure/model_client.py`
  - `../AutoGen/src/autogen_infrastructure/orchestrators.py`
  - `../AutoGen/src/autogen_infrastructure/output_writer.py`
  - `../AutoGen/src/autogen_infrastructure/tools_registry.py`
- AgentScope:
  - `agentscope_equivalents/common.py`
  - `dynamic_demo.py`
  - `streamlit_app.py`
  - `scripts/run_agentscope_examples.py`

## O que o AutoGen traz pronto neste recorte

- `ReplayChatCompletionClient` e `build_replay_assistant(...)`
  Impacto: replay offline deterministico com pouco codigo.
- `tool_call_result(...)`
  Impacto: simula tool calls no proprio fluxo de replay.
- `RoundRobinGroupChat(...)`
  Impacto: resolve equipes turn-based simples sem ter de expor manualmente o grafo.
- `run_agent_example(...)` e `output_writer/export_task_result(...)`
  Impacto: padroniza transcript e artefatos de laboratorio.

## O que o AgentScope traz pronto neste recorte

- `MsgHub(...)`
  Impacto: deixa explicita a topologia de comunicacao entre agentes.
- `sequential_pipeline(...)` e `fanout_pipeline(...)`
  Impacto: facilita modelar sequencia, concorrencia e recombinacao.
- `Toolkit()` com `ToolUseBlock` e `ToolResultBlock`
  Impacto: melhora observabilidade e extensao do ciclo de ferramenta.
- `ReActAgent(...)` com memoria, skills e MCP no ecossistema
  Impacto: oferece base mais ampla para sistemas de agentes que vao crescer.
