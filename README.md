# Comparacao AutoGen x AgentScope

Esta pasta consolida uma comparacao entre o repositorio local `AutoGen` e o repositorio local `agentscope`, usando os exemplos do AutoGen como referencia principal.

## Base analisada

- AutoGen local: branch `feat/example10-local-backends-docstrings`, commit `e7b7aaf` de `2026-03-09`
- AgentScope local: branch `main`, commit `88fe290e` de `2026-01-29`
- Modelo visual de apresentacao usado: `../Apresentacao_Modelo/Master Shell-LLM 2026.pptx`

## O que foi feito

- Foram selecionados 6 cenarios do AutoGen para comparacao.
- As saidas de referencia do AutoGen foram copiadas para `outputs/autogen/`.
- Foram construidos equivalentes executaveis em AgentScope em `agentscope_equivalents/`.
- As saidas geradas do AgentScope foram salvas em `outputs/agentscope/`.
- O consolidado tecnico foi salvo em `comparison_manifest.json`.

## Mapeamento dos cenarios

| Cenario | AutoGen | AgentScope | Status no AgentScope | Saida final |
| --- | --- | --- | --- | --- |
| Agente unico | `../AutoGen/examples/01_basic_agent_chat.py` | `agentscope_equivalents/01_basic_agent_chat.py` | Equivalente construido | Igual |
| Ferramenta de arquivos | `../AutoGen/examples/02_tools_file_explorer.py` | `agentscope_equivalents/02_tools_file_explorer.py` | Equivalente construido | Igual |
| Handoff multiagente | `../AutoGen/examples/04_multi_agent_handoff.py` | `agentscope_equivalents/04_multi_agent_handoff.py` | Equivalente construido | Igual |
| Planner + executor | `../AutoGen/examples/05_planner_executor.py` | `agentscope_equivalents/05_planner_executor.py` | Equivalente construido | Igual |
| Loop de reflexao | `../AutoGen/examples/06_reflection_loop.py` | `agentscope_equivalents/06_reflection_loop.py` | Nao havia exemplo oficial equivalente; versao construida | Igual no resultado final |
| Human-in-the-loop | `../AutoGen/examples/09_human_in_the_loop.py` | `agentscope_equivalents/09_human_in_the_loop.py` | Nao havia exemplo oficial equivalente; versao construida | Igual |

## Onde olhar primeiro

- Analise detalhada: `comparacao_codigo_e_saida.md`
- Sumario dos codigos: `sumario_codigos.md`
- Manifesto tecnico: `comparison_manifest.json`
- Conteudo comparativo compartilhado: `comparison_content.py`
- Exemplos AgentScope criados: `agentscope_equivalents/`
- Saidas AutoGen: `outputs/autogen/`
- Saidas AgentScope: `outputs/agentscope/`
- Script de execucao AgentScope: `scripts/run_agentscope_examples.py`
- Script de consolidacao: `scripts/build_comparison_assets.py`
- App de demo dinamica: `streamlit_app.py`
- Script de geracao da apresentacao: `scripts/build_presentation.py`

## Resumo rapido

- Nos 6 cenarios escolhidos, a saida final do AgentScope foi alinhada com a saida final do AutoGen.
- Isso nao significa equivalencia de framework: as diferencas mais importantes apareceram no nivel de codigo, das primitives disponiveis e do custo de montagem.
- AutoGen ficou mais forte para replay, demos curtas e exportacao padronizada de artefatos.
- AgentScope ficou mais forte para topologia explicita, Toolkit, observabilidade, memoria, skills e MCP.
- Quando nao houve vantagem real de framework, isso foi marcado explicitamente como `Sem vantagem clara`.

## Demo ao vivo

Para abrir a demonstracao Streamlit:

```powershell
cd Comparacao_Autogen_Agentescope
..\.venv\Scripts\streamlit.exe run streamlit_app.py
```

No app voce pode:

- escolher um dos 6 cenarios
- editar um input geral e gerar a comparacao
- ver primeiro os codigos comentados e o que cada framework permite ou nao permite fazer naquele exemplo
- ver a saida do AutoGen e a saida do AgentScope lado a lado
- ver o veredito do cenario como `Vantagem AutoGen`, `Vantagem AgentScope` ou `Sem vantagem clara`
- inspecionar transcript e tool calls dos dois frameworks
- ver um sumario dos codigos comparados e das capacidades exclusivas de cada framework
- ver uma matriz clara do que cada framework permite ou nao permite fazer neste recorte
