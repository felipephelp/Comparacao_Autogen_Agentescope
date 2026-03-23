# Comparacao de Codigo e Saida

## Escopo

A comparacao foi feita usando os exemplos do AutoGen como ponto de partida. Quando nao havia um exemplo correspondente no AgentScope, foi construida uma versao equivalente em `agentscope_equivalents/`, preservando:

- a mesma tarefa de entrada
- a mesma intencao do fluxo
- a mesma saida final esperada
- ferramentas equivalentes sobre os mesmos arquivos de dados do AutoGen

## Resultado consolidado

Nos 6 cenarios selecionados, o resultado final textual foi igual entre AutoGen e AgentScope. As diferencas mais relevantes apareceram em:

- quantidade de codigo para chegar no mesmo comportamento
- forma de orquestrar multiagentes
- estrategia para execucao deterministica offline
- estrutura do transcript e dos eventos de ferramenta

## Observacao importante sobre o tamanho do codigo

Comparar apenas o arquivo principal de cada exemplo seria injusto.

- No AutoGen, a concisao dos exemplos vem do fato de que o repositorio ja traz uma camada pronta para replay e exportacao em `agents_factory.py`, `orchestrators.py` e `model_client.py`.
- No AgentScope, para reproduzir a mesma experiencia offline e deterministica, foi criada uma camada adaptadora em `agentscope_equivalents/common.py`.

Em outras palavras:

- o AutoGen ja chega com a infraestrutura didatica pronta no repositorio analisado
- o AgentScope ficou equivalente depois que essa infraestrutura foi reconstruida para a comparacao

## Comparacao por cenario

### 1. Agente unico

- AutoGen: `../AutoGen/examples/01_basic_agent_chat.py`
- AgentScope: `agentscope_equivalents/01_basic_agent_chat.py`
- Saidas:
  - AutoGen: `outputs/autogen/01_basic_agent_chat/example_output.txt`
  - AgentScope: `outputs/agentscope/01_basic_agent_chat/example_output.txt`

Observacao:

- AutoGen usa `build_replay_assistant(...)` e fica muito direto para um exemplo didatico.
- AgentScope precisou de um `ScriptedChatModel` no arquivo `agentscope_equivalents/common.py` para obter o mesmo nivel de determinismo offline.
- Na pratica, o exemplo principal do AgentScope ficou apenas um pouco maior, mas isso so foi possivel porque a camada adaptadora ja estava pronta.

### 2. Uso de ferramenta de arquivos

- AutoGen: `../AutoGen/examples/02_tools_file_explorer.py`
- AgentScope: `agentscope_equivalents/02_tools_file_explorer.py`
- Transcripts:
  - AutoGen: `outputs/autogen/02_tools_file_explorer/transcript.md`
  - AgentScope: `outputs/agentscope/02_tools_file_explorer/transcript.md`

Observacao:

- O fluxo logico e o mesmo nos dois casos: requisicao de ferramenta, execucao, resposta final.
- AutoGen representa a chamada com `tool_call_result(...)` no replay.
- AgentScope representa a chamada como `ToolUseBlock` e a execucao como `ToolResultBlock`.
- Diferenca de saida importante: no AgentScope o resultado da ferramenta aparece como mensagem do `system`; no AutoGen ele aparece associado ao proprio agente executor.

### 3. Handoff multiagente

- AutoGen: `../AutoGen/examples/04_multi_agent_handoff.py`
- AgentScope: `agentscope_equivalents/04_multi_agent_handoff.py`

Observacao:

- AutoGen resolve o caso com `RoundRobinGroupChat([planner, analyst], max_turns=2)`.
- AgentScope resolve o mesmo fluxo com `MsgHub(...)` mais `sequential_pipeline([planner, analyst])`.
- O AutoGen fica mais curto quando o padrao desejado ja e exatamente "turnos em round-robin".
- O AgentScope ganha quando voce quer abrir a composicao do fluxo e trocar o padrao de comunicacao sem sair do mesmo ecossistema de pipeline.

### 4. Planner + executor com ferramenta

- AutoGen: `../AutoGen/examples/05_planner_executor.py`
- AgentScope: `agentscope_equivalents/05_planner_executor.py`

Observacao:

- Este e o melhor exemplo para mostrar a diferenca de estilo entre os frameworks.
- AutoGen combina `RoundRobinGroupChat` com replay de tool call e entrega um fluxo muito enxuto.
- AgentScope combina `MsgHub`, `sequential_pipeline`, `Toolkit` e `ToolUseBlock`.
- O codigo do AgentScope fica mais explicito sobre a topologia do fluxo.
- O codigo do AutoGen fica mais enxuto quando o fluxo cabe naturalmente no modelo de equipe round-robin.

### 5. Loop de reflexao

- AutoGen: `../AutoGen/examples/06_reflection_loop.py`
- AgentScope: `agentscope_equivalents/06_reflection_loop.py`

Observacao:

- Nao foi encontrado um exemplo oficial do AgentScope equivalente a esse padrao, entao foi construida uma versao manual com chamadas repetidas ao mesmo agente.
- Aqui aparece uma diferenca interessante de saida:
  - o transcript do AutoGen exportado pelo repositorio mostra so a resposta final
  - o transcript do AgentScope mostra as tres etapas: rascunho, critica e versao final
- Isso sugere duas coisas:
  - o AutoGen do repositorio esta mais focado em artefato final padronizado
  - o AgentScope facilita expor o processo intermediario quando isso interessa para observabilidade

### 6. Human-in-the-loop

- AutoGen: `../AutoGen/examples/09_human_in_the_loop.py`
- AgentScope: `agentscope_equivalents/09_human_in_the_loop.py`

Observacao:

- Nos dois lados a aprovacao humana, nesta comparacao, foi tratada explicitamente em Python via variavel de ambiente.
- Isso e importante: o comportamento comparado aqui nao veio de um primitive "magico" do framework, e sim da orquestracao feita ao redor dele.
- O AgentScope nao trouxe um exemplo oficial pronto equivalente; foi preciso construir.
- O AutoGen local tambem usa controle externo para essa decisao, entao neste cenario a diferenca entre frameworks e menor do que parece a primeira vista.

## Diferencas de saida que realmente importam

### O que ficou igual

- A saida final textual ficou igual nos 6 cenarios.
- A contagem de eventos de ferramenta tambem bateu nos cenarios com ferramenta.

### O que ficou diferente

- Nos cenarios com ferramenta, o AgentScope emite o resultado como mensagem de `system`, enquanto o AutoGen registra o evento sob o agente executor.
- No loop de reflexao, o transcript do AgentScope preserva as etapas intermediarias; o material de referencia do AutoGen exporta apenas a ultima resposta.
- Os nomes das estruturas internas diferem:
  - AutoGen: `FunctionCall`, `ToolCallRequestEvent`, `ToolCallExecutionEvent`
  - AgentScope: `ToolUseBlock`, `ToolResultBlock`

## Pontos positivos e negativos

### AutoGen

Pontos positivos:

- Muito bom para demos deterministicas e testes didaticos por causa do replay pronto no fluxo.
- Multiagente simples fica compacto com `RoundRobinGroupChat`.
- O estilo dos exemplos do repositorio e muito objetivo: entrada, execucao, artefatos, validacao.
- Boa ergonomia quando voce quer enfatizar resultado final e reproducibilidade.

Pontos negativos:

- Fica mais opinado no estilo de orquestracao quando comparado ao AgentScope.
- Para fluxos fora do caminho principal, parte da logica acaba indo para Python ao redor do framework.
- O ecossistema fica espalhado em `autogen_agentchat`, `autogen_ext` e `autogen_core`, o que aumenta a carga cognitiva inicial.

### AgentScope

Pontos positivos:

- A composicao do fluxo e muito flexivel: `ReActAgent`, `Toolkit`, `MsgHub`, `sequential_pipeline`, `fanout_pipeline`.
- O mesmo arcabouco se encaixa bem em cenarios que pedem memoria, habilidades, MCP, avaliacao e observabilidade.
- O transcript intermediario e facil de expor, o que ajuda em debug e analise do processo.
- E um framework forte quando o projeto pede mais controle arquitetural do que apenas um chat em turnos.

Pontos negativos:

- Para reproduzir demos deterministicas no estilo do AutoGen foi necessario criar uma camada adaptadora em `agentscope_equivalents/common.py`.
- O exemplo "simples" tende a herdar mais boilerplate quando o objetivo e apenas mostrar a ideia.
- Sem essa adaptacao, os exemplos oficiais se apoiam mais em modelos reais e chaves externas, o que dificulta reproducao offline.

## Leitura final

Se a prioridade for comparar rapidamente padroes de agentes com saidas estaveis e pouco ruido, o AutoGen ficou mais direto.

Se a prioridade for montar fluxos customizados, multiagentes com topologias variadas e integrar memoria, skills e pipelines mais ricos, o AgentScope fez mais sentido, mesmo cobrando um custo maior de montagem.

Em resumo:

- AutoGen vence em objetividade didatica e reproducibilidade pronta.
- AgentScope vence em flexibilidade arquitetural e composicao de fluxo.
