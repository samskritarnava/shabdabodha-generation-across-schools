"""
Sanskrit Shabdabodha Graph Generator
Ground truth verified: 9 nodes, 8 maroon edges for रामः वनम् गच्छति
"""
import io, json, re
from dataclasses import dataclass, field
from typing import Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import matplotlib.font_manager as fm

def _find_font():
    """Find best Devanagari font, preferring path-based loading for correct matra rendering."""
    import os
    # Mac system font paths that handle Devanagari matras correctly
    mac_paths = [
        "/System/Library/Fonts/Supplemental/NotoSansDevanagari-Regular.ttf",
        "/Library/Fonts/NotoSansDevanagari-Regular.ttf",
        "/System/Library/Fonts/Supplemental/Devanagari Sangam MN.ttc",
        "/System/Library/Fonts/Supplemental/Kohinoor Devanagari.ttc",
        "/Library/Fonts/Kohinoor Devanagari.ttc",
        "/System/Library/Assets/com_apple_MobileAsset_Font7/Kohinoor.ttc",
    ]
    for path in mac_paths:
        if os.path.exists(path):
            try:
                prop = fm.FontProperties(fname=path)
                return None, prop  # signal to use FontProperties directly
            except: pass

    # Fallback: search by name
    cands = ["Kohinoor Devanagari","Noto Sans Devanagari","Devanagari Sangam MN",
             "Nirmala UI","Mangal","Lohit Devanagari","FreeSerif"]
    avail = {f.name for f in fm.fontManager.ttflist}
    for c in cands:
        if c in avail: return c, None
    return "DejaVu Sans", None

_FONT_NAME, _FONT_PROP = _find_font()
FONT = _FONT_NAME or "DejaVu Sans"
if _FONT_NAME:
    matplotlib.rcParams["font.family"] = _FONT_NAME
matplotlib.rcParams["axes.unicode_minus"] = False

def _text(ax, x, y, s, **kwargs):
    """Wrapper that uses FontProperties if available for correct Devanagari rendering."""
    if _FONT_PROP is not None:
        kwargs.pop("fontfamily", None)
        ax.text(x, y, s, fontproperties=_FONT_PROP, **kwargs)
    else:
        if "fontfamily" not in kwargs:
            kwargs["fontfamily"] = FONT
        ax.text(x, y, s, **kwargs)

@dataclass
class PadaNode:
    pada_id: str
    word: str
    segments: list = field(default_factory=list)

@dataclass
class PadarthaNode:
    node_id: str
    label: str
    role: str        # display role (with parens)
    raw_role: str    # raw role for edge logic
    pada_id: str

@dataclass
class Edge:
    source: str
    target: str
    label: str
    color: str

PRAKARA  = "प्रकारतानिरूपितविशेष्यता-"
KARAKA   = {"कर्तृ","कर्म","अपादान","सम्प्रदान","करण","अधिकरण"}
PERSON   = {"प्रथमपुरुष","मध्यमपुरुष","उत्तमपुरुष"}
TENSE    = {"वर्तमानकाल","भूतकाल","भविष्यकाल"}
NUMBER   = {"एकवचन","द्विवचन","बहुवचन"}

PADA_C,PADA_B   = "#D6E4F0","#5B9BD5"
PN_C,PN_B       = "#D5E8D4","#82B366"
VAKYA_C,VAKYA_B = "#FFD7D7","#C0504D"
GRAY_E,MAR_E    = "#888888","#A0003B"

def _pk(p): return next((x[6:]  for x in p if x.startswith("प्रकृ-")),"")
def _ty(p): return next((x[13:] for x in p if x.startswith("प्रनि-त्यर्थ-")),"")
def _rl(p): return next((x[6:]  for x in p
                          if x.startswith("प्रनि-") and not x.startswith("प्रनि-त्यर्थ-")),"")

def parse_sb_words(sb_words_str: str):
    try:
        d = json.loads(sb_words_str)
        if isinstance(d,dict) and "sb_words" in d:
            sb_words_str = d["sb_words"]
    except: pass

    entries = [w.strip() for w in sb_words_str.replace("\\n","\n").split("\n") if w.strip()]

    padas: list[PadaNode]     = []
    pns:   list[PadarthaNode] = []
    edges: list[Edge]         = []
    ctr = [0]
    def nid():
        ctr[0]+=1; return f"pn_{ctr[0]}"

    # IDs we need for Pass 2 edges
    # Maps: raw_role → node_id, collected across ALL words
    global_role_nids: dict[str, list[str]] = {}  # role → [nid, ...]

    for w_idx, entry in enumerate(entries):
        pada_id = f"pada_{w_idx}"
        tokens  = re.findall(r'\(([^)]+)\)', entry)

        # Bucket tokens by type
        tyartha  = None   # (label, raw_role)
        karaka   = None   # (label, raw_role)
        vishesha = None
        vyapara  = None
        person   = None
        tense    = None
        number   = None

        for tok in tokens:
            parts = tok.split("_")
            pk=_pk(parts); ty=_ty(parts); rl=_rl(parts)
            label = ty if ty else pk
            if ty:                tyartha  = (label,"त्यर्थ")
            elif rl=="व्यापार":   vyapara  = (label,rl)
            elif rl in KARAKA:    karaka   = (label,rl)
            elif rl=="विशेषण":    vishesha = (label,rl)
            elif rl in PERSON:    person   = (label,rl)
            elif rl in TENSE:     tense    = (label,rl)
            elif rl in NUMBER:    number   = (label,rl)

        # Word display
        if tyartha:    wd = tyartha[0]
        elif vyapara:  wd = vyapara[0]
        else:          wd = f"word_{w_idx}"
        pada = PadaNode(pada_id=pada_id, word=wd)
        padas.append(pada)

        def make(label, raw_role, disp_role):
            n = nid()
            pn = PadarthaNode(node_id=n, label=label, role=disp_role,
                              raw_role=raw_role, pada_id=pada_id)
            pns.append(pn); pada.segments.append(label)
            edges.append(Edge(pada_id, n, f"seg: {label}", "gray"))
            global_role_nids.setdefault(raw_role,[]).append(n)
            return n

        if vyapara:
            # ── Verb word ─────────────────────────────────────────────────────
            # Node order: person | vyapara | kartrr(synthesised) | tense | number
            # The synthesised कर्तृ node uses the same label as person suffix (ति)
            # but role = कर्तृ
            if person:
                make(person[0], person[1], f"({person[1]})")
            if vyapara:
                make(vyapara[0], "व्यापार", "(व्यापार)")
            # Synthesised verb-kartṛ node (same label as person suffix)
            if person:
                n = nid()
                pn = PadarthaNode(node_id=n, label=person[0],
                                  role="(कर्तृ)", raw_role="__verb_kartrr__",
                                  pada_id=pada_id)
                pns.append(pn); pada.segments.append(person[0])
                edges.append(Edge(pada_id, n, f"seg: {person[0]}", "gray"))
                global_role_nids.setdefault("__verb_kartrr__",[]).append(n)
            if tense:
                make(tense[0], tense[1], f"({tense[1]})")
            if number:
                make(number[0], number[1], f"({number[1]})")

        elif karaka:
            # ── Noun word: karaka first, then tyartha ─────────────────────────
            make(karaka[0], karaka[1], f"({karaka[1]})")
            if tyartha:
                make(tyartha[0], "त्यर्थ", f"({tyartha[0]})")

        elif vishesha:
            # ── Adjective word ────────────────────────────────────────────────
            if tyartha:
                make(tyartha[0], "त्यर्थ", f"({tyartha[0]})")
            make(vishesha[0], "विशेषण", "(विशेषण)")

        else:
            for tok in tokens:
                parts=tok.split("_"); pk=_pk(parts); ty=_ty(parts); rl=_rl(parts)
                make(ty if ty else pk, rl, f"({rl})")

    # ── Pass 2: maroon edges ──────────────────────────────────────────────────
    def first(role): 
        lst = global_role_nids.get(role,[])
        return lst[0] if lst else None

    def add(s,t):
        if s and t and s!=t:
            edges.append(Edge(s,t,PRAKARA,"maroon"))

    nmap = {p.node_id:p for p in pns}

    # Collect per-word info
    for pada in padas:
        word_pns = [p for p in pns if p.pada_id==pada.pada_id]
        roles    = {p.raw_role:p.node_id for p in word_pns}

        ty_nid  = roles.get("त्यर्थ")
        vis_nid = roles.get("विशेषण")

        # Noun kartṛ
        kartrr_noun_nid = roles.get("कर्तृ")
        # Other noun kārakas
        other_karaka = {r:roles[r] for r in roles if r in KARAKA and r!="कर्तृ"}

        # Verb side nodes
        verb_kartrr_nid = first("__verb_kartrr__")
        vyapara_nid     = first("व्यापार")
        person_nid      = first("प्रथमपुरुष") or first("मध्यमपुरुष") or first("उत्तमपुरुष")
        tense_nid       = first("वर्तमानकाल") or first("भूतकाल") or first("भविष्यकाल")
        number_nid      = first("एकवचन") or first("द्विवचन") or first("बहुवचन")

        # Rule A: tyartha → karaka (within noun word)
        noun_karaka_nid = kartrr_noun_nid or (list(other_karaka.values())[0] if other_karaka else None)
        if ty_nid and noun_karaka_nid:
            add(ty_nid, noun_karaka_nid)

        # Rule B: noun kartṛ → verb kartṛ node
        if kartrr_noun_nid:
            add(kartrr_noun_nid, verb_kartrr_nid)

        # Rule C: other noun kārakas → vyāpāra
        for r,n in other_karaka.items():
            add(n, vyapara_nid)

        # Rule G: visheshan → verb kartṛ
        if vis_nid:
            add(vis_nid, verb_kartrr_nid)

    # Verb-internal edges (do once, not per noun word)
    verb_kartrr_nid = first("__verb_kartrr__")
    vyapara_nid     = first("व्यापार")
    person_nid      = (first("प्रथमपुरुष") or first("मध्यमपुरुष") or first("उत्तमपुरुष"))
    tense_nid       = (first("वर्तमानकाल") or first("भूतकाल") or first("भविष्यकाल"))
    number_nid      = (first("एकवचन") or first("द्विवचन") or first("बहुवचन"))

    # Rule D: person → verb kartṛ
    add(person_nid, verb_kartrr_nid)
    # Rule E: tense → vyāpāra
    add(tense_nid, vyapara_nid)
    # Rule F: number → verb kartṛ
    add(number_nid, verb_kartrr_nid)
    # Rule H: verb kartṛ → vyāpāra
    add(verb_kartrr_nid, vyapara_nid)

    return padas, pns, edges

# ── Layout ─────────────────────────────────────────────────────────────────────
def compute_layout(padas, pns):
    pos = {}
    NODE_GAP = 2.4
    for i,pn in enumerate(pns):
        pos[pn.node_id] = (i*NODE_GAP, -1.8)
    groups = {p.pada_id:[] for p in padas}
    for pn in pns: groups[pn.pada_id].append(pn)
    for pada in padas:
        grp = groups[pada.pada_id]
        xs  = [pos[p.node_id][0] for p in grp] if grp else [0.0]
        pos[pada.pada_id] = ((min(xs)+max(xs))/2, 4.2)
    all_x = [pos[pn.node_id][0] for pn in pns] or [0]
    pos["vakyartha_node"] = ((min(all_x)+max(all_x))/2, -4.0)
    return pos

# ── Drawing ────────────────────────────────────────────────────────────────────
def _box(ax,x,y,text,sub="",fc=PN_C,ec=PN_B,w=1.7,h=0.62,fs=9):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle="round,pad=0.05",
                 linewidth=1.2,edgecolor=ec,facecolor=fc,zorder=3))
    _text(ax,x,y+0.05,text,ha="center",va="center",fontsize=fs,zorder=4)
    if sub:
        _text(ax,x,y-0.19,sub,ha="center",va="center",fontsize=fs-1.5,color="#444",zorder=4)

def _arr(ax,x1,y1,x2,y2,color,label="",cs="arc3,rad=0.0",fs=6.0,zo=2):
    ax.annotate("",xy=(x2,y2),xytext=(x1,y1),
                arrowprops=dict(arrowstyle="-|>",color=color,lw=1.1,
                                connectionstyle=cs),zorder=zo)
    if label:
        import re as _re
        # Extract rad value from connectionstyle to find arc peak
        rad_m = _re.search(r"rad=([\-\d\.]+)", cs)
        rad_val = float(rad_m.group(1)) if rad_m else 0.0
        mx, my = (x1+x2)/2, (y1+y2)/2
        dx, dy = x2-x1, y2-y1
        lg = max((dx**2+dy**2)**.5, 0.001)
        # Arc peak is offset perpendicular to the line by rad_val * dist/2
        # For arc3: peak is at midpoint offset by rad * half_chord perpendicular
        perp_x = -dy/lg
        perp_y =  dx/lg
        peak_offset = abs(rad_val) * lg * 0.5
        # Label at peak — shift further up for readability
        lx = mx + perp_x * (peak_offset + 0.25)
        ly = my + perp_y * (peak_offset + 0.25)
        # Clamp label within Step 2 band
        ly = max(-2.2, min(ly, 3.3))
        _text(ax, lx, ly, label, fontsize=fs, color=color,
                ha="center", va="center", zorder=zo+1,
                bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="#dddddd", alpha=1.0))

def generate_plot_buffer(padas, pns, edges, title):
    pos  = compute_layout(padas, pns)
    fw   = max(16,len(pns)*2.4)
    fig,ax = plt.subplots(figsize=(fw,11))
    ax.set_aspect("equal"); ax.axis("off")
    all_x = [v[0] for v in pos.values()]
    xmin,xmax = min(all_x)-1.8,max(all_x)+1.8

    def band(y0,h,fc,lbl,lc):
        ax.add_patch(plt.Rectangle((xmin,y0),xmax-xmin,h,facecolor=fc,zorder=0,
                     linewidth=0.8,linestyle="--",edgecolor="#AAAAAA"))
        _text(ax,xmin+0.15,y0+h-0.1,lbl,fontsize=9,color=lc,va="top",fontweight="bold")

    band(3.7,1.3,"#EBF2FA","Step 1 — Pada level (words / segmentations)","#1F4E79")
    band(-2.4,5.8,"#EBF7EE","Step 2 — Padārtha level (denoted meanings)","#1E8449")
    band(-4.8,2.1,"#FDE8E8","Step 3 — Vākya-ārtha links (प्रकारतानिरूपितविशेष्यता)","#8B0000")

    # Gray seg arrows
    for e in [e for e in edges if e.color=="gray"]:
        x1,y1=pos.get(e.source,(0,0)); x2,y2=pos.get(e.target,(0,0))
        _arr(ax,x1,y1-0.33,x2,y2+0.35,GRAY_E,e.label,f"arc3,rad={(x2-x1)*0.03:.3f}",5.5)

    # Maroon semantic arrows
    seen:dict[tuple,int]={}
    for e in [e for e in edges if e.color=="maroon"]:
        x1,y1=pos.get(e.source,(0,0)); x2,y2=pos.get(e.target,(0,0))
        dist=abs(x2-x1)
        key=(min(e.source,e.target),max(e.source,e.target))
        seen[key]=seen.get(key,0)+1
        base=max(1.0,0.35+dist*0.010)
        rad=min(base+(seen[key]-1)*0.30, 2.2)
        sign=1 if x1>x2 else -1
        _arr(ax,x1,y1,x2,y2,MAR_E,PRAKARA,f"arc3,rad={sign*rad:.3f}",5.5,zo=6)

    # Step 1 boxes
    for pada in padas:
        px,py=pos[pada.pada_id]
        sub=f"({' + '.join(pada.segments[:4])})" if pada.segments else ""
        _box(ax,px,py,pada.word,sub,PADA_C,PADA_B,1.8,0.65,9.5)

    # Step 2 boxes
    vyapara_nid=None
    for pn in pns:
        px,py=pos[pn.node_id]
        if pn.raw_role=="व्यापार": vyapara_nid=pn.node_id
        _box(ax,px,py,pn.label,pn.role,PN_C,PN_B,1.9,0.70,10)

    # Step 3
    vx,vy=pos["vakyartha_node"]
    _box(ax,vx,vy,"वाक्यार्थ","(सम्पूर्ण अर्थ)",VAKYA_C,VAKYA_B,2.2,0.65,10)
    if vyapara_nid:
        rx,ry=pos[vyapara_nid]
        _arr(ax,rx,ry-0.35,vx,vy+0.33,MAR_E,"","arc3,rad=0.15",zo=6)

    ax.legend(handles=[
        mpatches.Patch(facecolor=PADA_C,edgecolor=PADA_B,label="Pada (word)"),
        mpatches.Patch(facecolor=PN_C,  edgecolor=PN_B,  label="Padārtha (meaning)"),
        mpatches.Patch(facecolor=VAKYA_C,edgecolor=VAKYA_B,label="Vākya-ārtha (sentence meaning)"),
        mpatches.Patch(color=GRAY_E,label="seg: (segmentation link)"),
        mpatches.Patch(color=MAR_E, label="प्रकारतानिरूपितविशेष्यता"),
    ],loc="lower right",fontsize=8,framealpha=0.9)

    ax.set_title(title,fontsize=13,fontweight="bold",pad=14)
    ax.set_xlim(xmin,xmax); ax.set_ylim(-5.0,5.5)
    plt.tight_layout()
    buf=io.BytesIO()
    fig.savefig(buf,format="png",dpi=150,bbox_inches="tight",facecolor="white")
    plt.close(fig); buf.seek(0)
    return buf