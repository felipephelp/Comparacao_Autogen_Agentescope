from __future__ import annotations

SCENARIO_ORDER = [
    "01_basic_agent_chat",
    "02_tools_file_explorer",
    "04_multi_agent_handoff",
    "05_planner_executor",
    "06_reflection_loop",
    "09_human_in_the_loop",
]


FRAMEWORK_EXCLUSIVES = {
    "AutoGen": [
        {
            "item": "ReplayChatCompletionClient + build_replay_assistant",
            "impact": "Entrega replay offline determinístico com pouco código, o que acelera demos, aulas e validações locais.",
        },
        {
            "item": "tool_call_result(...) no fluxo de replay",
            "impact": "Permite simular tool calls e resultados sem ter de montar uma camada adaptadora inteira.",
        },
        {
            "item": "RoundRobinGroupChat",
            "impact": "Resolve equipes turn-based simples sem precisar expor manualmente o grafo de comunicação.",
        },
        {
            "item": "run_agent_example(...) + output_writer/export_task_result(...)",
            "impact": "Padroniza transcript, metadados e artefatos de laboratório de forma nativa no repositório analisado.",
        },
    ],
    "AgentScope": [
        {
            "item": "MsgHub",
            "impact": "Torna a topologia de comunicação entre agentes explícita, o que ajuda quando o fluxo faz parte da arquitetura.",
        },
        {
            "item": "sequential_pipeline(...) e fanout_pipeline(...)",
            "impact": "Facilita expressar sequência, concorrência e recombinação de agentes com primitives claras.",
        },
        {
            "item": "Toolkit + ToolUseBlock + ToolResultBlock",
            "impact": "Explicita melhor o ciclo de ferramenta e ajuda observabilidade, extensão e pós-processamento.",
        },
        {
            "item": "ReActAgent + memória + skills + MCP",
            "impact": "Oferece um ecossistema mais amplo para projetos que vão além de um exemplo curto e precisam crescer.",
        },
    ],
}


CAPABILITY_ROWS = [
    {
        "capability": "Replay offline determinístico para demos",
        "autogen": "Nativo no repositório analisado com build_replay_assistant + ReplayChatCompletionClient.",
        "agentscope": "Não apareceu pronto no repositório analisado; foi necessário criar ScriptedChatModel em common.py.",
        "decision": "Vantagem AutoGen para ensino, regressão e demos locais repetíveis.",
    },
    {
        "capability": "Equipe por turnos pronta",
        "autogen": "Nativo com RoundRobinGroupChat.",
        "agentscope": "Possível com MsgHub + sequential_pipeline, mas com mais montagem.",
        "decision": "Vantagem AutoGen quando o fluxo é simplesmente turn-based.",
    },
    {
        "capability": "Topologia explícita de comunicação",
        "autogen": "Não apareceu como primitive central nos exemplos comparados.",
        "agentscope": "Nativo com MsgHub, sequential_pipeline e fanout_pipeline.",
        "decision": "Vantagem AgentScope quando a topologia do fluxo importa para o projeto.",
    },
    {
        "capability": "Toolkit e blocos explícitos de ferramenta",
        "autogen": "Tool calling existe, mas o exemplo fica mais centrado no replay da chamada.",
        "agentscope": "Toolkit, ToolUseBlock e ToolResultBlock aparecem como primitives centrais.",
        "decision": "Vantagem AgentScope para evoluir ferramentas e observabilidade.",
    },
    {
        "capability": "Expor processo intermediário no transcript",
        "autogen": "O repositório comparado privilegia mais o artefato final.",
        "agentscope": "A instrumentação criada preserva passos intermediários com naturalidade.",
        "decision": "Vantagem AgentScope quando debug e processo importam mais que só a resposta final.",
    },
    {
        "capability": "Human-in-the-loop neste recorte",
        "autogen": "Feito com lógica Python ao redor do agente.",
        "agentscope": "Feito com lógica Python ao redor do agente.",
        "decision": "Sem vantagem clara; neste exemplo nenhum lado trouxe uma primitive dominante.",
    },
    {
        "capability": "Memória, skills, MCP e ecossistema ampliado",
        "autogen": "Não foi o foco central dos exemplos analisados.",
        "agentscope": "Aparece como parte importante do framework e dos exemplos oficiais.",
        "decision": "Vantagem AgentScope quando o projeto pede arquitetura mais ampla e extensível.",
    },
    {
        "capability": "Exportação padronizada de artefatos para laboratório",
        "autogen": "Nativo no repositório analisado com run_agent_example, output_writer e validators.",
        "agentscope": "Foi necessário construir a camada equivalente em common.py.",
        "decision": "Vantagem AutoGen para laboratórios didáticos com saídas padronizadas.",
    },
]


SCENARIO_CONTENT = {
    "01_basic_agent_chat": {
        "title": "01. Agente único",
        "short_title": "Agente único",
        "difference_level": "Baixa",
        "winner": "AutoGen",
        "winner_reason": "O resultado final não muda, mas o AutoGen entrega o replay offline com menos setup.",
        "same_output_note": "Não há mudança relevante na saída final: os dois retornam a mesma resposta.",
        "difference_summary": "A diferença está no custo de montagem, não no texto final.",
        "autogen_edge": "Tem replay determinístico nativo e vira demo mínima com muito pouco código.",
        "agentscope_edge": "O mesmo exemplo entra mais naturalmente numa arquitetura maior baseada em ReActAgent, memória e Toolkit.",
        "autogen_unique": [
            "build_replay_assistant",
            "ReplayChatCompletionClient",
        ],
        "agentscope_unique": [
            "ReActAgent como primitive central",
        ],
        "autogen_allows": [
            "Replay nativo em um script muito curto.",
            "Baixo custo para demonstração ou teste rápido.",
        ],
        "autogen_limits": [
            "Não traz vantagem arquitetural adicional neste exemplo simples.",
        ],
        "agentscope_allows": [
            "Mesmo resultado final.",
            "Pode ser encaixado numa arquitetura maior do próprio AgentScope.",
        ],
        "agentscope_limits": [
            "Exige scaffold extra para reproduzir o replay offline.",
        ],
        "choose_when": "Escolha AutoGen para demo mínima; escolha AgentScope só se o exemplo for a porta de entrada para uma arquitetura maior.",
        "autogen_code": """# AutoGen: replay offline já vem pronto no repositório
assistant = build_replay_assistant(
    name="basic_assistant",
    responses=["..."],  # resposta final roteirizada
)
# O runner executa e exporta os artefatos do exemplo
await runner.run(task=user_input)""",
        "agentscope_code": """# AgentScope: foi preciso criar um modelo roteirizado na comparação
assistant = build_agent(
    name="basic_assistant",
    responses=["..."],  # fila de respostas do ScriptedChatModel
)
# O agente recebe uma Msg explícita e responde uma vez
await assistant(Msg("user", user_input, "user"))""",
    },
    "02_tools_file_explorer": {
        "title": "02. Ferramenta de arquivos",
        "short_title": "Ferramenta de arquivos",
        "difference_level": "Média",
        "winner": "AgentScope",
        "winner_reason": "A saída final é a mesma, mas o AgentScope explicita melhor o ciclo de ferramenta e o transcript.",
        "same_output_note": "Não há mudança relevante na saída final: os dois listam e resumem a pasta corretamente.",
        "difference_summary": "AutoGen é mais curto; AgentScope mostra melhor tool_use, tool_result e observabilidade.",
        "autogen_edge": "Simula tool call de forma muito concisa usando tool_call_result.",
        "agentscope_edge": "Toolkit e blocos de ferramenta deixam o comportamento mais transparente para debug e evolução.",
        "autogen_unique": [
            "tool_call_result",
        ],
        "agentscope_unique": [
            "Toolkit",
            "ToolUseBlock",
            "ToolResultBlock",
        ],
        "autogen_allows": [
            "Tool call determinística muito curta com tool_call_result.",
            "Fluxo simples de demonstrar em aula ou benchmark local.",
        ],
        "autogen_limits": [
            "O transcript fica menos centrado na semântica dos blocos de ferramenta.",
        ],
        "agentscope_allows": [
            "Toolkit e blocos de ferramenta aparecem claramente no código e no transcript.",
            "Melhor base para evoluir observabilidade de tools.",
        ],
        "agentscope_limits": [
            "Mais boilerplate para chegar ao mesmo comportamento final.",
        ],
        "choose_when": "Escolha AutoGen se a prioridade for didática e concisão; escolha AgentScope se a prioridade for explicitar ferramentas e eventos.",
        "autogen_code": """assistant = build_replay_assistant(
    responses=[
        # A chamada e o retorno da ferramenta já chegam roteirizados
        tool_call_result(name="list_directory", ...),
        "The folder contains two project files...",
    ],
    tools=file_explorer_tools(),  # registry simples para a demo
)""",
        "agentscope_code": """assistant = build_agent(
    responses=[
        # O transcript explicita tool_use antes da resposta final
        tool_use(name="list_directory_tool", ...),
        "The folder contains two project files...",
    ],
    toolkit=build_toolkit(list_directory_tool),  # Toolkit centraliza a tool
)""",
    },
    "04_multi_agent_handoff": {
        "title": "04. Handoff multiagente",
        "short_title": "Handoff multiagente",
        "difference_level": "Alta",
        "winner": "Empate",
        "winner_reason": "Os dois resolvem o caso, mas a escolha depende de qual valor pesa mais: concisão ou topologia explícita.",
        "same_output_note": "Não há mudança relevante na saída final: o handoff produz o mesmo resultado nos dois lados.",
        "difference_summary": "AutoGen simplifica o turn-based; AgentScope explicita o grafo de comunicação.",
        "autogen_edge": "RoundRobinGroupChat resolve o handoff simples com muito pouco código.",
        "agentscope_edge": "MsgHub e sequential_pipeline deixam o fluxo e o acoplamento visíveis.",
        "autogen_unique": [
            "RoundRobinGroupChat",
        ],
        "agentscope_unique": [
            "MsgHub",
            "sequential_pipeline",
        ],
        "autogen_allows": [
            "Round-robin pronto para handoff simples.",
            "Boa legibilidade quando o fluxo é só de turnos sequenciais.",
        ],
        "autogen_limits": [
            "A topologia fica menos explícita do que no AgentScope.",
        ],
        "agentscope_allows": [
            "MsgHub e sequential_pipeline deixam o fluxo e o acoplamento visíveis.",
            "Facilita recombinar o grafo depois.",
        ],
        "agentscope_limits": [
            "Mais montagem para o mesmo caso simples.",
        ],
        "choose_when": "Escolha AutoGen para handoff simples; escolha AgentScope quando a topologia do fluxo for parte importante da decisão.",
        "autogen_code": """# AutoGen: equipe turn-based pronta
planner = build_replay_assistant(...)
analyst = build_replay_assistant(...)
team = RoundRobinGroupChat([planner, analyst], max_turns=2)
# O handoff acontece pelo próprio round-robin
await runner.run(task=user_input)""",
        "agentscope_code": """# AgentScope: o grafo fica explícito no código
planner = build_agent(...)
analyst = build_agent(...)
async with MsgHub(participants=[planner, analyst], ...):
    # A sequência do handoff fica declarada aqui
    await sequential_pipeline([planner, analyst])""",
    },
    "05_planner_executor": {
        "title": "05. Planner + executor",
        "short_title": "Planner + executor",
        "difference_level": "Alta",
        "winner": "Empate",
        "winner_reason": "É o melhor exemplo de trade-off real: AutoGen é melhor para provar a ideia; AgentScope é melhor para explicitar controle arquitetural.",
        "same_output_note": "Não há mudança relevante na saída final: os dois executam o fluxo e retornam o mesmo encerramento.",
        "difference_summary": "É o exemplo que melhor separa concisão de controle arquitetural.",
        "autogen_edge": "Combina planner, executor e tool call com pouco código.",
        "agentscope_edge": "Explicita Toolkit, fluxo, ownership e eventos intermediários.",
        "autogen_unique": [
            "RoundRobinGroupChat",
            "tool_call_result",
        ],
        "agentscope_unique": [
            "MsgHub",
            "Toolkit",
            "sequential_pipeline",
        ],
        "autogen_allows": [
            "Combina planner, executor e tool call com pouco código.",
            "Mantém o exemplo curto mesmo com dois agentes e ferramenta.",
        ],
        "autogen_limits": [
            "Menos explicitude sobre topologia e blocos de ferramenta.",
        ],
        "agentscope_allows": [
            "Deixa explícitos Toolkit, fluxo e ownership de cada agente.",
            "Facilita expandir para grafos mais ricos depois.",
        ],
        "agentscope_limits": [
            "O custo em boilerplate aparece claramente.",
        ],
        "choose_when": "Escolha AutoGen para provar o padrão rápido; escolha AgentScope se esse fluxo for a semente de uma arquitetura maior.",
        "autogen_code": """planner = build_replay_assistant(...)
executor = build_replay_assistant(
    responses=[
        # Tool call simulada e resposta final no mesmo replay
        tool_call_result(...),
        "Execution complete...",
    ],
    tools=file_explorer_tools(),
)
team = RoundRobinGroupChat([planner, executor], max_turns=2)""",
        "agentscope_code": """planner = build_agent(...)
executor = build_agent(
    responses=[
        # ToolUseBlock aparece explicitamente no transcript
        tool_use(...),
        "Execution complete...",
    ],
    toolkit=build_toolkit(list_text_files_tool),
)
async with MsgHub(...):
    await sequential_pipeline([planner, executor])""",
    },
    "06_reflection_loop": {
        "title": "06. Loop de reflexão",
        "short_title": "Loop de reflexão",
        "difference_level": "Alta",
        "winner": "AutoGen",
        "winner_reason": "O AutoGen já tinha o padrão pronto no recorte analisado; no AgentScope foi necessário construir o equivalente manualmente.",
        "same_output_note": "Não há mudança relevante na saída final: os dois chegam ao mesmo draft v2.",
        "difference_summary": "O AutoGen tinha um exemplo pronto; o AgentScope precisou de fluxo construído manualmente.",
        "autogen_edge": "Melhor ponto de partida para ensinar esse comportamento específico porque o exemplo já existe pronto.",
        "agentscope_edge": "Quando construído manualmente, exibe melhor o processo intermediário.",
        "autogen_unique": [
            "Exemplo pronto de reflection loop no recorte",
        ],
        "agentscope_unique": [
            "Transcript intermediário mais explícito na versão construída",
        ],
        "autogen_allows": [
            "Padrão já presente no repositório analisado.",
            "Melhor ponto de partida para ensinar esse comportamento específico.",
        ],
        "autogen_limits": [
            "O transcript do repositório privilegia mais o resultado final do que as etapas.",
        ],
        "agentscope_allows": [
            "Quando construído manualmente, exibe melhor o processo intermediário.",
        ],
        "agentscope_limits": [
            "Não havia exemplo oficial direto equivalente no repositório analisado.",
        ],
        "choose_when": "Escolha AutoGen para ensinar esse padrão específico; escolha AgentScope se você valoriza expor o processo e aceita construir o fluxo.",
        "autogen_code": """assistant = build_replay_assistant(
    responses=[
        "Draft v1...",   # primeira resposta
        "Critique...",   # autocrítica roteirizada
        "Draft v2...",   # versão revisada
    ],
)
await runner.run(task=user_input)""",
        "agentscope_code": """assistant = build_agent(
    responses=["Draft v1...", "Critique...", "Draft v2..."],
)
# O loop equivalente foi montado manualmente na comparação
await assistant(Msg(...))  # draft inicial
await assistant(Msg(...))  # crítica
await assistant(Msg(...))  # revisão final""",
    },
    "09_human_in_the_loop": {
        "title": "09. Human-in-the-loop",
        "short_title": "Human-in-the-loop",
        "difference_level": "Baixa",
        "winner": "Empate",
        "winner_reason": "Neste recorte não houve vantagem nativa clara: os dois dependeram de lógica Python fora da primitive principal.",
        "same_output_note": "Não há mudança relevante na saída final: quando aprovados, os dois concluem a mesma execução.",
        "difference_summary": "Nenhum dos dois mostrou uma primitive dominante de HITL neste exemplo isolado.",
        "autogen_edge": "Implementa a aprovação humana de forma simples com branch externa.",
        "agentscope_edge": "Implementa a mesma aprovação humana com a mesma simplicidade estrutural.",
        "autogen_unique": [
            "tool_call_result no branch aprovado",
        ],
        "agentscope_unique": [
            "Toolkit no branch aprovado",
        ],
        "autogen_allows": [
            "Aprovação humana simples com branch externa em Python.",
        ],
        "autogen_limits": [
            "Não apareceu uma primitive dominante de HITL neste exemplo.",
        ],
        "agentscope_allows": [
            "Aprovação humana simples com branch externa em Python.",
        ],
        "agentscope_limits": [
            "Também não apareceu uma primitive dominante de HITL neste exemplo.",
        ],
        "choose_when": "Por este exemplo isolado, não há razão forte para escolher um framework sobre o outro.",
        "autogen_code": """human_decision = os.getenv("HUMAN_APPROVAL", "approve")
if approved:
    executor = build_replay_assistant(
        responses=[
            # Só executa a ferramenta depois do gate humano
            tool_call_result(...),
            "Execution finished...",
        ],
        tools=file_explorer_tools(),
    )""",
        "agentscope_code": """proposal = await reviewer(Msg(...))
if approved:
    executor = build_agent(
        responses=[
            # O gate humano fica fora do agente, igual ao AutoGen
            tool_use(...),
            "Execution finished...",
        ],
        toolkit=build_toolkit(list_directory_tool),
    )""",
    },
}
