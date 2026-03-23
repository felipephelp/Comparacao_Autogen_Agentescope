from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import streamlit as st

from comparison_content import (
    CAPABILITY_ROWS,
    FRAMEWORK_EXCLUSIVES,
    SCENARIO_CONTENT,
    SCENARIO_ORDER,
)
from dynamic_demo import run_comparison


COMPARISON_ROOT = Path(__file__).resolve().parent
MANIFEST_PATH = COMPARISON_ROOT / "comparison_manifest.json"
FLOWCHART_DIR = COMPARISON_ROOT / "fluxogramas_primitives_renderizados" / "png"


DEFAULT_TASKS = {
    "01_basic_agent_chat": "Explain what this repository demonstrates.",
    "02_tools_file_explorer": "Inspect this directory and summarize what exists: ../AutoGen/data/documents",
    "04_multi_agent_handoff": "Perform a simple planner-to-analyst handoff for the sample documents.",
    "05_planner_executor": "Run planner/executor workflow for ../AutoGen/data",
    "06_reflection_loop": "Produce a revised final plan after reflection.",
    "09_human_in_the_loop": "Human approved. Execute the proposed action for: ../AutoGen/data/documents",
}


FLOWCHART_FILES = {
    "01_basic_agent_chat": "01_agente_unico.png",
    "02_tools_file_explorer": "02_ferramenta_de_arquivos.png",
    "04_multi_agent_handoff": "04_handoff_multiagente.png",
    "05_planner_executor": "05_planner_executor.png",
    "06_reflection_loop": "06_loop_de_reflexao.png",
    "09_human_in_the_loop": "09_human_in_the_loop.png",
}


STRUCTURAL_DETAILS = {
    "01_basic_agent_chat": {
        "autogen_custom_layers": [],
        "agentscope_custom_layers": [
            "ScriptedChatModel em common.py para reproduzir replay determinístico.",
            "Camada de exportação em common.py para padronizar artifacts e transcript.",
        ],
        "autogen_output_layer": "run_agent_example(...) -> output_writer / export_task_result",
        "agentscope_output_layer": "agent(...) -> camada de exportação em common.py",
        "custom_takeaway": "Neste cenário, o AutoGen já traz o replay como parte nativa do recorte. O AgentScope precisou de uma camada custom para reproduzir o mesmo comportamento offline.",
    },
    "02_tools_file_explorer": {
        "autogen_custom_layers": [],
        "agentscope_custom_layers": [
            "ScriptedChatModel em common.py para replay determinístico.",
            "Camada de exportação em common.py para padronizar artifacts e transcript.",
        ],
        "autogen_output_layer": "AssistantAgent.run(...) -> output_writer / export_task_result",
        "agentscope_output_layer": "ReActAgent / Toolkit -> camada de exportação em common.py",
        "custom_takeaway": "A diferença principal aqui não é a saída final, e sim a forma de estruturar a ferramenta. O AgentScope mostra melhor o ciclo da tool, mas o replay equivalente dependeu de scaffold custom.",
    },
    "04_multi_agent_handoff": {
        "autogen_custom_layers": [],
        "agentscope_custom_layers": [
            "ScriptedChatModel em common.py para respostas determinísticas.",
            "Camada de exportação em common.py para padronizar artifacts e transcript.",
        ],
        "autogen_output_layer": "RoundRobinGroupChat -> run_agent_example(...) -> output_writer",
        "agentscope_output_layer": "MsgHub / sequential_pipeline -> camada de exportação em common.py",
        "custom_takeaway": "O handoff do AutoGen já cabe em uma montagem curta. No AgentScope, a topologia fica mais visível, mas o ambiente determinístico equivalente foi montado com camada custom.",
    },
    "05_planner_executor": {
        "autogen_custom_layers": [],
        "agentscope_custom_layers": [
            "ScriptedChatModel em common.py para respostas determinísticas.",
            "Camada de exportação em common.py para padronizar artifacts e transcript.",
        ],
        "autogen_output_layer": "RoundRobinGroupChat -> run_agent_example(...) -> output_writer",
        "agentscope_output_layer": "MsgHub / sequential_pipeline / Toolkit -> camada de exportação em common.py",
        "custom_takeaway": "Aqui o diagrama deve ser lido como trade-off: AutoGen usa menos componentes centrais para provar o padrão; AgentScope deixa toolkit e fluxo mais visíveis, mas depende de uma camada de equivalência para reproduzir o replay.",
    },
    "06_reflection_loop": {
        "autogen_custom_layers": [],
        "agentscope_custom_layers": [
            "ScriptedChatModel em common.py para respostas determinísticas.",
            "Loop manual com múltiplas Msgs para equivaler ao padrão do exemplo.",
            "Camada de exportação em common.py para padronizar artifacts e transcript.",
        ],
        "autogen_output_layer": "run_agent_example(...) -> output_writer / export_task_result",
        "agentscope_output_layer": "sequência manual de Msgs -> camada de exportação em common.py",
        "custom_takeaway": "Este é o caso mais claro de camada custom no AgentScope: o comportamento equivalente foi construído manualmente porque o padrão não aparecia pronto no recorte analisado.",
    },
    "09_human_in_the_loop": {
        "autogen_custom_layers": [
            "Branch de aprovação humana em Python fora do agente.",
        ],
        "agentscope_custom_layers": [
            "Branch de aprovação humana em Python fora do agente.",
            "ScriptedChatModel em common.py para respostas determinísticas.",
            "Camada de exportação em common.py para padronizar artifacts e transcript.",
        ],
        "autogen_output_layer": "branch de aprovação -> run_agent_example(...) -> output_writer",
        "agentscope_output_layer": "branch de aprovação -> ReActAgent / Toolkit -> camada de exportação em common.py",
        "custom_takeaway": "Neste cenário, os dois lados tiveram lógica externa ao agente. Por isso a leitura correta é 'sem vantagem clara' no gate humano, com diferença maior apenas na camada de equivalência do AgentScope.",
    },
}


SCENARIO_MOUNTING_CODE = {
    "01_basic_agent_chat": {
        "AutoGen": """assistant = build_replay_assistant(
    name="basic_assistant",
    responses=[generated_text],
    system_message="You explain the input task in a concise deterministic way.",
)
result = await assistant.run(task=task)""",
        "AgentScope": """assistant = build_agent(
    name="basic_assistant",
    sys_prompt="You explain the input task in a concise deterministic way.",
    responses=[generated_text],
)
result = await assistant(Msg("user", task, "user"))""",
    },
    "02_tools_file_explorer": {
        "AutoGen": """assistant = build_replay_assistant(
    name="file_explorer_agent",
    responses=[
        tool_call_result(name="list_directory", arguments={"path": target_path}),
        final_output,
    ],
    tools=file_explorer_tools(),
)
result = await assistant.run(task=task)""",
        "AgentScope": """assistant = build_agent(
    name="file_explorer",
    sys_prompt="Inspect folders with tools first and then summarize them.",
    responses=[
        tool_use(name="list_directory_tool", call_id="...", arguments={"path": target_path}),
        final_output,
    ],
    toolkit=build_toolkit(list_directory_tool),
)
result = await assistant(Msg("user", task, "user"))""",
    },
    "04_multi_agent_handoff": {
        "AutoGen": """planner = build_replay_assistant(...)
analyst = build_replay_assistant(...)
runner = RoundRobinGroupChat([planner, analyst], max_turns=2)
result = await runner.run(task=task)""",
        "AgentScope": """planner = build_agent(...)
analyst = build_agent(...)
async with MsgHub(participants=[planner, analyst], announcement=Msg("system", task, "system")):
    result = await sequential_pipeline([planner, analyst])""",
    },
    "05_planner_executor": {
        "AutoGen": """planner = build_replay_assistant(...)
executor = build_replay_assistant(
    responses=[tool_call_result(...), final_output],
    tools=file_explorer_tools(),
)
runner = RoundRobinGroupChat([planner, executor], max_turns=2)
result = await runner.run(task=task)""",
        "AgentScope": """planner = build_agent(...)
executor = build_agent(
    responses=[tool_use(...), final_output],
    toolkit=build_toolkit(list_text_files_tool),
)
async with MsgHub(participants=[planner, executor], announcement=Msg("system", task, "system")):
    result = await sequential_pipeline([planner, executor])""",
    },
    "06_reflection_loop": {
        "AutoGen": """assistant = build_replay_assistant(
    name="reflection_agent",
    responses=[draft_v1, critique, final_output],
)
await assistant.run(task="Create the first draft.")
await assistant.run(task="Critique your previous draft.")
result = await assistant.run(task=task)""",
        "AgentScope": """assistant = build_agent(
    name="reflection_assistant",
    responses=[draft_v1, critique, final_output],
)
await assistant(Msg("user", "Create the first draft.", "user"))
await assistant(Msg("user", "Critique your previous draft.", "user"))
result = await assistant(Msg("user", task, "user"))""",
    },
    "09_human_in_the_loop": {
        "AutoGen": """reviewer = build_replay_assistant(...)
await reviewer.run(task=f"Propose next action for: {target_path}")
if approved:
    executor = build_replay_assistant(
        responses=[tool_call_result(...), final_output],
        tools=file_explorer_tools(),
    )
else:
    executor = build_replay_assistant(responses=[final_output])
result = await executor.run(task=task)""",
        "AgentScope": """reviewer = build_agent(...)
await reviewer(Msg("user", f"Propose next action for: {target_path}", "user"))
if approved:
    executor = build_agent(
        responses=[tool_use(...), final_output],
        toolkit=build_toolkit(list_directory_tool),
    )
else:
    executor = build_agent(responses=[final_output])
result = await executor(Msg("user", task, "user"))""",
    },
}


CUSTOM_LAYER_CODE = {
    "autogen_replay_assistant": '''def build_replay_assistant(...):
    # O cliente de replay já existe no AutoGen e consome a fila de respostas.
    uses_tools = bool(tools)
    model_client = create_replay_client(responses, function_calling=uses_tools)

    # O AssistantAgent nativo recebe esse cliente sem precisar de uma classe custom.
    return AssistantAgent(
        name=name,
        model_client=model_client,
        tools=tools,
        system_message=system_message,
        reflect_on_tool_use=reflect_on_tool_use if uses_tools else None,
    )''',
    "autogen_export_layer": '''async def run_agent_example(...):
    # Executa o runner do exemplo e mede o tempo total.
    result = await runner.run(task=task)

    # A exportação canônica já está pronta no AutoGen.
    package = export_task_result(
        example_id=example_id,
        task=task,
        result=result,
        metadata={"elapsed_seconds": elapsed_s},
    )

    # O pacote devolve saída final, transcript e tool calls em arquivos padrão.
    return result, package''',
    "agentscope_scripted_chat_model": '''class ScriptedChatModel(ChatModelBase):
    # Classe criada para simular replay determinístico no AgentScope.

    def __init__(self, *, responses, model_name: str = "scripted-model") -> None:
        super().__init__(model_name=model_name, stream=False)
        self._responses = list(responses)
        self._cursor = 0

    async def __call__(self, _messages, **_) -> ChatResponse:
        # Lê a próxima resposta roteirizada da fila.
        if self._cursor >= len(self._responses):
            raise RuntimeError("ScriptedChatModel ran out of responses.")

        response = self._responses[self._cursor]
        self._cursor += 1
        if isinstance(response, str):
            content = [TextBlock(type="text", text=response)]
        else:
            content = list(response)
        return ChatResponse(content=content)''',
    "agentscope_build_agent": '''def build_agent(*, name, sys_prompt, responses, toolkit=None, max_iters: int = 4) -> ReActAgent:
    # Encapsula a classe custom dentro de um ReActAgent padrão do AgentScope.
    return ReActAgent(
        name=name,
        sys_prompt=sys_prompt,
        model=ScriptedChatModel(responses=responses),
        formatter=PassthroughFormatter(),
        memory=InMemoryMemory(),
        toolkit=toolkit,
        max_iters=max_iters,
    )''',
    "agentscope_export_layer": '''async def run_and_export_agentscope_example(...):
    # Cria linhas padronizadas para depois exportar arquivos comparáveis ao AutoGen.
    rows = [{"message_type": "TextMessage", "source": "user", "content": task}]
    captured_messages = []

    async for msg, is_last in stream_printing_messages(agents, runner()):
        if is_last:
            captured_messages.append(deepcopy(msg))
            rows.append(_normalize_agentscope_message(msg))

    # A camada custom escreve saída final, transcript e tool calls.
    final_output = last_text_message(rows)
    tool_rows = [row for row in rows if "ToolCall" in row["message_type"]]
    write_text(out_dir / "example_output.txt", final_output)
    write_text(out_dir / "transcript.md", _build_transcript(rows))
    write_jsonl(out_dir / "tool_calls.jsonl", tool_rows)''',
    "human_gate": '''if approved:
    # Com aprovação, o agente executa a ação proposta.
    executor = build_agent(
        responses=[tool_use(...), final_output],
        toolkit=build_toolkit(list_directory_tool),
    )
else:
    # Sem aprovação, a execução é encerrada sem chamar ferramenta.
    executor = build_agent(responses=[final_output])''',
}


def load_manifest() -> list[dict]:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def fix_terms(text: str) -> str:
    replacements = {
        "primitives": "blocos nativos",
        "primitive central": "bloco central",
        "primitive principal": "bloco principal",
        "primitive": "bloco nativo",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text


def manifest_by_id(manifest: list[dict]) -> dict[str, dict]:
    return {item["example_id"]: item for item in manifest}


def render_verdict_banner(scenario: dict) -> None:
    winner = scenario["winner"]
    message = fix_terms(scenario["winner_reason"])
    if winner == "AutoGen":
        st.success(f"**Vantagem AutoGen**: {message}")
    elif winner == "AgentScope":
        st.success(f"**Vantagem AgentScope**: {message}")
    else:
        st.info(f"**Sem vantagem clara**: {message}")


def render_exclusive_list(framework: str) -> None:
    for item in FRAMEWORK_EXCLUSIVES[framework]:
        st.markdown(f"- **{fix_terms(item['item'])}**: {fix_terms(item['impact'])}")


def render_scenario_strengths(scenario: dict, framework: str) -> None:
    if framework == "AutoGen":
        unique = scenario["autogen_unique"]
        allows = scenario["autogen_allows"]
        limits = scenario["autogen_limits"]
    else:
        unique = scenario["agentscope_unique"]
        allows = scenario["agentscope_allows"]
        limits = scenario["agentscope_limits"]

    st.markdown("**Traz pronto ou explicita melhor aqui**")
    for item in unique:
        st.markdown(f"- {fix_terms(item)}")
    st.markdown("**Permite fazer neste exemplo**")
    for item in allows:
        st.markdown(f"- {fix_terms(item)}")
    st.markdown("**Não traz pronto neste exemplo**")
    for item in limits:
        st.markdown(f"- {fix_terms(item)}")


def render_flowchart(scenario_id: str) -> None:
    image_path = FLOWCHART_DIR / FLOWCHART_FILES[scenario_id]
    st.markdown("### Fluxograma estrutural comparativo")
    st.caption("Legenda do fluxograma: azul = etapa nativa | vermelho = camada custom de equivalência | laranja = leitura comparativa | cinza = decisão / gate")
    if image_path.exists():
        st.image(
            str(image_path),
            caption=f"Fluxograma comparativo do cenário {SCENARIO_CONTENT[scenario_id]['title']}",
            width=900,
        )
    else:
        st.warning(f"Imagem do fluxograma não encontrada em `{image_path}`.")


def render_structural_layers(scenario_id: str, framework: str) -> None:
    details = STRUCTURAL_DETAILS[scenario_id]
    if framework == "AutoGen":
        custom_layers = details["autogen_custom_layers"]
        output_layer = details["autogen_output_layer"]
    else:
        custom_layers = details["agentscope_custom_layers"]
        output_layer = details["agentscope_output_layer"]

    st.markdown("**Camadas custom no exemplo**")
    if custom_layers:
        for item in custom_layers:
            st.markdown(f"- {fix_terms(item)}")
    else:
        st.markdown("- Nenhuma camada custom relevante no recorte principal.")

    st.markdown("**Camada de saída / exportação**")
    st.markdown(f"- {fix_terms(output_layer)}")


def render_mounting_code(scenario_id: str, framework: str) -> None:
    st.markdown("**Código da camada de montagem**")
    st.code(SCENARIO_MOUNTING_CODE[scenario_id][framework], language="python")


def render_custom_layer_code(scenario_id: str) -> None:
    details = STRUCTURAL_DETAILS[scenario_id]
    left, right = st.columns(2)

    with left:
        st.markdown("#### AutoGen")
        st.markdown("**Funções nativas equivalentes no AutoGen**")
        st.code(CUSTOM_LAYER_CODE["autogen_replay_assistant"], language="python")
        st.code(CUSTOM_LAYER_CODE["autogen_export_layer"], language="python")

        if details["autogen_custom_layers"]:
            st.markdown("**Camadas custom presentes neste recorte**")
            for item in details["autogen_custom_layers"]:
                st.markdown(f"- {fix_terms(item)}")
            if scenario_id == "09_human_in_the_loop":
                st.markdown("**Trecho representativo da lógica externa**")
                st.code(CUSTOM_LAYER_CODE["human_gate"], language="python")
        else:
            st.info("Neste cenário, o AutoGen resolve a equivalência com funções nativas, sem precisar de uma camada estrutural extra como o `common.py`.")

    with right:
        st.markdown("#### AgentScope")
        st.markdown("**Camadas custom reais usadas na equivalência**")
        for item in details["agentscope_custom_layers"]:
            st.markdown(f"- {fix_terms(item)}")

        st.markdown("**1. Classe criada para replay determinístico em `common.py`**")
        st.code(CUSTOM_LAYER_CODE["agentscope_scripted_chat_model"], language="python")

        st.markdown("**2. Montagem do agente sobre a classe custom**")
        st.code(CUSTOM_LAYER_CODE["agentscope_build_agent"], language="python")

        st.markdown("**3. Camada de saída / exportação em `common.py`**")
        st.code(CUSTOM_LAYER_CODE["agentscope_export_layer"], language="python")

        if scenario_id == "09_human_in_the_loop":
            st.markdown("**4. Gate humano usado junto da camada custom**")
            st.code(CUSTOM_LAYER_CODE["human_gate"], language="python")


def render_structural_takeaway(scenario_id: str) -> None:
    st.info(f"**Leitura estrutural do exemplo**: {fix_terms(STRUCTURAL_DETAILS[scenario_id]['custom_takeaway'])}")


def render_expected_outputs(item: dict) -> None:
    left, right = st.columns(2)
    with left:
        st.markdown("#### Saída final AutoGen")
        st.code(str(item["autogen_output"]), language="text")
    with right:
        st.markdown("#### Saída final AgentScope")
        st.code(str(item["agentscope_output"]), language="text")
    st.caption("Esta área mostra a resposta final do modelo/execução. Não é o histórico das mensagens trocadas.")


def render_live_outputs(result: dict) -> None:
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    left, right = st.columns(2)
    with left:
        st.markdown("#### Resposta gerada agora - AutoGen")
        st.code(str(result["AutoGen"]["final_output"]), language="text")
        st.caption(f"Gerado agora em: {generated_at}")
    with right:
        st.markdown("#### Resposta gerada agora - AgentScope")
        st.code(str(result["AgentScope"]["final_output"]), language="text")
        st.caption(f"Gerado agora em: {generated_at}")
    st.caption("Esta área mostra apenas a resposta produzida na execução atual.")


manifest = load_manifest()
manifest_index = manifest_by_id(manifest)
matched_outputs = sum(1 for item in manifest if item["autogen_output"] == item["agentscope_output"])
scenarios_without_official = sum(
    1
    for item in manifest
    if "sem exemplo oficial" in item["agentscope_status"].lower()
    or item["closest_agentscope_example"].lower() in {"nÃ£o encontrado", "nao encontrado"}
)

st.set_page_config(page_title="Demo AutoGen x AgentScope", layout="wide")
st.title("Comparação clara: AutoGen x AgentScope")
st.caption("Código primeiro, saída depois, com foco nas diferenças que realmente mudam a escolha do framework.")

tab_summary, tab_code_summary, tab_matrix, tab_examples, tab_outputs, tab_demo = st.tabs(
    ["Resumo", "Sumário de Códigos", "Matriz de Capacidades", "Exemplos", "Output", "Demo Dinâmica"]
)

with tab_summary:
    c1, c2, c3 = st.columns(3)
    c1.metric("Cenários comparados", len(manifest))
    c2.metric("Saídas finais alinhadas", f"{matched_outputs}/{len(manifest)}")
    c3.metric("Sem equivalente oficial no AgentScope", scenarios_without_official)

    st.markdown("### Leitura executiva")
    st.markdown(
        "- Quando a **saída final é igual**, a decisão não deve ser feita pelo texto final, e sim pelos blocos nativos e pelo custo de montagem.\n"
        "- Quando um lado tem **capacidade nativa** e o outro depende de scaffold customizado, isso deve pesar na escolha.\n"
        "- Quando um exemplo não mostra vantagem clara, isso precisa ser assumido explicitamente."
    )

    st.markdown("### Conclusões")
    st.markdown(
        "- **AutoGen** ficou mais forte para replay, demos curtas e laboratórios com artefatos padronizados.\n"
        "- **AgentScope** ficou mais forte para topologia explícita, Toolkit, memória, skills, MCP e crescimento arquitetural.\n"
        "- **Sem vantagem clara** no exemplo de human-in-the-loop: os dois dependeram de lógica Python externa."
    )

    left, right = st.columns(2)
    with left:
        st.markdown("### O que o AutoGen traz pronto e o AgentScope não trouxe pronto neste recorte")
        render_exclusive_list("AutoGen")
    with right:
        st.markdown("### O que o AgentScope traz pronto e o AutoGen não expôs como bloco central neste recorte")
        render_exclusive_list("AgentScope")

with tab_code_summary:
    st.markdown("### Códigos comparados")
    for scenario_id in SCENARIO_ORDER:
        scenario = SCENARIO_CONTENT[scenario_id]
        manifest_item = manifest_index[scenario_id]
        st.markdown(
            f"- **{fix_terms(scenario['title'])}**: `{Path(manifest_item['autogen_source']).name}` vs `{Path(manifest_item['agentscope_source']).name}`"
        )

    left, right = st.columns(2)
    with left:
        st.markdown("### Exclusivo AutoGen neste recorte")
        render_exclusive_list("AutoGen")
    with right:
        st.markdown("### Exclusivo AgentScope neste recorte")
        render_exclusive_list("AgentScope")

with tab_matrix:
    st.markdown("### O que cada framework permite ou não permite fazer neste recorte")
    matrix_rows = []
    for row in CAPABILITY_ROWS:
        matrix_rows.append(
            {
                "Capacidade": fix_terms(row["capability"]),
                "AutoGen": fix_terms(row["autogen"]),
                "AgentScope": fix_terms(row["agentscope"]),
                "Impacto na escolha": fix_terms(row["decision"]),
            }
        )
    st.dataframe(matrix_rows, use_container_width=True, hide_index=True)

with tab_examples:
    scenario_id = st.selectbox(
        "Escolha o exemplo",
        options=SCENARIO_ORDER,
        format_func=lambda key: fix_terms(SCENARIO_CONTENT[key]["title"]),
    )
    scenario = SCENARIO_CONTENT[scenario_id]
    item = manifest_index[scenario_id]

    st.markdown(f"### {fix_terms(scenario['title'])}")
    render_verdict_banner(scenario)
    st.info(f"**Sem mudança relevante na saída final**: {fix_terms(scenario['same_output_note'])}")
    st.warning(f"**Diferença que pesa na escolha**: {fix_terms(scenario['difference_summary'])}")

    sub_structure, sub_mounting, sub_custom, sub_output = st.tabs(
        ["Estrutura do Exemplo", "Código de Montagem", "Camadas Custom", "Output do Modelo"]
    )

    with sub_structure:
        render_flowchart(scenario_id)
        render_structural_takeaway(scenario_id)
        left, right = st.columns(2)
        with left:
            st.markdown("#### AutoGen: código principal do exemplo")
            st.code(scenario["autogen_code"], language="python")
            render_scenario_strengths(scenario, "AutoGen")
            render_structural_layers(scenario_id, "AutoGen")
        with right:
            st.markdown("#### AgentScope: código principal do exemplo")
            st.code(scenario["agentscope_code"], language="python")
            render_scenario_strengths(scenario, "AgentScope")
            render_structural_layers(scenario_id, "AgentScope")

    with sub_mounting:
        st.markdown("### Código usado na montagem")
        st.caption("Aqui aparecem os trechos auxiliares que fazem a montagem do ambiente de execução e, quando necessário, da camada custom de equivalência.")
        left, right = st.columns(2)
        with left:
            st.markdown("#### AutoGen: código de montagem")
            render_mounting_code(scenario_id, "AutoGen")
        with right:
            st.markdown("#### AgentScope: código de montagem")
            render_mounting_code(scenario_id, "AgentScope")

    with sub_custom:
        st.markdown("### Camadas custom utilizadas na equivalência")
        st.caption("Esta aba mostra o código extra criado para o AgentScope no arquivo `agentscope_equivalents/common.py`, além de destacar quando houve lógica externa relevante no AutoGen.")
        render_custom_layer_code(scenario_id)

    with sub_output:
        st.markdown("### Output do modelo")
        render_expected_outputs(item)

    st.markdown("### Quando escolher")
    st.markdown(f"- {fix_terms(scenario['choose_when'])}")
    st.markdown(f"- **Ponto forte AutoGen neste exemplo**: {fix_terms(scenario['autogen_edge'])}")
    st.markdown(f"- **Ponto forte AgentScope neste exemplo**: {fix_terms(scenario['agentscope_edge'])}")

with tab_outputs:
    scenario_id = st.selectbox(
        "Escolha o cenário para ver a saída final",
        options=SCENARIO_ORDER,
        format_func=lambda key: fix_terms(SCENARIO_CONTENT[key]["title"]),
        key="outputs_scenario",
    )
    item = manifest_index[scenario_id]
    st.markdown(f"### Output final do cenário {fix_terms(SCENARIO_CONTENT[scenario_id]['title'])}")
    render_expected_outputs(item)

with tab_demo:
    scenario_id = st.selectbox(
        "Cenário para comparar",
        options=SCENARIO_ORDER,
        format_func=lambda key: fix_terms(SCENARIO_CONTENT[key]["title"]),
        key="demo_scenario",
    )
    human_approval = st.selectbox(
        "Aprovação humana (usado no cenário 09)",
        options=["approve", "reject"],
        index=0,
    )
    scenario = SCENARIO_CONTENT[scenario_id]
    task = st.text_area(
        "Input geral",
        value=DEFAULT_TASKS[scenario_id],
        height=110,
    )
    st.caption("Use caminhos relativos como `../AutoGen/data/documents`. A demo mostra a resposta produzida nesta execução.")

    render_verdict_banner(scenario)
    st.info(f"**Sem mudança relevante na saída final**: {fix_terms(scenario['same_output_note'])}")
    st.warning(f"**Diferença que muda a escolha**: {fix_terms(scenario['difference_summary'])}")
    render_structural_takeaway(scenario_id)

    st.markdown("### 1. Estrutura e código antes da execução")
    left, right = st.columns(2)
    with left:
        st.markdown("#### AutoGen")
        st.code(scenario["autogen_code"], language="python")
        render_scenario_strengths(scenario, "AutoGen")
        render_structural_layers(scenario_id, "AutoGen")
    with right:
        st.markdown("#### AgentScope")
        st.code(scenario["agentscope_code"], language="python")
        render_scenario_strengths(scenario, "AgentScope")
        render_structural_layers(scenario_id, "AgentScope")

    st.markdown("### 2. Código de montagem")
    left, right = st.columns(2)
    with left:
        st.markdown("#### AutoGen")
        render_mounting_code(scenario_id, "AutoGen")
    with right:
        st.markdown("#### AgentScope")
        render_mounting_code(scenario_id, "AgentScope")

    st.markdown("### 3. Camadas custom usadas na equivalência")
    st.caption("Aqui ficam explícitas as classes e funções extras criadas para o AgentScope, incluindo `ScriptedChatModel` e a camada de exportação em `common.py`.")
    render_custom_layer_code(scenario_id)

    if st.button("Gerar comparação lado a lado", type="primary"):
        with st.spinner("Executando AutoGen e AgentScope..."):
            result = run_comparison(scenario_id, task, human_approval)

        outputs_match = result["AutoGen"]["final_output"] == result["AgentScope"]["final_output"]

        out_tab, hist_tab, tools_tab = st.tabs(
            ["Output do Modelo", "Histórico da Execução", "Tool Calls"]
        )

        with out_tab:
            st.markdown("### Output do modelo")
            render_live_outputs(result)
            left, right = st.columns(2)
            with left:
                st.success(f"**Vantagem AutoGen neste cenário**: {fix_terms(scenario['autogen_edge'])}")
                st.markdown("**Camada de saída**")
                st.markdown(f"- {fix_terms(STRUCTURAL_DETAILS[scenario_id]['autogen_output_layer'])}")
            with right:
                st.success(f"**Vantagem AgentScope neste cenário**: {fix_terms(scenario['agentscope_edge'])}")
                st.markdown("**Camada de saída**")
                st.markdown(f"- {fix_terms(STRUCTURAL_DETAILS[scenario_id]['agentscope_output_layer'])}")

            st.markdown("### Comparação objetiva")
            if outputs_match:
                st.info("**Sem mudança relevante na saída final**: os dois frameworks produziram a mesma resposta para este input.")
            else:
                st.error("**As saídas finais divergiram**: neste input a diferença apareceu também no texto final.")

        with hist_tab:
            st.markdown("### Histórico da execução")
            st.caption("Esta área mostra as mensagens trocadas durante a execução. Ela não é a saída final do modelo; é o histórico passo a passo.")
            left, right = st.columns(2)
            with left:
                st.markdown("#### Histórico AutoGen")
                st.code(result["AutoGen"]["transcript"], language="markdown")
            with right:
                st.markdown("#### Histórico AgentScope")
                st.code(result["AgentScope"]["transcript"], language="markdown")

        with tools_tab:
            st.markdown("### Tool calls")
            left, right = st.columns(2)
            with left:
                st.markdown("#### Tool calls AutoGen")
                st.code(
                    json.dumps(result["AutoGen"]["tool_calls"], indent=2, ensure_ascii=False)
                    if result["AutoGen"]["tool_calls"]
                    else "Nenhum tool call registrado.",
                    language="json",
                )
            with right:
                st.markdown("#### Tool calls AgentScope")
                st.code(
                    json.dumps(result["AgentScope"]["tool_calls"], indent=2, ensure_ascii=False)
                    if result["AgentScope"]["tool_calls"]
                    else "Nenhum tool call registrado.",
                    language="json",
                )

    st.markdown("### Comando para abrir o app")
    st.code(
        "cd Comparacao_Autogen_Agentescope\n"
        "..\\.venv\\Scripts\\streamlit.exe run streamlit_app.py",
        language="powershell",
    )
