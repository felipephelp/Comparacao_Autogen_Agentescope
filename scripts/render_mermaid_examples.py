from __future__ import annotations

import subprocess
from pathlib import Path
from shutil import which


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "fluxogramas_primitives_renderizados"
SOURCE_DIR = OUTPUT_DIR / "mmd"
IMAGE_DIR = OUTPUT_DIR / "png"


HEADER = """flowchart LR

classDef autogen fill:#E8F0FE,stroke:#2563EB,stroke-width:1.5,color:#0F172A;
classDef agentscope fill:#E8F0FE,stroke:#2563EB,stroke-width:1.5,color:#0F172A;
classDef compare fill:#FFF7ED,stroke:#EA580C,stroke-width:1.5,color:#7C2D12;
classDef neutral fill:#F8FAFC,stroke:#64748B,stroke-width:1.2,color:#0F172A;
classDef custom fill:#FEF2F2,stroke:#DC2626,stroke-width:1.5,color:#7F1D1D;

"""


DIAGRAMS = {
    "01_agente_unico": """
N0["Leitura visual<br/>Azul = primitive ou etapa nativa<br/>Vermelho = camada custom criada para equivalência"]:::compare

subgraph AG["AutoGen"]
direction TB
AG1["Task de entrada"]:::autogen --> AG2["run_agent_example(...)"]:::autogen
AG2 --> AG3["build_replay_assistant(...)"]:::autogen
AG3 --> AG4["ReplayChatCompletionClient"]:::autogen
AG4 --> AG5["AssistantAgent.run(...)"]:::autogen
AG5 --> AG6["output_writer / export_task_result"]:::autogen
end

subgraph CMP["Comparação estrutural"]
direction TB
C1["Primitive central do AutoGen:<br/>replay nativo"]:::compare
C2["No AgentScope, para este recorte,<br/>foi preciso criar scaffold de equivalência"]:::compare
C1 --> C3["Leitura correta:<br/>menos montagem não significa menos caixas no fluxo;<br/>significa menos código adaptador fora do framework analisado"]:::compare
C2 --> C3
end

subgraph AS["AgentScope"]
direction TB
AS1["Task de entrada"]:::agentscope --> AS2["build_agent(...)"]:::agentscope
AS2 --> AS3["ScriptedChatModel"]:::custom
AS3 --> AS4["Msg('user', ...)"]:::agentscope
AS4 --> AS5["agent(...) / resposta única"]:::agentscope
AS5 --> AS6["common.py export layer"]:::custom
end
""",
    "02_ferramenta_de_arquivos": """
N0["Leitura visual<br/>Azul = primitive ou etapa nativa<br/>Vermelho = camada custom criada para equivalência"]:::compare

subgraph AG["AutoGen"]
direction TB
AG1["Task de inspeção"]:::autogen --> AG2["build_replay_assistant(...)"]:::autogen
AG2 --> AG3["tools = file_explorer_tools()"]:::autogen
AG3 --> AG4["tool_call_result(...)"]:::autogen
AG4 --> AG5["AssistantAgent.run(...)"]:::autogen
AG5 --> AG6["Saída final + artifacts"]:::autogen
end

subgraph CMP["Comparação estrutural"]
direction TB
C1["AutoGen destaca:<br/>tool_call_result"]:::compare
C2["AgentScope destaca:<br/>Toolkit + ToolUseBlock + ToolResultBlock"]:::compare
C1 --> C3["Leitura: o AutoGen é mais curto;<br/>o AgentScope explicita melhor o ciclo da ferramenta;<br/>e o replay equivalente dependeu de scaffold custom"]:::compare
C2 --> C3
end

subgraph AS["AgentScope"]
direction TB
AS1["Task de inspeção"]:::agentscope --> AS2["build_agent(...)"]:::agentscope
AS2 --> AS3["Toolkit(...)"]:::agentscope
AS3 --> AS4["ToolUseBlock / tool_use(...)"]:::agentscope
AS4 --> AS5["ToolResultBlock / tool_result"]:::agentscope
AS5 --> AS6["ReActAgent / resposta final"]:::agentscope
end
""",
    "04_handoff_multiagente": """
N0["Leitura visual<br/>Azul = primitive ou etapa nativa<br/>Vermelho = camada custom criada para equivalência"]:::compare

subgraph AG["AutoGen"]
direction TB
AG1["Task de handoff"]:::autogen --> AG2["planner = build_replay_assistant"]:::autogen
AG2 --> AG3["analyst = build_replay_assistant"]:::autogen
AG3 --> AG4["RoundRobinGroupChat([planner, analyst])"]:::autogen
AG4 --> AG5["Turno 1: planner"]:::autogen
AG5 --> AG6["Turno 2: analyst"]:::autogen
AG6 --> AG7["run_agent_example(...)"]:::autogen
end

subgraph CMP["Comparação estrutural"]
direction TB
C1["AutoGen destaca:<br/>RoundRobinGroupChat"]:::compare
C2["AgentScope destaca:<br/>MsgHub + sequential_pipeline"]:::compare
C1 --> C3["Leitura: AutoGen ganha em concisão;<br/>AgentScope ganha em topologia explícita"]:::compare
C2 --> C3
end

subgraph AS["AgentScope"]
direction TB
AS1["Task de handoff"]:::agentscope --> AS2["planner = build_agent"]:::agentscope
AS2 --> AS3["analyst = build_agent"]:::agentscope
AS3 --> AS4["MsgHub(participants=[planner, analyst])"]:::agentscope
AS4 --> AS5["sequential_pipeline([...])"]:::agentscope
AS5 --> AS6["planner recebe e publica"]:::agentscope
AS6 --> AS7["analyst recebe e responde"]:::agentscope
end
""",
    "05_planner_executor": """
N0["Leitura visual<br/>Azul = primitive ou etapa nativa<br/>Vermelho = camada custom criada para equivalência"]:::compare

subgraph AG["AutoGen"]
direction TB
AG1["Task de workflow"]:::autogen --> AG2["planner = build_replay_assistant"]:::autogen
AG2 --> AG3["executor = build_replay_assistant"]:::autogen
AG3 --> AG4["tools = file_explorer_tools()"]:::autogen
AG4 --> AG5["tool_call_result(...)"]:::autogen
AG5 --> AG6["RoundRobinGroupChat([planner, executor])"]:::autogen
AG6 --> AG7["Planner -> Executor -> Saída"]:::autogen
end

subgraph CMP["Comparação estrutural"]
direction TB
C1["AutoGen destaca:<br/>menos primitives para o mesmo fluxo"]:::compare
C2["AgentScope destaca:<br/>mais primitives explícitas de fluxo e ferramenta"]:::compare
C1 --> C3["Leitura: é o melhor exemplo de trade-off entre concisão e controle arquitetural"]:::compare
C2 --> C3
end

subgraph AS["AgentScope"]
direction TB
AS1["Task de workflow"]:::agentscope --> AS2["planner = build_agent"]:::agentscope
AS2 --> AS3["executor = build_agent"]:::agentscope
AS3 --> AS4["Toolkit(list_text_files_tool)"]:::agentscope
AS4 --> AS5["MsgHub(...)"]:::agentscope
AS5 --> AS6["sequential_pipeline([planner, executor])"]:::agentscope
AS6 --> AS7["ToolUseBlock -> ToolResultBlock"]:::agentscope
AS7 --> AS8["Executor responde"]:::agentscope
end
""",
    "06_loop_de_reflexao": """
N0["Leitura visual<br/>Azul = primitive ou etapa nativa<br/>Vermelho = camada custom criada para equivalência"]:::compare

subgraph AG["AutoGen"]
direction TB
AG1["Task inicial"]:::autogen --> AG2["build_replay_assistant(...)"]:::autogen
AG2 --> AG3["Fila de respostas roteirizadas"]:::autogen
AG3 --> AG4["Draft v1"]:::autogen
AG4 --> AG5["Critique"]:::autogen
AG5 --> AG6["Draft v2"]:::autogen
AG6 --> AG7["run_agent_example(...)"]:::autogen
end

subgraph CMP["Comparação estrutural"]
direction TB
C1["AutoGen destaca:<br/>padrão já presente no recorte"]:::compare
C2["AgentScope destaca:<br/>processo intermediário mais explícito"]:::compare
C1 --> C3["Leitura: o AgentScope chegou no mesmo resultado,<br/>mas exigiu loop manual construído na comparação"]:::compare
C2 --> C3
end

subgraph AS["AgentScope"]
direction TB
AS1["Task inicial"]:::agentscope --> AS2["build_agent(...)"]:::agentscope
AS2 --> AS3["ScriptedChatModel"]:::custom
AS3 --> AS4["Msg 1 -> Draft v1"]:::agentscope
AS4 --> AS5["Msg 2 -> Critique"]:::agentscope
AS5 --> AS6["Msg 3 -> Draft v2"]:::agentscope
AS6 --> AS7["Export layer customizada"]:::custom
end
""",
    "09_human_in_the_loop": """
N0["Leitura visual<br/>Azul = primitive ou etapa nativa<br/>Vermelho = camada custom criada para equivalência"]:::compare

subgraph AG["AutoGen"]
direction TB
AG1["Task com aprovação"]:::autogen --> AG2["HUMAN_APPROVAL"]:::autogen
AG2 --> AG3{"Aprovado?"}:::neutral
AG3 -->|Sim| AG4["build_replay_assistant(...)"]:::autogen
AG4 --> AG5["tool_call_result(...)"]:::autogen
AG5 --> AG6["run_agent_example(...)"]:::autogen
AG3 -->|Não| AG7["Encerrar / rejeitar"]:::autogen
end

subgraph CMP["Comparação estrutural"]
direction TB
C1["AutoGen: gate humano fora da primitive principal"]:::compare
C2["AgentScope: gate humano fora da primitive principal"]:::compare
C1 --> C3["Leitura: não houve vantagem estrutural clara neste recorte"]:::compare
C2 --> C3
end

subgraph AS["AgentScope"]
direction TB
AS1["Task com aprovação"]:::agentscope --> AS2["reviewer = build_agent"]:::agentscope
AS2 --> AS3["proposal = reviewer(Msg(...))"]:::agentscope
AS3 --> AS4{"Aprovado?"}:::neutral
AS4 -->|Sim| AS5["executor = build_agent(...)"]:::agentscope
AS5 --> AS6["Toolkit(list_directory_tool)"]:::agentscope
AS6 --> AS7["ToolUseBlock -> execução"]:::agentscope
AS4 -->|Não| AS8["Encerrar / rejeitar"]:::agentscope
end
""",
}


def render_diagram(source_path: Path, output_path: Path) -> None:
    npx = which("npx.cmd") or which("npx")
    if npx is None:
        raise FileNotFoundError("npx/npx.cmd não encontrado no PATH.")
    command = [
        npx,
        "-y",
        "@mermaid-js/mermaid-cli",
        "-i",
        str(source_path),
        "-o",
        str(output_path),
        "-t",
        "neutral",
        "-b",
        "transparent",
    ]
    subprocess.run(command, check=True)


def main() -> None:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    for name, body in DIAGRAMS.items():
        source_path = SOURCE_DIR / f"{name}.mmd"
        image_path = IMAGE_DIR / f"{name}.png"
        source_path.write_text(HEADER + body.strip() + "\n", encoding="utf-8")
        render_diagram(source_path, image_path)

    readme = OUTPUT_DIR / "README.md"
    readme.write_text(
        "# Fluxogramas Renderizados\n\n"
        "- `mmd/`: fontes Mermaid por exemplo\n"
        "- `png/`: imagens renderizadas por exemplo\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
