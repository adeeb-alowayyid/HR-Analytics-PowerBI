"""
Shared design system for the HR Analytics report.
Both render_backgrounds.py (page artwork) and build_report.py (visuals)
read this file, so every visual lands exactly on its designed panel.

Brand: "Najd Industrial Group" (fictional) - deep Najdi teal, desert-sand gold,
and a Sadu-weave triangle band as the signature motif.
"""

W, H = 1280, 720

BRAND = {
    "navy": "#0B3B45",      # sidebar / headings
    "navy2": "#072A31",
    "teal": "#0F766E",      # primary data colour
    "teal_l": "#E6F2F0",
    "gold": "#C8963E",      # accent (Najd sand)
    "gold_l": "#F7EEDC",
    "sadu_red": "#9B2C2C",  # Sadu weave red
    "canvas": "#F4F1EA",    # warm off-white
    "panel": "#FFFFFF",
    "ink": "#1F2A30",
    "muted": "#6B7780",
    "line": "#E6E0D4",
}
DATA_COLORS = ["#0F766E", "#C8963E", "#0B3B45", "#9B2C2C", "#2A9D8F", "#E9C46A", "#64748B", "#B45309"]

# ---------------- layout ----------------
SIDEBAR_W = 76
X0, X1 = 92, 1264                       # content area
CONTENT_W = X1 - X0
HEADER_Y, HEADER_H = 14, 52
SLICER = dict(x0=640, y=16, w=148, h=48, gap=8)   # 4 slicer boxes on the right of the header
KPI = dict(y=82, h=84, gap=10, n=6)
ROW1 = dict(y=178, h=262, n=2, gap=12)
ROW2 = dict(y=452, h=256, n=3, gap=12)
PANEL_HEAD = 38                          # space reserved for the panel title in the artwork
NAV = dict(y0=92, step=72, size=60)

def kpi_boxes():
    n, g = KPI["n"], KPI["gap"]
    w = (CONTENT_W - g * (n - 1)) / n
    return [(X0 + i * (w + g), KPI["y"], w, KPI["h"]) for i in range(n)]

def row_boxes(row):
    n, g = row["n"], row["gap"]
    w = (CONTENT_W - g * (n - 1)) / n
    return [(X0 + i * (w + g), row["y"], w, row["h"]) for i in range(n)]

def slicer_boxes():
    s = SLICER
    return [(s["x0"] + i * (s["w"] + s["gap"]), s["y"], s["w"], s["h"]) for i in range(4)]

def nav_boxes():
    return [((SIDEBAR_W - NAV["size"]) / 2, NAV["y0"] + i * NAV["step"], NAV["size"], NAV["size"]) for i in range(5)]

SLICERS = [  # (label, icon, table, column)
    ("YEAR", "calendar", "Date", "Year"),
    ("DEPARTMENT", "building-2", "Departments", "Department"),
    ("SITE", "map-pin", "Locations", "Site"),
    ("NATIONALITY", "globe", "Employees", "NationalityGroup"),
]

# KPI tile palettes: (icon colour, circle tint)
TONES = {
    "teal": ("#0F766E", "#E3F1EF"), "gold": ("#B7832F", "#F7EEDC"), "red": ("#9B2C2C", "#F6E5E3"),
    "navy": ("#0B3B45", "#E2EAEC"), "green": ("#2F7D4F", "#E4F2E9"), "slate": ("#475569", "#E9EDF2"),
}

# --------------- page specs ---------------
# visual spec: dict(type, cat=(table,col), ys=[measures], series=(table,col), rows=(table,col),
#                   values=[(kind, table_or_measure, col_or_label, display)], sort=("col"/"measure", ..., dir))
PAGES = [
  dict(key="overview", nav="Overview", nav_icon="layout-dashboard", title="Executive Overview",
       subtitle="Workforce health at a glance",
       kpis=[("Headcount", "Headcount", "users", "teal"), ("New Hires", "New Hires", "user-plus", "green"),
             ("Terminations", "Terminations", "user-minus", "red"), ("Turnover Rate %", "Turnover Rate", "repeat", "gold"),
             ("Saudization %", "Saudization", "flag", "teal"), ("Absence Rate %", "Absence Rate", "calendar-x", "navy")],
       row1=[dict(title="Headcount trend (month end)", icon="chart-spline", type="lineChart", cat=("Date", "Year Month"),
                  ys=["Headcount"], sort=("col", "Date", "Year Month", "Ascending")),
             dict(title="New hires vs terminations by quarter", icon="chart-column", type="clusteredColumnChart",
                  cat=("Date", "Year Quarter"), ys=["New Hires", "Terminations"], sort=("col", "Date", "Year Quarter", "Ascending"))],
       row2=[dict(title="Headcount by department", icon="chart-bar", type="clusteredBarChart", cat=("Departments", "Department"),
                  ys=["Headcount"], sort=("measure", "Headcount", "Descending")),
             dict(title="Nationality mix", icon="chart-pie", type="donutChart", cat=("Employees", "NationalityGroup"), ys=["Headcount"]),
             dict(title="Site scorecard", icon="table", type="pivotTable", rows=("Locations", "Site"),
                  values=[("Headcount", "HC"), ("Saudization %", "Saudi %"), ("Turnover Rate %", "Turnover")],
                  sort=("measure", "Headcount", "Descending"))]),
  dict(key="workforce", nav="Workforce", nav_icon="users-round", title="Workforce & Saudization",
       subtitle="Demographics, diversity and Nitaqat compliance",
       kpis=[("Headcount", "Headcount", "users", "teal"), ("Saudi Headcount", "Saudi Employees", "badge-check", "green"),
             ("Saudization %", "Saudization", "flag", "teal"), ("Female %", "Female Share", "venus", "red"),
             ("Avg Age", "Average Age", "cake", "gold"), ("Avg Tenure (Yrs)", "Avg Tenure (Yrs)", "hourglass", "navy")],
       row1=[dict(title="Saudization % vs 45% target", icon="chart-spline", type="lineChart", cat=("Date", "Year Month"),
                  ys=["Saudization %", "Saudization Target %"], sort=("col", "Date", "Year Month", "Ascending")),
             dict(title="Headcount by department & nationality", icon="chart-bar", type="barChart", cat=("Departments", "Department"),
                  ys=["Headcount"], series=("Employees", "NationalityGroup"), sort=("measure", "Headcount", "Descending"))],
       row2=[dict(title="Age profile", icon="chart-column", type="clusteredColumnChart", cat=("Employees", "AgeBand"),
                  ys=["Headcount"], sort=("col", "Employees", "AgeBand", "Ascending")),
             dict(title="Headcount by job level", icon="chart-bar", type="clusteredBarChart", cat=("Job Levels", "JobLevel"),
                  ys=["Headcount"], sort=("col", "Job Levels", "JobLevel", "Ascending")),
             dict(title="Gender split", icon="chart-pie", type="donutChart", cat=("Employees", "Gender"), ys=["Headcount"])]),
  dict(key="attrition", nav="Attrition", nav_icon="log-out", title="Attrition & Retention",
       subtitle="Who is leaving, why, and how early",
       kpis=[("Terminations", "Terminations", "user-minus", "red"), ("Turnover Rate %", "Turnover Rate", "repeat", "gold"),
             ("Voluntary Turnover %", "Voluntary Turnover", "log-out", "navy"), ("Regretted Leavers", "Regretted Leavers", "heart-crack", "red"),
             ("Early Attrition %", "Exits in 1st Year", "timer", "gold"), ("Net Headcount Change", "Net Change", "trending-up", "green")],
       row1=[dict(title="Annualized turnover % by quarter", icon="chart-spline", type="lineChart", cat=("Date", "Year Quarter"),
                  ys=["Annualized Turnover %"], sort=("col", "Date", "Year Quarter", "Ascending")),
             dict(title="Exit reasons", icon="chart-bar", type="clusteredBarChart", cat=("Employees", "ExitReason"),
                  ys=["Terminations"], sort=("measure", "Terminations", "Descending"))],
       row2=[dict(title="Turnover rate by department", icon="chart-bar", type="clusteredBarChart", cat=("Departments", "Department"),
                  ys=["Turnover Rate %"], sort=("measure", "Turnover Rate %", "Descending")),
             dict(title="Exits by tenure band", icon="chart-column", type="clusteredColumnChart", cat=("Employees", "TenureBand"),
                  ys=["Voluntary Terminations", "Involuntary Terminations"], sort=("col", "Employees", "TenureBand", "Ascending")),
             dict(title="Attrition by job level", icon="table", type="pivotTable", rows=("Job Levels", "JobLevel"),
                  values=[("Terminations", "Exits"), ("Turnover Rate %", "Turnover"), ("Regretted Leavers", "Regretted")],
                  sort=("col", "Job Levels", "JobLevel", "Ascending"))]),
  dict(key="absence", nav="Absence & OT", nav_icon="clock-alert", title="Absence & Overtime",
       subtitle="Unplanned absence and overtime cost control",
       kpis=[("Unplanned Absence Days", "Unplanned Absence Days", "calendar-x", "red"), ("Absence Rate %", "Absence Rate", "stethoscope", "navy"),
             ("Absence Days per Employee", "Days per Employee", "user-check", "gold"), ("OT Hours", "Overtime Hours", "clock", "teal"),
             ("OT Cost", "Overtime Cost (SAR)", "banknote", "green"), ("OT % of Payroll", "OT % of Payroll", "percent", "gold")],
       row1=[dict(title="Absence rate % by month", icon="chart-spline", type="lineChart", cat=("Date", "Year Month"),
                  ys=["Absence Rate %"], sort=("col", "Date", "Year Month", "Ascending")),
             dict(title="Overtime cost (SAR) by month", icon="chart-column", type="clusteredColumnChart", cat=("Date", "Year Month"),
                  ys=["OT Cost"], sort=("col", "Date", "Year Month", "Ascending"))],
       row2=[dict(title="Leave days by type", icon="chart-bar", type="clusteredBarChart", cat=("Absence", "AbsenceType"),
                  ys=["Total Leave Days"], sort=("measure", "Total Leave Days", "Descending")),
             dict(title="OT hours per employee by department", icon="chart-bar", type="clusteredBarChart",
                  cat=("Departments", "Department"), ys=["OT Hours per Employee"], sort=("measure", "OT Hours per Employee", "Descending")),
             dict(title="Site cost & absence", icon="table", type="pivotTable", rows=("Locations", "Site"),
                  values=[("Absence Rate %", "Absence %"), ("OT Cost", "OT Cost"), ("OT % of Payroll", "OT % Pay")],
                  sort=("measure", "OT Cost", "Descending"))]),
  dict(key="training", nav="Training", nav_icon="graduation-cap", title="Training & Performance",
       subtitle="Capability building, HRDF and performance distribution",
       kpis=[("Training Hours", "Training Hours", "book-open", "teal"), ("Training Hours per Employee", "Hours per Employee", "graduation-cap", "navy"),
             ("Training Cost", "Training Cost (SAR)", "wallet", "gold"), ("HRDF Eligible Cost", "HRDF-Eligible Spend", "hand-coins", "green"),
             ("Completion Rate %", "Completion Rate", "badge-check", "teal"), ("Avg Rating", "Avg Performance Rating", "star", "gold")],
       row1=[dict(title="Training hours by course category", icon="chart-bar", type="clusteredBarChart", cat=("Courses", "Category"),
                  ys=["Training Hours"], sort=("measure", "Training Hours", "Descending")),
             dict(title="Training cost vs HRDF-eligible spend (SAR)", icon="chart-column", type="clusteredColumnChart",
                  cat=("Date", "Year Quarter"), ys=["Training Cost", "HRDF Eligible Cost"], sort=("col", "Date", "Year Quarter", "Ascending"))],
       row2=[dict(title="Rating distribution", icon="chart-column", type="clusteredColumnChart", cat=("Performance", "RatingLabel"),
                  ys=["Reviews"], sort=("col", "Performance", "RatingLabel", "Ascending")),
             dict(title="High performers % by department", icon="award", type="clusteredBarChart", cat=("Departments", "Department"),
                  ys=["High Performers %"], sort=("measure", "High Performers %", "Descending")),
             dict(title="Top courses by spend", icon="table", type="tableEx",
                  values_cols=[("Courses", "CourseName", "Course")], values=[("Employees Trained", "Trained"), ("Training Cost", "Cost (SAR)")],
                  sort=("measure", "Training Cost", "Descending"))]),
]
