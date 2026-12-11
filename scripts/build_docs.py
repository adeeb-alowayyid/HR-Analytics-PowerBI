"""Builds docs: model diagram (Graphviz), DAX measure catalogue, data dictionary."""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from build_model import TABLES, MEASURES, RELS, DATE_COLS
ROOT = os.path.join(os.path.dirname(__file__), "..")
DOCS = os.path.join(ROOT, "docs")

facts = {"Payroll", "Overtime", "Absence", "Training", "Performance"}
def node(name, cols, fill):
    rows = "".join(f'<tr><td align="left"><font point-size="10" color="#334155">{c}</font></td></tr>' for c in cols[:9])
    more = f'<tr><td align="left"><font point-size="9" color="#94A3B8">+{len(cols)-9} more</font></td></tr>' if len(cols) > 9 else ""
    return (f'"{name}" [label=<<table border="0" cellborder="0" cellspacing="0" cellpadding="3" bgcolor="white">'
            f'<tr><td bgcolor="{fill}"><font color="white" point-size="12"><b>{name}</b></font></td></tr>{rows}{more}</table>>];')
dot = ['digraph G { graph [rankdir=LR, bgcolor="#F8FAFC", pad=0.4, nodesep=0.35, ranksep=1.1, fontname="Helvetica"];',
       'node [shape=box, style="rounded", color="#CBD5E1", fontname="Helvetica", margin=0];',
       'edge [color="#64748B", arrowsize=0.7, fontname="Helvetica", fontsize=9];']
for t, sp in TABLES.items():
    cols = [c for c, _, x in sp["cols"] if not x.get("added")]
    dot.append(node(t, cols, "#E11D48" if t in facts else ("#0F4C5C" if t == "Employees" else "#0F766E")))
dot.append(node("Date", [c for c, _, _ in DATE_COLS], "#2563EB"))
dot.append(node("_Measures", [f"{len(MEASURES)} DAX measures", "6 display folders"], "#7C3AED"))
for ft, fc, tt, tc in RELS:
    dot.append(f'"{tt}" -> "{ft}" [headlabel="*", taillabel="1", label="{fc}"];')
dot.append("}")
os.makedirs(DOCS, exist_ok=True)
subprocess.run(["dot", "-Tpng", "-Gdpi=130", "-o", f"{DOCS}/model-diagram.png"], input="\n".join(dot).encode(), check=True)

# DAX catalogue
out = ["# DAX Measures Catalogue", "", f"All **{len(MEASURES)}** measures live in the `_Measures` table, organised in display folders.", ""]
folder = None
for f, name, fmt, desc, dax in MEASURES:
    if f != folder:
        out += [f"## {f}", ""]; folder = f
    out += [f"### {name}", f"{desc}  ", f"Format: `{fmt}`", "", "```dax", f"{name} =", dax.strip("\n"), "```", ""]
open(f"{DOCS}/dax-measures.md", "w").write("\n".join(out))

# Data dictionary
out = ["# Data Dictionary", "", "Source files live in `/data` (CSV, UTF-8). All data is synthetic.", ""]
for t, sp in TABLES.items():
    out += [f"## {t}  (`{sp['file']}`)", sp["desc"], "", "| Column | Type |", "|---|---|"]
    out += [f"| {c} | {ty}{' (added in Power Query)' if x.get('added') else ''} |" for c, ty, x in sp["cols"]]
    out.append("")
out += ["## Date (generated in Power Query)", "| Column | Type |", "|---|---|"] + [f"| {c} | {ty} |" for c, ty, _ in DATE_COLS]
open(f"{DOCS}/data-dictionary.md", "w").write("\n".join(out) + "\n")
print("docs built")
