"""Generates the PBIR report (HRAnalytics.Report) on top of the branded page artwork."""
import os, json, hashlib, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from design import *

ROOT = os.path.join(os.path.dirname(__file__), "..")
RP = os.path.join(ROOT, "HRAnalytics.Report")
ASSETS = os.path.join(os.path.dirname(__file__), "assets")
SCH = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
M = "_Measures"

def hid(*p): return hashlib.md5("|".join(map(str, p)).encode()).hexdigest()[:20]
def lit(v): return {"expr": {"Literal": {"Value": v}}}
def s(v): return lit("'" + v.replace("'", "''") + "'")
def b(v): return lit("true" if v else "false")
def d(v): return lit(f"{v}D")
def color(h): return {"solid": {"color": lit("'" + h + "'")}}
def col(t, c): return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}
def mea(m): return {"Measure": {"Expression": {"SourceRef": {"Entity": M}}, "Property": m}}
def proj(f, name=None):
    k = "Column" if "Column" in f else "Measure"
    x = {"field": f, "queryRef": f"{f[k]['Expression']['SourceRef']['Entity']}.{f[k]['Property']}"}
    if name: x["displayName"] = name
    return x
def P(*items): return {"projections": [proj(*i) if isinstance(i, tuple) else proj(i) for i in items]}

CLEAN = {"background": [{"properties": {"show": b(False)}}], "border": [{"properties": {"show": b(False)}}],
         "dropShadow": [{"properties": {"show": b(False)}}], "title": [{"properties": {"show": b(False)}}]}

def container(page, idx, vtype, box, query=None, objects=None, sort=None, vco=None, sync=None, hidden_header=False):
    x, y, w, h = (round(v, 2) for v in box)
    name = hid(page, idx, vtype)
    v = {"visualType": vtype}
    if query is not None:
        v["query"] = {"queryState": query}
        if sort:
            v["query"]["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}], "isDefaultSort": True}
    if objects: v["objects"] = objects
    vc = dict(CLEAN); vc.update(vco or {})
    if hidden_header: vc["visualHeader"] = [{"properties": {"show": b(False)}}]
    v["visualContainerObjects"] = vc
    if sync: v["syncGroup"] = {"groupName": sync, "fieldChanges": True, "filterChanges": True}
    v["drillFilterOtherVisuals"] = True
    return name, {"$schema": f"{SCH}/visualContainer/2.0.0/schema.json", "name": name,
                  "position": {"x": x, "y": y, "z": idx * 1000, "height": h, "width": w, "tabOrder": idx * 1000},
                  "visual": v}

def sort_of(spec):
    srt = spec.get("sort")
    if not srt: return None
    if srt[0] == "col": return (col(srt[1], srt[2]), srt[3])
    return (mea(srt[1]), srt[2])

def chart_visual(spec, box):
    x, y, w, h = box
    inner = (x + 8, y + PANEL_HEAD, w - 16, h - PANEL_HEAD - 8)
    t = spec["type"]
    if t in ("pivotTable", "tableEx"):
        vals = [(col(*c[:2]), c[2]) for c in spec.get("values_cols", [])] + [(mea(m), lbl) for m, lbl in spec["values"]]
        q = {"Values": P(*vals)}
        if t == "pivotTable": q["Rows"] = P(col(*spec["rows"]))
        objs = {"grid": [{"properties": {"gridHorizontalColor": color("#EEE8DC"), "rowPadding": d(5)}}],
                "columnHeaders": [{"properties": {"fontColor": color("#FFFFFF"), "backColor": color(BRAND["navy"]), "fontSize": d(9)}}],
                "values": [{"properties": {"fontSize": d(9), "backColorSecondary": color("#FAF7F1")}}]}
        return t, inner, q, objs, sort_of(spec)
    q = {"Category": P(col(*spec["cat"])), "Y": P(*[mea(m) for m in spec["ys"]])}
    if spec.get("series"): q["Series"] = P(col(*spec["series"]))
    objs = {}
    if t != "lineChart" and spec["cat"][0] != "Date":
        objs["labels"] = [{"properties": {"show": b(True), "fontSize": d(8), "color": color(BRAND["muted"])}}]
    if t == "donutChart":
        objs["labels"] = [{"properties": {"show": b(True), "labelStyle": s("Category, percent of total"), "fontSize": d(9)}}]
        objs["legend"] = [{"properties": {"show": b(False)}}]
    if t == "lineChart":
        objs["lineStyles"] = [{"properties": {"strokeWidth": d(3), "showMarker": b(False)}}]
    return t, inner, q, objs or None, sort_of(spec)

def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)

def build():
    bg_dir = os.path.join(RP, "StaticResources", "RegisteredResources")
    keep = {f: open(os.path.join(bg_dir, f), "rb").read() for f in os.listdir(bg_dir) if f.startswith("bg_")} if os.path.isdir(bg_dir) else {}
    if not keep: sys.exit("Run render_backgrounds.py first")
    shutil.rmtree(RP)
    for f, data in keep.items():
        os.makedirs(bg_dir, exist_ok=True); open(os.path.join(bg_dir, f), "wb").write(data)
    write(f"{RP}/definition.pbir", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/1.0.0/schema.json",
                                    "version": "4.0", "datasetReference": {"byPath": {"path": "../HRAnalytics.SemanticModel"}}})
    write(f"{RP}/.platform", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                              "metadata": {"type": "Report", "displayName": "HRAnalytics"},
                              "config": {"version": "2.0", "logicalId": "3d8f2a91-5b6c-4e7d-8f90-1a2b3c4d5e6f"}})
    os.makedirs(f"{RP}/StaticResources/SharedResources/BaseThemes", exist_ok=True)
    shutil.copy(f"{ASSETS}/CY24SU10.json", f"{RP}/StaticResources/SharedResources/BaseThemes/CY24SU10.json")
    write(f"{bg_dir}/NajdHR_Theme.json", json.load(open(f"{ASSETS}/NajdHR_Theme.json")))
    write(f"{RP}/definition/version.json", {"$schema": f"{SCH}/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    images = sorted(keep)
    write(f"{RP}/definition/report.json", {
        "$schema": f"{SCH}/report/1.3.0/schema.json",
        "themeCollection": {"baseTheme": {"name": "CY24SU10", "reportVersionAtImport": "5.61", "type": "SharedResources"},
                            "customTheme": {"name": "NajdHR_Theme.json", "reportVersionAtImport": "5.61", "type": "RegisteredResources"}},
        "layoutOptimization": "None",
        "objects": {"outspacePane": [{"properties": {"expanded": b(False), "visible": b(True)}}]},
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources",
             "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": "NajdHR_Theme.json", "path": "NajdHR_Theme.json", "type": "CustomTheme"}] +
                      [{"name": f, "path": f, "type": "Image"} for f in images]}],
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized",
                     "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True,
                     "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}})
    page_names = [hid("page", i) for i in range(len(PAGES))]
    nvis = 0
    for pi, page in enumerate(PAGES):
        pname = page_names[pi]; base = f"{RP}/definition/pages/{pname}"
        bg = f"bg_{pi + 1}_{page['key']}.png"
        write(f"{base}/page.json", {
            "$schema": f"{SCH}/page/1.4.0/schema.json", "name": pname, "displayName": page["title"],
            "displayOption": "FitToPage", "height": H, "width": W,
            "objects": {
                "background": [{"properties": {
                    "image": {"image": {"name": s(bg), "url": {"expr": {"ResourcePackageItem": {
                        "PackageName": "RegisteredResources", "PackageType": 1, "ItemName": bg}}}, "scaling": s("Fit")}},
                    "transparency": d(0)}}],
                "outspace": [{"properties": {"color": color(BRAND["navy2"]), "transparency": d(0)}}]}})
        items = []
        # navigation buttons over the sidebar icons
        for i, box in enumerate(nav_boxes()):
            if i == pi: continue
            items.append(("actionButton", box, None, {"icon": [{"properties": {"shapeType": s("blank")}}],
                          "fill": [{"properties": {"show": b(False)}}], "outline": [{"properties": {"show": b(False)}}]},
                          None, {"visualLink": [{"properties": {"show": b(True), "type": s("PageNavigation"),
                                                                "navigationSection": s(page_names[i]),
                                                                "tooltip": s("Go to " + PAGES[i]["title"])}}]}, None, True))
        # slicers inside the designed boxes
        for (x, y, w, h), (label, _ic, t, c) in zip(slicer_boxes(), SLICERS):
            objs = {"data": [{"properties": {"mode": s("Dropdown")}}], "header": [{"properties": {"show": b(False)}}],
                    "items": [{"properties": {"fontColor": color(BRAND["ink"]), "textSize": d(9)}}]}
            items.append(("slicer", (x + 6, y + 21, w - 12, h - 23), {"Values": P(col(t, c))}, objs, None, None, "sync_" + label, True))
        # KPI cards
        for (x, y, w, h), (m, label, _ic, tone) in zip(kpi_boxes(), page["kpis"]):
            objs = {"labels": [{"properties": {"fontSize": d(20), "color": color(BRAND["navy"]), "fontFamily": s("Segoe UI Semibold")}}],
                    "categoryLabels": [{"properties": {"show": b(True), "fontSize": d(9), "color": color(BRAND["muted"])}}]}
            items.append(("card", (x + 58, y + 6, w - 64, h - 12), {"Values": P((mea(m), label))}, objs, None, None, None, True))
        # charts
        for row, boxes in (("row1", row_boxes(ROW1)), ("row2", row_boxes(ROW2))):
            for spec, box in zip(page[row], boxes):
                t, inner, q, objs, srt = chart_visual(spec, box)
                items.append((t, inner, q, objs, srt, None, None, False))
        for idx, (vtype, box, q, objs, srt, vco, sync, hh) in enumerate(items):
            name, obj = container(pname, idx, vtype, box, q, objs, srt, vco, sync, hh)
            write(f"{base}/visuals/{name}/visual.json", obj); nvis += 1
    write(f"{RP}/definition/pages/pages.json", {"$schema": f"{SCH}/pagesMetadata/1.0.0/schema.json",
                                                "pageOrder": page_names, "activePageName": page_names[0]})
    print(f"Report written: {len(PAGES)} pages, {nvis} visuals, {len(images)} background images")

if __name__ == "__main__":
    build()
