"""
Sanskrit Shabdabodha Padārtha-Level Graph Generator
Parses sb_words output from the Sanskrit grammar model and renders
a Step-3 style graph (including Vākya-ārtha) using NetworkX + Matplotlib.
"""

import io
import json
import re
import textwrap
import base64
from dataclasses import dataclass, field
from typing import Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import matplotlib.font_manager as fm

def _find_devanagari_font() -> str:
    candidates = [
        "Nirmala UI", "Mangal", "Noto Sans Devanagari", 
        "Noto Serif Devanagari", "Kohinoor Devanagari", 
        "Devanagari Sangam MN", "Lohit Devanagari", "FreeSerif", "FreeSans"
    ]
    available = {f.name for f in fm.fontManager.ttflist}
    for name in candidates:
        if name in available:
            return name
    return "DejaVu Sans"

FONT_DEVANAGARI = _find_devanagari_font()
matplotlib.rcParams["font.family"] = FONT_DEVANAGARI
matplotlib.rcParams["axes.unicode_minus"] = False

@dataclass
class PadaNode:
    pada_id: str          
    word: str             
    segments: list[str] = field(default_factory=list)  

@dataclass
class PadarthaNode:
    node_id: str          
    label: str            
    role: str             
    pada_id: str          
    segment: str          

@dataclass
class Edge:
    source: str
    target: str
    label: str            
    color: str            

ROLE_DISPLAY = {
    "कर्म":      "(कर्म)", "कर्तृ":     "(कर्तृ)", "व्यापार":   "(व्यापार)",
    "प्रथमपुरुष": "(प्रथमपुरुष)", "वर्तमानकाल": "(वर्तमानकाल)", "एकवचन":    "(एकवचन)",
    "सम्प्रदान":  "(सम्प्रदान)", "अपादान":   "(अपादान)", "करण":      "(करण)",
    "अधिकरण":   "(अधिकरण)", "सम्बन्ध":   "(सम्बन्ध)",
}

PRAKARA_LABEL = "प्रकारतानिरूपितविशेष्यता-"
PRAKARA_SHORT = "प्रका-वि"

# Color Palette matching the layout specs
PADA_COLOR, PADA_BORDER = "#EBF5FB", "#2874A6"
PADARTHA_COLOR, PADARTHA_BORDER = "#EAFAF1", "#1E8449"
VAKYA_COLOR, VAKYA_BORDER = "#FCE4D6", "#C65911"
GRAY_EDGE, MAROON_EDGE = "#888888", "#8B0000"

def parse_sb_words(sb_words_str: str) -> tuple[list[PadaNode], list[PadarthaNode], list[Edge]]:
    try:
        data = json.loads(sb_words_str)
        if isinstance(data, dict) and "sb_words" in data:
            sb_words_str = data["sb_words"]
    except (json.JSONDecodeError, TypeError):
        pass

    normalised = sb_words_str.replace("\\n", "\n")
    word_entries = [w.strip() for w in normalised.split("\n") if w.strip()]

    padas: list[PadaNode] = []
    padartha_nodes: list[PadarthaNode] = []
    edges: list[Edge] = []
    node_counter = 0

    for w_idx, entry in enumerate(word_entries):
        pada_id = f"pada_{w_idx}"
        tokens = re.findall(r'\(([^)]+)\)', entry)

        if tokens:
            first = tokens[0]
            parts = first.split("_")
            root = next((p[6:] for p in parts if p.startswith("प्रकृ-")), "")
            suffix = next((p[13:] for p in parts if p.startswith("प्रनि-त्यर्थ-")), "")
            word_display = root + suffix if suffix else root
        else:
            word_display = f"word_{w_idx}"

        pada = PadaNode(pada_id=pada_id, word=word_display, segments=[])
        padas.append(pada)

        prev_node_id: Optional[str] = None
        for tok in tokens:
            parts = tok.split("_")
            prakriti = next((p[6:] for p in parts if p.startswith("प्रकृ-")), "")
            suffix_part = next((p[13:] for p in parts if p.startswith("प्रनि-त्यर्थ-")), "")
            role = next((p[6:] for p in parts if p.startswith("प्रनि-") and not p.startswith("प्रनि-त्यर्थ-")), "")

            nid = f"pn_{node_counter}"
            node_counter += 1

            role_display = ROLE_DISPLAY.get(role, f"({role})" if role else f"({prakriti})")
            pn = PadarthaNode(node_id=nid, label=prakriti, role=role_display, pada_id=pada_id, segment=suffix_part or prakriti)
            padartha_nodes.append(pn)
            pada.segments.append(suffix_part or prakriti)

            edges.append(Edge(source=pada_id, target=nid, label=f"seg: {suffix_part or prakriti}", color="gray"))

            if prev_node_id is not None:
                edges.append(Edge(source=nid, target=prev_node_id, label=PRAKARA_LABEL, color="maroon"))
            prev_node_id = nid

    return padas, padartha_nodes, edges

def compute_layout(padas: list[PadaNode], padartha_nodes: list[PadarthaNode]) -> dict[str, tuple[float, float]]:
    positions: dict[str, tuple[float, float]] = {}
    groups: dict[str, list[PadarthaNode]] = {p.pada_id: [] for p in padas}
    for pn in padartha_nodes:
        groups[pn.pada_id].append(pn)

    x = 0.0
    GROUP_GAP, NODE_GAP = 1.6, 1.8

    for pada in padas:
        group = groups[pada.pada_id]
        n = max(len(group), 1)
        group_width = (n - 1) * NODE_GAP
        center_x = x + group_width / 2
        positions[pada.pada_id] = (center_x, 2.0)

        for i, pn in enumerate(group):
            px = x + i * NODE_GAP
            positions[pn.node_id] = (px, 0.0)
        x += group_width + GROUP_GAP

    # Calculate center point for Step 3 Box placement
    all_x = [v[0] for v in positions.values()] or [0]
    mid_x = (min(all_x) + max(all_x)) / 2
    positions["vakyartha_node"] = (mid_x, -2.0)
    
    return positions

def _box(ax, x, y, text, sub_text="", color=PADARTHA_COLOR, border=PADARTHA_BORDER, width=1.4, height=0.55, fontsize=9):
    rect = FancyBboxPatch((x - width / 2, y - height / 2), width, height, boxstyle="round,pad=0.05", linewidth=1.2, edgecolor=border, facecolor=color, zorder=3)
    ax.add_patch(rect)
    ax.text(x, y + 0.04, text, ha="center", va="center", fontsize=fontsize, zorder=4, fontfamily=FONT_DEVANAGARI)
    if sub_text:
        ax.text(x, y - 0.18, sub_text, ha="center", va="center", fontsize=fontsize - 1.5, color="#333333", zorder=4, fontfamily=FONT_DEVANAGARI)

def _curved_arrow(ax, x1, y1, x2, y2, color, label="", connectionstyle="arc3,rad=0.25", fontsize=6.5):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1, connectionstyle=connectionstyle), zorder=2)
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        length = max((dx**2 + dy**2) ** 0.5, 0.001)
        ox, oy = -dy / length * 0.2, dx / length * 0.2
        ax.text(mx + ox, my + oy, label, fontsize=fontsize, color=color, ha="center", va="center", zorder=5, fontfamily=FONT_DEVANAGARI,
                bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.8))

def generate_plot_buffer(padas: list[PadaNode], padartha_nodes: list[PadarthaNode], edges: list[Edge], title: str) -> io.BytesIO:
    positions = compute_layout(padas, padartha_nodes)
    fig_w = max(15, len(padartha_nodes) * 1.9)
    fig, ax = plt.subplots(figsize=(fig_w, 8))
    ax.set_aspect("equal")
    ax.axis("off")

    all_x = [v[0] for v in positions.values()] or [0]
    x_min, x_max = min(all_x) - 1.5, max(all_x) + 1.5

    # 3-Tier Layer Background Bands
    ax.add_patch(plt.Rectangle((x_min, 1.4), x_max - x_min, 1.2, color="#F4F7F9", zorder=0))
    ax.text(x_min + 0.1, 2.5, "Step 1 — Pada level (words / segmentations)", fontsize=9.5, color="#1F4E79", va="top", fontweight="bold")

    ax.add_patch(plt.Rectangle((x_min, -0.8), x_max - x_min, 1.6, color="#EFA7A7" if False else "#EBF7EE", zorder=0))
    ax.text(x_min + 0.1, 0.65, "Step 2 — Padārtha level (denoted meanings)", fontsize=9.5, color="#1E8449", va="top", fontweight="bold")

    ax.add_patch(plt.Rectangle((x_min, -2.7), x_max - x_min, 1.3, color="#FDF2EC", zorder=0))
    ax.text(x_min + 0.1, -1.55, "Step 3 — Vākya-ārtha links (प्रकारतानिरूपितविशेष्यता)", fontsize=9.5, color="#A54A11", va="top", fontweight="bold")

    # Render structural linkages
    for edge in edges:
        x1, y1 = positions.get(edge.source, (0, 0))
        x2, y2 = positions.get(edge.target, (0, 0))
        if edge.color == "gray":
            _curved_arrow(ax, x1, y1, x2, y2, color=GRAY_EDGE, label=edge.label, connectionstyle="arc3,rad=0.0", fontsize=6)
        else:
            dist = abs(x2 - x1)
            rad = 0.22 + dist * 0.03
            cs = f"arc3,rad={ (1 if x1 < x2 else -1) * rad }"
            _curved_arrow(ax, x1, y1, x2, y2, color=MAROON_EDGE, label=PRAKARA_SHORT, connectionstyle=cs, fontsize=6)

    # Render Step 1 Boxes
    for pada in padas:
        px, py = positions[pada.pada_id]
        sub = f"({' + '.join(pada.segments[:4])})" if pada.segments else ""
        _box(ax, px, py, pada.word, sub_text=sub, color="#D6E4F0", border="#5B9BD5", width=1.6, height=0.6, fontsize=9.5)

    # Render Step 2 Boxes
    root_node_id = None
    for pn in padartha_nodes:
        px, py = positions[pn.node_id]
        if "व्यापार" in pn.role:
            root_node_id = pn.node_id  # Identify the root dynamic action node
        _box(ax, px, py, pn.label, sub_text=pn.role, color="#D5E8D4", border="#82B366", width=1.5, height=0.58, fontsize=9)

    # Render Step 3 Structural Node
    vx, vy = positions["vakyartha_node"]
    _box(ax, vx, vy, "वाक्यार्थ", sub_text="(सम्पूर्ण अर्थ)", color=VAKYA_COLOR, border=VAKYA_BORDER, width=2.0, height=0.6, fontsize=10)
    
    # Tie the root action meaning node straight to our whole semantic output box
    if root_node_id:
        rx, ry = positions[root_node_id]
        _curved_arrow(ax, rx, ry - 0.29, vx, vy + 0.3, color=MAROON_EDGE, label="", connectionstyle="arc3,rad=0.0")

    legend_elements = [
        mpatches.Patch(facecolor="#D6E4F0", edgecolor="#5B9BD5", label="Pada (word)"),
        mpatches.Patch(facecolor="#D5E8D4", edgecolor="#82B366", label="Padārtha (meaning)"),
        mpatches.Patch(facecolor=VAKYA_COLOR, edgecolor=VAKYA_BORDER, label="Vākya-ārtha (sentence meaning)"),
        mpatches.Patch(color=GRAY_EDGE, label="seg: (segmentation link)"),
        mpatches.Patch(color=MAROON_EDGE, label="प्रकारतानिरूपितविशेष्यता"),
    ]
    ax.legend(handles=legend_elements, loc="lower right", fontsize=8, framealpha=0.9)

    ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(-2.8, 2.9)
    plt.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    return buf