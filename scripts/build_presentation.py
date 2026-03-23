from __future__ import annotations

import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


COMPARISON_ROOT = Path(__file__).resolve().parents[1]
if str(COMPARISON_ROOT) not in sys.path:
    sys.path.insert(0, str(COMPARISON_ROOT))

from comparison_content import (  # noqa: E402
    CAPABILITY_ROWS,
    FRAMEWORK_EXCLUSIVES,
    SCENARIO_CONTENT,
    SCENARIO_ORDER,
)


PROJECT_ROOT = COMPARISON_ROOT.parent
TEMPLATE_PATH = PROJECT_ROOT / "Apresentacao_Modelo" / "Master Shell-LLM 2026.pptx"
OUTPUT_PATH = COMPARISON_ROOT / "Comparacao_AutoGen_AgentScope.pptx"
MANIFEST_PATH = COMPARISON_ROOT / "comparison_manifest.json"

ACCENT = RGBColor(31, 94, 91)
ACCENT_LIGHT = RGBColor(225, 238, 236)
TEXT = RGBColor(34, 34, 34)
PANEL = RGBColor(245, 243, 239)
BORDER = RGBColor(202, 198, 191)
WHITE = RGBColor(255, 255, 255)

OFFICIAL_REFERENCES = [
    "AutoGen docs - Handoffs: https://microsoft.github.io/autogen/dev/user-guide/core-user-guide/design-patterns/handoffs.html",
    "AutoGen repository: https://github.com/microsoft/autogen",
    "AgentScope docs - Multi-Agent Debate / MsgHub: https://doc.agentscope.io/tutorial/workflow_multiagent_debate.html",
    "AgentScope documentation home: https://doc.agentscope.io/",
    "AgentScope repository: https://github.com/agentscope-ai/agentscope",
]

SECONDARY_COMPARISON_REFERENCES = [
    "A2A MCP directory entry for AgentScope (secondary comparison source): https://a2a-mcp.org/entry/agentscope",
    "AgentRace benchmarking insights (secondary benchmark source): https://agent-race.github.io/insights",
]


def load_manifest() -> list[dict]:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def set_run_text(run, *, font_name: str = "Calibri", font_size: float = 18, bold: bool = False, color: RGBColor = TEXT) -> None:
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color


def set_textbox_text(
    text_frame,
    text: str,
    *,
    font_name: str = "Calibri",
    font_size: float = 18,
    bold: bool = False,
    color: RGBColor = TEXT,
    align=PP_ALIGN.LEFT,
) -> None:
    text_frame.clear()
    paragraph = text_frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = text
    set_run_text(run, font_name=font_name, font_size=font_size, bold=bold, color=color)


def add_bullets(text_frame, bullets: list[str], *, font_size: float = 18) -> None:
    text_frame.clear()
    for idx, bullet in enumerate(bullets):
        paragraph = text_frame.paragraphs[0] if idx == 0 else text_frame.add_paragraph()
        paragraph.text = bullet
        paragraph.level = 0
        paragraph.alignment = PP_ALIGN.LEFT
        for run in paragraph.runs:
            set_run_text(run, font_size=font_size)


def add_panel(slide, left: float, top: float, width: float, height: float):
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = PANEL
    shape.line.color.rgb = BORDER
    shape.line.width = Pt(1)
    return shape


def add_panel_with_title(slide, *, left: float, top: float, width: float, height: float, title: str, title_size: float = 16):
    add_panel(slide, left, top, width, height)
    stripe = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(0.18),
    )
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = ACCENT
    stripe.line.fill.background()
    label = slide.shapes.add_textbox(Inches(left + 0.15), Inches(top + 0.12), Inches(width - 0.3), Inches(0.32))
    set_textbox_text(label.text_frame, title, font_size=title_size, bold=True)


def add_code_box(slide, *, left: float, top: float, width: float, height: float, title: str, code: str, font_size: float = 10.5) -> None:
    add_panel_with_title(slide, left=left, top=top, width=width, height=height, title=title, title_size=14.5)
    textbox = slide.shapes.add_textbox(Inches(left + 0.15), Inches(top + 0.45), Inches(width - 0.3), Inches(height - 0.55))
    textbox.text_frame.word_wrap = True
    textbox.text_frame.vertical_anchor = MSO_ANCHOR.TOP
    set_textbox_text(textbox.text_frame, code, font_name="Courier New", font_size=font_size)


def add_rich_note(slide, *, left: float, top: float, width: float, height: float, items: list[tuple[str, str]], font_size: float = 14) -> None:
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT_LIGHT
    shape.line.color.rgb = ACCENT
    shape.line.width = Pt(1)
    text_frame = shape.text_frame
    text_frame.clear()
    text_frame.word_wrap = True
    for idx, (label, text) in enumerate(items):
        paragraph = text_frame.paragraphs[0] if idx == 0 else text_frame.add_paragraph()
        label_run = paragraph.add_run()
        label_run.text = label + " "
        set_run_text(label_run, font_size=font_size, bold=True)
        text_run = paragraph.add_run()
        text_run.text = text
        set_run_text(text_run, font_size=font_size)


def add_metric_badge(slide, *, left: float, top: float, width: float, title: str, value: str) -> None:
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(0.72),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT
    shape.line.fill.background()
    shape.text_frame.clear()
    p1 = shape.text_frame.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    r1 = p1.add_run()
    r1.text = value
    set_run_text(r1, font_size=20, bold=True, color=WHITE)
    p2 = shape.text_frame.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run()
    r2.text = title
    set_run_text(r2, font_size=10, color=WHITE)


def add_table(slide, rows: int, cols: int, *, left: float, top: float, width: float, height: float):
    return slide.shapes.add_table(rows, cols, Inches(left), Inches(top), Inches(width), Inches(height)).table


def format_table(table, *, header_font: float = 11.5, body_font: float = 10) -> None:
    for row_idx, row in enumerate(table.rows):
        for cell in row.cells:
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if row_idx == 0 else PANEL
            cell.text_frame.word_wrap = True
            for paragraph in cell.text_frame.paragraphs:
                for run in paragraph.runs:
                    set_run_text(run, font_size=header_font if row_idx == 0 else body_font, bold=row_idx == 0)


def title_only_slide(prs: Presentation, title: str):
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    title_shape = slide.shapes.title
    title_shape.text_frame.clear()
    paragraph = title_shape.text_frame.paragraphs[0]
    run = paragraph.add_run()
    run.text = title
    set_run_text(run, font_size=26, bold=True)
    return slide


def winner_label(scenario: dict) -> str:
    if scenario["winner"] == "AutoGen":
        return "Vantagem AutoGen"
    if scenario["winner"] == "AgentScope":
        return "Vantagem AgentScope"
    return "Sem vantagem clara"


def set_speaker_notes(slide, bullets: list[str]) -> None:
    notes_frame = slide.notes_slide.notes_text_frame
    if notes_frame is None:
        return
    notes_frame.clear()
    for idx, bullet in enumerate(bullets):
        paragraph = notes_frame.paragraphs[0] if idx == 0 else notes_frame.add_paragraph()
        paragraph.text = bullet


def add_framework_detail_panel(
    slide,
    *,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    unique_items: list[str],
    allows: list[str],
    limits: list[str],
) -> None:
    add_panel_with_title(slide, left=left, top=top, width=width, height=height, title=title, title_size=13.5)
    textbox = slide.shapes.add_textbox(Inches(left + 0.14), Inches(top + 0.43), Inches(width - 0.28), Inches(height - 0.5))
    bullets = [
        f"Exclusivo aqui: {', '.join(unique_items)}",
        f"Permite: {'; '.join(allows)}",
        f"Não traz pronto: {'; '.join(limits)}",
    ]
    add_bullets(textbox.text_frame, bullets, font_size=10.3)


def build_presentation() -> None:
    manifest = load_manifest()
    matched_outputs = sum(1 for item in manifest if item["autogen_output"] == item["agentscope_output"])
    scenarios_without_official = sum(
        1
        for item in manifest
        if "sem exemplo oficial" in item["agentscope_status"].lower()
        or item["closest_agentscope_example"].lower() in {"não encontrado", "nao encontrado", "nÃ£o encontrado"}
    )

    prs = Presentation(str(TEMPLATE_PATH))

    slide = prs.slides[0]
    slide.shapes[0].text = "AutoGen vs AgentScope"
    slide.shapes[1].text = "Comparação clara para escolha de framework\nRepositórios locais analisados em 23 de março de 2026"
    set_speaker_notes(
        slide,
        [
            "Abrir dizendo que a apresentação compara frameworks em nível de código e de decisão arquitetural.",
            "Contextualizar que o recorte foi construído sobre exemplos do AutoGen e equivalentes no AgentScope.",
            "Explicar que o objetivo não é escolher um vencedor universal, mas mostrar quando cada framework faz mais sentido.",
        ],
    )

    slide = prs.slides[1]
    slide.shapes[0].text = ""
    title = slide.shapes.add_textbox(Inches(0.72), Inches(0.82), Inches(8.2), Inches(0.45))
    set_textbox_text(title.text_frame, "Resumo executivo", font_size=26, bold=True)
    left = slide.shapes.add_textbox(Inches(0.8), Inches(1.55), Inches(4.05), Inches(2.0))
    add_bullets(
        left.text_frame,
        [
            "AutoGen ficou melhor para demos determinísticas, exemplos curtos e laboratórios com artefatos padronizados.",
            "AgentScope ficou melhor quando a decisão depende de topologia de fluxo, Toolkit, memória, skills e MCP.",
            "Quando a saída final é igual, a escolha deve ser feita pelas primitives e pelo custo de montagem.",
        ],
        font_size=15.5,
    )
    right = slide.shapes.add_textbox(Inches(5.0), Inches(1.55), Inches(4.0), Inches(2.0))
    add_bullets(
        right.text_frame,
        [
            "Cenários comparados: 01, 02, 04, 05, 06 e 09.",
            f"Saídas finais alinhadas: {matched_outputs}/6.",
            f"Sem equivalente oficial direto no AgentScope: {scenarios_without_official}.",
        ],
        font_size=15.5,
    )
    add_metric_badge(slide, left=0.85, top=3.75, width=1.9, title="cenários", value="6")
    add_metric_badge(slide, left=3.05, top=3.75, width=2.1, title="saídas iguais", value=f"{matched_outputs}/6")
    add_metric_badge(slide, left=5.55, top=3.75, width=2.8, title="sem equivalente oficial", value=str(scenarios_without_official))
    add_rich_note(
        slide,
        left=0.85,
        top=4.68,
        width=8.2,
        height=0.78,
        items=[
            ("Vantagem AutoGen:", "melhor caminho curto para replay e padronização de laboratório."),
            ("Vantagem AgentScope:", "melhor exposição da topologia do fluxo e do ecossistema ao redor do agente."),
        ],
    )
    set_speaker_notes(
        slide,
        [
            "Abrir a apresentação deixando claro que esta comparação é orientada à decisão arquitetural, não apenas à saída final.",
            "Explicar que AutoGen apareceu mais forte para replay e laboratório, enquanto AgentScope apareceu mais forte para topologia explícita e ecossistema.",
            "Antecipar que as saídas ficaram alinhadas nos seis cenários e, por isso, o foco principal será custo de montagem e primitives.",
        ],
    )

    slide = title_only_slide(prs, "Escopo e limites")
    body = slide.shapes.add_textbox(Inches(0.72), Inches(1.25), Inches(8.45), Inches(2.6))
    add_bullets(
        body.text_frame,
        [
            "Recorte baseado em 6 exemplos do AutoGen executados localmente e equivalentes construídos no AgentScope.",
            "Dois cenários no AgentScope não tinham equivalente oficial direto e precisaram de implementação manual.",
            "A comparação mede equivalência de saída, primitives, transcript e custo de montagem; não é benchmark completo de latência ou custo.",
            "Como o recorte usa cenários controlados e deterministicamente guiados, saída final igual não implica equivalência de framework.",
        ],
        font_size=16,
    )
    add_rich_note(
        slide,
        left=0.85,
        top=4.3,
        width=8.2,
        height=0.82,
        items=[
            ("Leitura correta:", "os resultados desta apresentação valem para este recorte de exemplos e para os repositórios locais analisados, não para todo o universo de uso dos frameworks."),
        ],
    )
    set_speaker_notes(
        slide,
        [
            "Explicar o recorte metodológico para evitar sobreconclusões.",
            "Ressaltar que a comparação não é benchmark universal de performance, custo ou qualidade aberta.",
            "Destacar que a leitura correta é: mesmas saídas, mas diferentes primitives, diferente visibilidade do fluxo e diferente custo de implementação.",
        ],
    )

    slide = title_only_slide(prs, "Sumário dos códigos")
    body = slide.shapes.add_textbox(Inches(0.72), Inches(1.18), Inches(8.4), Inches(2.3))
    add_bullets(
        body.text_frame,
        [
            "Comparados: 01_basic_agent_chat, 02_tools_file_explorer, 04_multi_agent_handoff, 05_planner_executor, 06_reflection_loop e 09_human_in_the_loop.",
            "Todos os 6 cenários ficaram com a mesma saída final, então a comparação precisa olhar o código e as primitives.",
            "Nos cenários 06 e 09 não havia equivalente oficial direto no AgentScope; os equivalentes foram construídos.",
        ],
        font_size=16,
    )
    table = add_table(slide, len(SCENARIO_ORDER) + 1, 3, left=0.7, top=3.35, width=8.45, height=1.95)
    table.cell(0, 0).text = "Cenário"
    table.cell(0, 1).text = "Veredito"
    table.cell(0, 2).text = "Leitura curta"
    for row_idx, scenario_id in enumerate(SCENARIO_ORDER, start=1):
        scenario = SCENARIO_CONTENT[scenario_id]
        table.cell(row_idx, 0).text = scenario["short_title"]
        table.cell(row_idx, 1).text = winner_label(scenario)
        table.cell(row_idx, 2).text = scenario["difference_summary"]
    format_table(table, header_font=11, body_font=9.2)
    set_speaker_notes(
        slide,
        [
            "Apresentar rapidamente o mapa dos seis cenários para orientar a audiência antes dos exemplos.",
            "Explicar que o veredito aqui é um resumo executivo; a defesa de cada veredito vem nos slides seguintes.",
            "Se houver pouco tempo, este é o slide de navegação que permite pular para os cenários mais relevantes.",
        ],
    )

    slide = title_only_slide(prs, "Capacidades exclusivas")
    add_panel_with_title(slide, left=0.45, top=1.05, width=4.15, height=3.6, title="AutoGen traz pronto aqui")
    box = slide.shapes.add_textbox(Inches(0.62), Inches(1.45), Inches(3.8), Inches(3.0))
    add_bullets(
        box.text_frame,
        [f"{item['item']}: {item['impact']}" for item in FRAMEWORK_EXCLUSIVES["AutoGen"]],
        font_size=12.2,
    )
    add_panel_with_title(slide, left=4.9, top=1.05, width=4.45, height=3.6, title="AgentScope traz pronto aqui")
    box = slide.shapes.add_textbox(Inches(5.07), Inches(1.45), Inches(4.08), Inches(3.0))
    add_bullets(
        box.text_frame,
        [f"{item['item']}: {item['impact']}" for item in FRAMEWORK_EXCLUSIVES["AgentScope"]],
        font_size=12.2,
    )
    add_rich_note(
        slide,
        left=0.65,
        top=4.92,
        width=8.6,
        height=0.62,
        items=[
            ("Leitura correta:", "exclusividade não significa superioridade absoluta; significa vantagem quando aquele tipo de problema realmente importa."),
        ],
    )
    set_speaker_notes(
        slide,
        [
            "Explicar que este slide separa capacidades que apareceram como nativas ou centrais no recorte.",
            "Ressaltar que o objetivo não é dizer que um framework faz tudo e o outro não faz nada, mas mostrar custo relativo de chegar no mesmo lugar.",
            "Usar este slide para preparar a discussão dos exemplos em que a saída final não muda, mas a ergonomia muda bastante.",
        ],
    )

    slide = title_only_slide(prs, "Matriz de capacidades")
    table = add_table(slide, len(CAPABILITY_ROWS) + 1, 4, left=0.25, top=1.0, width=9.25, height=4.25)
    headers = ["Capacidade", "AutoGen", "AgentScope", "Impacto na escolha"]
    for col_idx, header in enumerate(headers):
        table.cell(0, col_idx).text = header
    for row_idx, row in enumerate(CAPABILITY_ROWS, start=1):
        table.cell(row_idx, 0).text = row["capability"]
        table.cell(row_idx, 1).text = row["autogen"]
        table.cell(row_idx, 2).text = row["agentscope"]
        table.cell(row_idx, 3).text = row["decision"]
    format_table(table, header_font=10.5, body_font=8.6)
    set_speaker_notes(
        slide,
        [
            "Usar a matriz como o slide mais criterioso da apresentação, porque ela separa capacidade, implementação observada e impacto real na escolha.",
            "Se questionarem o rigor, voltar a este slide e ao de escopo e limites.",
            "Destacar em especial replay, RoundRobinGroupChat, MsgHub, Toolkit, memória e exportação de artefatos.",
        ],
    )

    slide = title_only_slide(prs, "Saídas finais comparadas")
    table = add_table(slide, len(manifest) + 1, 4, left=0.3, top=1.15, width=9.2, height=3.8)
    headers = ["Cenário", "AutoGen", "AgentScope", "Leitura"]
    for col_idx, header in enumerate(headers):
        table.cell(0, col_idx).text = header
    for row_idx, item in enumerate(manifest, start=1):
        scenario = SCENARIO_CONTENT[item["example_id"]]
        table.cell(row_idx, 0).text = scenario["short_title"]
        table.cell(row_idx, 1).text = item["autogen_output"]
        table.cell(row_idx, 2).text = item["agentscope_output"]
        table.cell(row_idx, 3).text = scenario["same_output_note"]
    format_table(table, header_font=10.8, body_font=8.6)
    add_metric_badge(slide, left=0.7, top=5.08, width=2.1, title="saídas iguais", value=f"{matched_outputs}/6")
    add_rich_note(
        slide,
        left=3.2,
        top=5.05,
        width=6.0,
        height=0.7,
        items=[
            ("Mesmo texto final não basta:", "nos seis cenários a escolha muda por código, primitives e custo de montagem, não pelo output final."),
        ],
        font_size=13,
    )
    set_speaker_notes(
        slide,
        [
            "Este slide é propositalmente provocativo: mostra que olhar apenas a saída final pode levar a uma decisão errada.",
            "Explicar que seis em seis saídas iguais não anulam as diferenças; pelo contrário, tornam as primitives ainda mais importantes.",
            "A partir daqui, a fala deve migrar do output para o desenho do sistema.",
        ],
    )

    for scenario_id in SCENARIO_ORDER:
        scenario = SCENARIO_CONTENT[scenario_id]
        item = next(entry for entry in manifest if entry["example_id"] == scenario_id)
        slide = title_only_slide(prs, f"Exemplo: {scenario['short_title']}")
        add_rich_note(
            slide,
            left=0.42,
            top=0.98,
            width=8.98,
            height=0.7,
            items=[
                ("Veredito:", f"{winner_label(scenario)}. {scenario['winner_reason']}"),
                ("Sem mudança na saída:", scenario["same_output_note"]),
            ],
            font_size=12.5,
        )
        add_code_box(slide, left=0.35, top=1.82, width=4.45, height=1.55, title="AutoGen: código comentado", code=scenario["autogen_code"], font_size=9.6)
        add_code_box(slide, left=5.0, top=1.82, width=4.45, height=1.55, title="AgentScope: código comentado", code=scenario["agentscope_code"], font_size=9.6)
        add_code_box(slide, left=0.35, top=3.52, width=4.45, height=0.95, title="AutoGen: saída", code=item["autogen_output"], font_size=10)
        add_code_box(slide, left=5.0, top=3.52, width=4.45, height=0.95, title="AgentScope: saída", code=item["agentscope_output"], font_size=10)
        add_framework_detail_panel(
            slide,
            left=0.35,
            top=4.62,
            width=4.45,
            height=1.7,
            title="AutoGen: o que permite e o que não traz pronto",
            unique_items=scenario["autogen_unique"],
            allows=scenario["autogen_allows"],
            limits=scenario["autogen_limits"],
        )
        add_framework_detail_panel(
            slide,
            left=5.0,
            top=4.62,
            width=4.45,
            height=1.7,
            title="AgentScope: o que permite e o que não traz pronto",
            unique_items=scenario["agentscope_unique"],
            allows=scenario["agentscope_allows"],
            limits=scenario["agentscope_limits"],
        )
        add_rich_note(
            slide,
            left=0.42,
            top=6.42,
            width=8.98,
            height=0.62,
            items=[
                ("Vantagem AutoGen:", scenario["autogen_edge"]),
                ("Vantagem AgentScope:", scenario["agentscope_edge"]),
            ],
            font_size=12.2,
        )
        set_speaker_notes(
            slide,
            [
                f"Abrir o exemplo {scenario['short_title']} explicando primeiro o veredito: {winner_label(scenario)}.",
                f"Ressaltar que a saída final ficou alinhada, mas a diferença principal foi: {scenario['difference_summary']}",
                f"Quando apontar AutoGen, enfatizar: {scenario['autogen_edge']}",
                f"Quando apontar AgentScope, enfatizar: {scenario['agentscope_edge']}",
                f"Fechar o slide com a regra de decisão: {scenario['choose_when']}",
            ],
        )

    slide = title_only_slide(prs, "Pontos fortes e fracos")
    add_panel_with_title(slide, left=0.45, top=1.05, width=4.15, height=1.7, title="AutoGen: pontos fortes")
    box = slide.shapes.add_textbox(Inches(0.62), Inches(1.45), Inches(3.8), Inches(1.12))
    add_bullets(
        box.text_frame,
        [
            "Replay pronto para demos e testes.",
            "Round-robin enxuto para multiagentes simples.",
            "Artefatos padronizados com pouco ruído.",
        ],
        font_size=13,
    )
    add_panel_with_title(slide, left=4.9, top=1.05, width=4.45, height=1.7, title="AutoGen: pontos fracos")
    box = slide.shapes.add_textbox(Inches(5.07), Inches(1.45), Inches(4.05), Inches(1.12))
    add_bullets(
        box.text_frame,
        [
            "Menos explicitude de topologia nos exemplos comparados.",
            "Parte da lógica especial fica fora das primitives centrais.",
            "Ecossistema mais espalhado em vários pacotes.",
        ],
        font_size=13,
    )
    add_panel_with_title(slide, left=0.45, top=3.0, width=4.15, height=1.75, title="AgentScope: pontos fortes")
    box = slide.shapes.add_textbox(Inches(0.62), Inches(3.4), Inches(3.8), Inches(1.18))
    add_bullets(
        box.text_frame,
        [
            "MsgHub e pipelines mais flexíveis.",
            "Boa base para memória, skills, MCP e observabilidade.",
            "Processo intermediário mais fácil de expor.",
        ],
        font_size=13,
    )
    add_panel_with_title(slide, left=4.9, top=3.0, width=4.45, height=1.75, title="AgentScope: pontos fracos")
    box = slide.shapes.add_textbox(Inches(5.07), Inches(3.4), Inches(4.05), Inches(1.18))
    add_bullets(
        box.text_frame,
        [
            "Mais boilerplate para reproduzir demos offline simples.",
            "Dois cenários precisaram ser construídos sem exemplo oficial equivalente.",
            "Pior caminho curto para laboratórios padronizados neste recorte.",
        ],
        font_size=13,
    )
    add_rich_note(
        slide,
        left=0.75,
        top=5.05,
        width=8.4,
        height=0.72,
        items=[
            ("Vantagem AutoGen:", "provar a ideia rápido com pouco código."),
            ("Vantagem AgentScope:", "investir em arquitetura, ferramentas e crescimento do sistema."),
        ],
    )
    set_speaker_notes(
        slide,
        [
            "Usar este slide como síntese honesta: cada framework ganhou em um tipo diferente de problema.",
            "Evitar linguagem absoluta; o valor deste slide é reconhecer trade-offs e não vender um vencedor universal.",
            "Se a audiência pedir recomendação rápida, apontar a nota inferior: AutoGen para provar a ideia; AgentScope para arquitetura.",
        ],
    )

    slide = title_only_slide(prs, "Referências")
    add_panel_with_title(slide, left=0.45, top=1.05, width=4.15, height=3.7, title="Fontes oficiais usadas")
    box = slide.shapes.add_textbox(Inches(0.62), Inches(1.45), Inches(3.78), Inches(3.1))
    add_bullets(box.text_frame, OFFICIAL_REFERENCES, font_size=11.2)
    add_panel_with_title(slide, left=4.9, top=1.05, width=4.45, height=3.7, title="Comparações existentes encontradas")
    box = slide.shapes.add_textbox(Inches(5.07), Inches(1.45), Inches(4.05), Inches(3.1))
    add_bullets(box.text_frame, SECONDARY_COMPARISON_REFERENCES, font_size=11.2)
    add_rich_note(
        slide,
        left=0.7,
        top=4.95,
        width=8.45,
        height=0.78,
        items=[
            ("Critério de uso:", "as fontes oficiais sustentam as características dos frameworks; as fontes secundárias servem apenas como referência de comparações já existentes no mercado."),
        ],
        font_size=12.5,
    )
    set_speaker_notes(
        slide,
        [
            "Explicar que eu não encontrei um head-to-head oficial e definitivo AutoGen vs AgentScope dos mantenedores.",
            "Por isso, usei documentação oficial para sustentar características de cada framework e deixei comparativos externos apenas como referência secundária.",
            "Se a audiência quiser auditar as conclusões, este é o slide para voltar.",
        ],
    )

    slide = title_only_slide(prs, "Conclusão")
    body = slide.shapes.add_textbox(Inches(0.72), Inches(1.35), Inches(8.5), Inches(2.25))
    add_bullets(
        body.text_frame,
        [
            "Se a prioridade for ensinar, repetir e validar exemplos curtos, AutoGen foi a escolha mais forte neste recorte.",
            "Se a prioridade for desenhar a arquitetura do fluxo, conectar componentes e crescer o ecossistema do agente, AgentScope foi mais forte.",
            "Quando a saída final é igual, a escolha correta depende das primitives, da clareza do fluxo e do custo de montagem.",
        ],
        font_size=18,
    )
    add_rich_note(
        slide,
        left=0.85,
        top=4.15,
        width=8.1,
        height=0.74,
        items=[
            ("Regra prática:", "AutoGen para provar a ideia rápido; AgentScope para investir em controle arquitetural."),
        ],
    )
    set_speaker_notes(
        slide,
        [
            "Fechar reafirmando que a comparação não escolhe um vencedor absoluto, e sim o framework mais adequado ao contexto.",
            "Se o objetivo for demo, ensino e reprodução controlada, indicar AutoGen.",
            "Se o objetivo for topologia explícita, observabilidade e evolução de sistema, indicar AgentScope.",
        ],
    )

    prs.save(str(OUTPUT_PATH))


if __name__ == "__main__":
    build_presentation()
