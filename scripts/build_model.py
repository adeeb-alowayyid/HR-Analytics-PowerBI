"""Generates the TMDL semantic model (HRAnalytics.SemanticModel)."""
import os, uuid, json, textwrap, shutil

ROOT = os.path.join(os.path.dirname(__file__), "..")
SM = os.path.join(ROOT, "HRAnalytics.SemanticModel")
DEF = os.path.join(SM, "definition")
NS = uuid.UUID("6f1c3e1a-8b7d-4c55-9a8e-2d1f0b3c4a5e")
tag = lambda s: str(uuid.uuid5(NS, s))
T = "\t"

def ind(text, n):
    return "\n".join((T * n + l) if l.strip() else "" for l in textwrap.dedent(text).strip("\n").split("\n"))

# ---------- column specs: (name, mtype, tmdl_type, extra dict) ----------
MT = {"text": ("type text", "string"), "int": ("Int64.Type", "int64"), "num": ("type number", "double"),
      "date": ("type date", "dateTime"), "bool": ("type logical", "boolean")}

TABLES = {
 "Employees": dict(file="employees.csv", desc="Employee master (one row per employee, incl. leavers).", cols=[
    ("EmployeeID", "text", {}), ("FullName", "text", {}), ("Gender", "text", {}), ("Nationality", "text", {}),
    ("NationalityGroup", "text", {}), ("BirthDate", "date", {}), ("Age", "int", {}), ("AgeBand", "text", {"sortBy": "AgeBandOrder"}),
    ("HireDate", "date", {}), ("TerminationDate", "date", {}), ("Status", "text", {}), ("ExitType", "text", {}),
    ("ExitReason", "text", {}), ("TenureYears", "num", {}), ("TenureBand", "text", {"sortBy": "TenureBandOrder"}),
    ("DepartmentID", "text", {"hidden": 1}), ("LocationID", "text", {"hidden": 1}), ("Grade", "text", {}),
    ("JobTitle", "text", {}), ("Education", "text", {}), ("EmploymentType", "text", {}),
    ("BasicSalary", "num", {"fmt": "#,0"}), ("HousingAllowance", "num", {"fmt": "#,0"}), ("TransportAllowance", "num", {"fmt": "#,0"}),
    ("LastRating", "int", {}), ("AgeBandOrder", "int", {"hidden": 1, "added": 1}), ("TenureBandOrder", "int", {"hidden": 1, "added": 1})],
    nulls=["TerminationDate", "ExitType", "ExitReason", "LastRating"],
    extra_steps='''
        AgeOrder = Table.AddColumn(Typed, "AgeBandOrder", each List.PositionOf({"< 25", "25-34", "35-44", "45-54", "55+"}, [AgeBand]), Int64.Type),
        TenureOrder = Table.AddColumn(AgeOrder, "TenureBandOrder", each List.PositionOf({"< 1 yr", "1-3 yrs", "3-5 yrs", "5-10 yrs", "10+ yrs"}, [TenureBand]), Int64.Type)''',
    last="TenureOrder"),
 "Departments": dict(file="departments.csv", desc="Department dimension.", cols=[
    ("DepartmentID", "text", {"hidden": 1}), ("Department", "text", {}), ("Division", "text", {})]),
 "Locations": dict(file="locations.csv", desc="Work locations / sites.", cols=[
    ("LocationID", "text", {"hidden": 1}), ("Site", "text", {}), ("City", "text", {"cat": "City"}), ("Region", "text", {})]),
 "Job Levels": dict(file="job_levels.csv", desc="Grade / job level dimension.", cols=[
    ("Grade", "text", {"hidden": 1}), ("JobLevel", "text", {"sortBy": "LevelOrder"}), ("LevelOrder", "int", {"hidden": 1})]),
 "Courses": dict(file="courses.csv", desc="Training course catalogue.", cols=[
    ("CourseID", "text", {"hidden": 1}), ("CourseName", "text", {}), ("Category", "text", {}), ("DeliveryType", "text", {}),
    ("DurationHours", "int", {}), ("CostPerSeat", "num", {"fmt": "#,0"}), ("HRDFEligible", "text", {})]),
 "Payroll": dict(file="payroll.csv", desc="Monthly payroll per employee (fact).", cols=[
    ("EmployeeID", "text", {"hidden": 1}), ("PayMonth", "date", {"hidden": 1}), ("BasicSalary", "num", {"fmt": "#,0", "sum": 1}),
    ("HousingAllowance", "num", {"fmt": "#,0", "sum": 1}), ("TransportAllowance", "num", {"fmt": "#,0", "sum": 1}),
    ("GrossPay", "num", {"fmt": "#,0", "sum": 1}), ("GOSIEmployerCost", "num", {"fmt": "#,0", "sum": 1})]),
 "Overtime": dict(file="overtime.csv", desc="Monthly overtime hours and cost per employee (fact).", cols=[
    ("EmployeeID", "text", {"hidden": 1}), ("OTMonth", "date", {"hidden": 1}), ("OTHours", "num", {"fmt": "#,0.0", "sum": 1}),
    ("OTCost", "num", {"fmt": "#,0", "sum": 1})]),
 "Absence": dict(file="absence.csv", desc="Absence / leave events (fact).", cols=[
    ("AbsenceID", "text", {"hidden": 1}), ("EmployeeID", "text", {"hidden": 1}), ("StartDate", "date", {"hidden": 1}),
    ("AbsenceType", "text", {}), ("AbsenceCategory", "text", {}), ("Days", "int", {"sum": 1})]),
 "Training": dict(file="training.csv", desc="Training attendance records (fact).", cols=[
    ("TrainingID", "text", {"hidden": 1}), ("EmployeeID", "text", {"hidden": 1}), ("CourseID", "text", {"hidden": 1}),
    ("SessionDate", "date", {"hidden": 1}), ("Status", "text", {}), ("HoursAttended", "int", {"sum": 1}), ("Cost", "num", {"fmt": "#,0", "sum": 1})]),
 "Performance": dict(file="performance.csv", desc="Annual performance review ratings (fact).", cols=[
    ("EmployeeID", "text", {"hidden": 1}), ("ReviewYear", "int", {}), ("ReviewDate", "date", {"hidden": 1}),
    ("Rating", "int", {}), ("RatingLabel", "text", {})]),
}

def csv_partition(name, spec):
    types = ",\n".join(f'    {{"{c}", {MT[t][0]}}}' for c, t, x in spec["cols"] if not x.get("added"))
    steps = [f'Source = Csv.Document(File.Contents(Text.TrimEnd(DataFolder, "\\") & "\\{spec["file"]}"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv])',
             'Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true])']
    prev = "Promoted"
    if spec.get("nulls"):
        cols = ", ".join(f'"{c}"' for c in spec["nulls"])
        steps.append(f'// empty strings -> null so optional dates/numbers convert cleanly\n'
                     f'BlankToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, {{{cols}}})')
        prev = "BlankToNull"
    steps.append(f'// "en-US" culture so ISO dates and decimals parse the same on any regional setting (e.g. ar-SA)\n'
                 f'Typed = Table.TransformColumnTypes(\n  {prev},\n  {{\n{types}\n  }},\n  "en-US"\n)')
    body = ",\n".join(steps)
    if spec.get("extra_steps"):
        body += ",\n" + textwrap.dedent(spec["extra_steps"]).strip("\n")
    last = spec.get("last", "Typed")
    m = "let\n" + textwrap.indent(body, "    ") + f"\nin\n    {last}"
    return m

DATE_M = '''let
    StartDate = #date(2022, 1, 1),
    EndDate = #date(2025, 12, 31),
    Dates = List.Dates(StartDate, Duration.Days(EndDate - StartDate) + 1, #duration(1, 0, 0, 0)),
    AsTable = Table.FromList(Dates, Splitter.SplitByNothing(), {"Date"}),
    Typed = Table.TransformColumnTypes(AsTable, {{"Date", type date}}),
    AddYear = Table.AddColumn(Typed, "Year", each Date.Year([Date]), Int64.Type),
    AddMonthNo = Table.AddColumn(AddYear, "Month Number", each Date.Month([Date]), Int64.Type),
    AddMonth = Table.AddColumn(AddMonthNo, "Month", each Date.ToText([Date], [Format = "MMM", Culture = "en-US"]), type text),
    AddYearMonth = Table.AddColumn(AddMonth, "Year Month", each Date.ToText([Date], [Format = "MMM yyyy", Culture = "en-US"]), type text),
    AddYMKey = Table.AddColumn(AddYearMonth, "Year Month Key", each Date.Year([Date]) * 100 + Date.Month([Date]), Int64.Type),
    AddMonthStart = Table.AddColumn(AddYMKey, "Month Start", each Date.StartOfMonth([Date]), type date),
    AddQuarter = Table.AddColumn(AddMonthStart, "Quarter", each "Q" & Text.From(Date.QuarterOfYear([Date])), type text),
    AddYearQuarter = Table.AddColumn(AddQuarter, "Year Quarter", each Text.From(Date.Year([Date])) & " Q" & Text.From(Date.QuarterOfYear([Date])), type text),
    AddDayName = Table.AddColumn(AddYearQuarter, "Day Name", each Date.ToText([Date], [Format = "ddd", Culture = "en-US"]), type text),
    // Saudi working week: Sunday - Thursday (Friday & Saturday weekend)
    AddWorkday = Table.AddColumn(AddDayName, "Is Workday", each Date.DayOfWeek([Date], Day.Sunday) <= 4, type logical)
in
    AddWorkday'''
DATE_COLS = [("Date", "date", {"key": 1}), ("Year", "int", {}), ("Month Number", "int", {"hidden": 1}),
             ("Month", "text", {"sortBy": "Month Number"}), ("Year Month", "text", {"sortBy": "Year Month Key"}),
             ("Year Month Key", "int", {"hidden": 1}), ("Month Start", "date", {"fmt": "mmm yyyy"}),
             ("Quarter", "text", {}), ("Year Quarter", "text", {}), ("Day Name", "text", {}), ("Is Workday", "bool", {})]

def q(n):  # quote TMDL / DAX object names when needed
    return f"'{n}'" if any(ch in n for ch in " .-=:'") or n in ("Date",) else n

def col_tmdl(tbl, c, t, x):
    out = [f"{T}column {q(c)}", f"{T*2}dataType: {MT[t][1]}"]
    if x.get("hidden"): out.append(f"{T*2}isHidden")
    if x.get("key"): out.append(f"{T*2}isKey")
    if t == "date": out.append(f"{T*2}formatString: {x.get('fmt', 'yyyy-mm-dd')}")
    elif x.get("fmt"): out.append(f"{T*2}formatString: {x['fmt']}")
    elif t == "int": out.append(f"{T*2}formatString: 0")
    if x.get("cat"): out.append(f"{T*2}dataCategory: {x['cat']}")
    out.append(f"{T*2}lineageTag: {tag(tbl + '.' + c)}")
    out.append(f"{T*2}summarizeBy: {'sum' if x.get('sum') else 'none'}")
    out.append(f"{T*2}sourceColumn: {c}")
    if x.get("sortBy"): out.append(f"{T*2}sortByColumn: {q(x['sortBy'])}")
    out.append("")
    out.append(f"{T*2}annotation SummarizationSetBy = Automatic")
    if t == "date":
        out += ["", f"{T*2}annotation UnderlyingDateTimeDataType = Date"]
    return "\n".join(out)

def table_tmdl(name, cols, m, desc, extra_header=""):
    lines = [f"/// {desc}", f"table {q(name)}", f"{T}lineageTag: {tag(name)}"]
    if extra_header: lines.append(extra_header)
    lines.append("")
    for c, t, x in cols:
        lines += [col_tmdl(name, c, t, x), ""]
    lines += [f"{T}partition {q(name)} = m", f"{T*2}mode: import", f"{T*2}source =", ind(m, 4), "",
              f"{T}annotation PBI_ResultType = Table", ""]
    return "\n".join(lines)

# ---------------- Measures ----------------
MEASURES = [
 # (folder, name, format, description, dax)
 ("1. Workforce", "Headcount", "#,0", "Active employees as of the last date in the current filter context.", '''
VAR _AsOf = MAX ( 'Date'[Date] )
RETURN
    CALCULATE (
        COUNTROWS ( Employees ),
        Employees[HireDate] <= _AsOf,
        OR ( ISBLANK ( Employees[TerminationDate] ), Employees[TerminationDate] > _AsOf )
    )'''),
 ("1. Workforce", "Headcount PY", "#,0", "Headcount at the same point last year.", '''
CALCULATE ( [Headcount], DATEADD ( 'Date'[Date], -1, YEAR ) )'''),
 ("1. Workforce", "Headcount YoY %", "0.0%", "Year-over-year change in headcount.", '''
VAR _PY = [Headcount PY]
RETURN IF ( NOT ISBLANK ( _PY ), DIVIDE ( [Headcount] - _PY, _PY ) )'''),
 ("1. Workforce", "Avg Headcount", "#,0", "Average of month-end headcount across the months in context (denominator for rates).", '''
AVERAGEX ( VALUES ( 'Date'[Year Month Key] ), [Headcount] )'''),
 ("1. Workforce", "New Hires", "#,0", "Employees whose hire date falls in the selected period.", '''
CALCULATE ( COUNTROWS ( Employees ), TREATAS ( VALUES ( 'Date'[Date] ), Employees[HireDate] ) )'''),
 ("1. Workforce", "Net Headcount Change", "+#,0;-#,0;0", "New hires minus terminations.", '''
[New Hires] - [Terminations]'''),
 ("1. Workforce", "Saudi Headcount", "#,0", "Active Saudi employees.", '''
CALCULATE ( [Headcount], KEEPFILTERS ( Employees[NationalityGroup] = "Saudi" ) )'''),
 ("1. Workforce", "Saudization %", "0.0%", "Share of Saudi nationals in the active workforce (Nitaqat).", '''
DIVIDE ( [Saudi Headcount], [Headcount] )'''),
 ("1. Workforce", "Saudization Target %", "0.0%", "Illustrative Nitaqat target used as a reference line.", '''
0.45'''),
 ("1. Workforce", "Female %", "0.0%", "Share of female employees in the active workforce.", '''
DIVIDE ( CALCULATE ( [Headcount], KEEPFILTERS ( Employees[Gender] = "Female" ) ), [Headcount] )'''),
 ("1. Workforce", "Avg Age", "0.0", "Average age of active employees as of the period end.", '''
VAR _AsOf = MAX ( 'Date'[Date] )
RETURN
    AVERAGEX (
        FILTER (
            Employees,
            Employees[HireDate] <= _AsOf
                && ( ISBLANK ( Employees[TerminationDate] ) || Employees[TerminationDate] > _AsOf )
        ),
        DATEDIFF ( Employees[BirthDate], _AsOf, DAY ) / 365.25
    )'''),
 ("1. Workforce", "Avg Tenure (Yrs)", "0.0", "Average years of service of active employees as of the period end.", '''
VAR _AsOf = MAX ( 'Date'[Date] )
RETURN
    AVERAGEX (
        FILTER (
            Employees,
            Employees[HireDate] <= _AsOf
                && ( ISBLANK ( Employees[TerminationDate] ) || Employees[TerminationDate] > _AsOf )
        ),
        DATEDIFF ( Employees[HireDate], _AsOf, DAY ) / 365.25
    )'''),
 ("2. Attrition", "Terminations", "#,0", "Employees whose termination date falls in the selected period.", '''
CALCULATE ( COUNTROWS ( Employees ), TREATAS ( VALUES ( 'Date'[Date] ), Employees[TerminationDate] ) )'''),
 ("2. Attrition", "Voluntary Terminations", "#,0", "Resignations.", '''
CALCULATE ( [Terminations], KEEPFILTERS ( Employees[ExitType] = "Voluntary" ) )'''),
 ("2. Attrition", "Involuntary Terminations", "#,0", "Company-initiated exits.", '''
CALCULATE ( [Terminations], KEEPFILTERS ( Employees[ExitType] = "Involuntary" ) )'''),
 ("2. Attrition", "Turnover Rate %", "0.0%", "Terminations / average headcount for the selected period.", '''
DIVIDE ( [Terminations], [Avg Headcount] )'''),
 ("2. Attrition", "Voluntary Turnover %", "0.0%", "Voluntary terminations / average headcount.", '''
DIVIDE ( [Voluntary Terminations], [Avg Headcount] )'''),
 ("2. Attrition", "Annualized Turnover %", "0.0%", "Turnover scaled to 12 months - comparable across months, quarters and years.", '''
VAR _Months = DISTINCTCOUNT ( 'Date'[Year Month Key] )
RETURN DIVIDE ( [Terminations], [Avg Headcount] ) * DIVIDE ( 12, _Months )'''),
 ("2. Attrition", "Turnover Rate % PY", "0.0%", "Turnover rate for the same period last year.", '''
CALCULATE ( [Turnover Rate %], DATEADD ( 'Date'[Date], -1, YEAR ) )'''),
 ("2. Attrition", "Regretted Leavers", "#,0", "Voluntary leavers whose last rating was 4 or 5.", '''
CALCULATE ( [Voluntary Terminations], KEEPFILTERS ( Employees[LastRating] >= 4 ) )'''),
 ("2. Attrition", "Regretted Attrition %", "0.0%", "Share of all exits that were regretted (high performers resigning).", '''
DIVIDE ( [Regretted Leavers], [Terminations] )'''),
 ("2. Attrition", "Early Leavers (<1 Yr)", "#,0", "Exits within the first year of service.", '''
CALCULATE ( [Terminations], KEEPFILTERS ( Employees[TenureBand] = "< 1 yr" ) )'''),
 ("2. Attrition", "Early Attrition %", "0.0%", "Share of exits that happened within the first year.", '''
DIVIDE ( [Early Leavers (<1 Yr)], [Terminations] )'''),
 ("3. Absence", "Unplanned Absence Days", "#,0", "Sick, emergency and unexcused absence days.", '''
CALCULATE ( SUM ( Absence[Days] ), KEEPFILTERS ( Absence[AbsenceCategory] = "Unplanned" ) )'''),
 ("3. Absence", "Total Leave Days", "#,0", "All absence and leave days (planned + unplanned).", '''
SUM ( Absence[Days] )'''),
 ("3. Absence", "Absence Occurrences", "#,0", "Number of unplanned absence spells.", '''
CALCULATE ( COUNTROWS ( Absence ), KEEPFILTERS ( Absence[AbsenceCategory] = "Unplanned" ) )'''),
 ("3. Absence", "Workdays", "#,0", "Working days (Sun-Thu) in the selected period.", '''
CALCULATE ( COUNTROWS ( 'Date' ), 'Date'[Is Workday] = TRUE () )'''),
 ("3. Absence", "Absence Rate %", "0.00%", "Unplanned absence days / (average headcount x workdays).", '''
DIVIDE ( [Unplanned Absence Days], [Avg Headcount] * [Workdays] )'''),
 ("3. Absence", "Absence Days per Employee", "0.0", "Unplanned absence days per average employee.", '''
DIVIDE ( [Unplanned Absence Days], [Avg Headcount] )'''),
 ("4. Compensation & Overtime", "Payroll Cost", "#,0", "Gross pay (basic + housing + transport) in SAR.", '''
SUM ( Payroll[GrossPay] )'''),
 ("4. Compensation & Overtime", "GOSI Employer Cost", "#,0", "Employer social-insurance contributions in SAR.", '''
SUM ( Payroll[GOSIEmployerCost] )'''),
 ("4. Compensation & Overtime", "OT Hours", "#,0", "Overtime hours worked.", '''
SUM ( Overtime[OTHours] )'''),
 ("4. Compensation & Overtime", "OT Cost", "#,0", "Overtime cost in SAR (hourly basic wage + 50%, per Saudi Labour Law).", '''
SUM ( Overtime[OTCost] )'''),
 ("4. Compensation & Overtime", "OT % of Payroll", "0.0%", "Overtime cost as a share of gross payroll.", '''
DIVIDE ( [OT Cost], [Payroll Cost] )'''),
 ("4. Compensation & Overtime", "OT Hours per Employee", "0.0", "Overtime hours per average employee.", '''
DIVIDE ( [OT Hours], [Avg Headcount] )'''),
 ("4. Compensation & Overtime", "Total Workforce Cost", "#,0", "Payroll + GOSI + overtime in SAR.", '''
[Payroll Cost] + [GOSI Employer Cost] + [OT Cost]'''),
 ("4. Compensation & Overtime", "Avg Monthly Gross Pay", "#,0", "Average gross pay per employee-month in SAR.", '''
DIVIDE ( [Payroll Cost], COUNTROWS ( Payroll ) )'''),
 ("5. Training", "Training Hours", "#,0", "Training hours attended.", '''
SUM ( Training[HoursAttended] )'''),
 ("5. Training", "Training Cost", "#,0", "Training spend in SAR.", '''
SUM ( Training[Cost] )'''),
 ("5. Training", "HRDF Eligible Cost", "#,0", "Training spend on HRDF-eligible courses (potential subsidy claims).", '''
CALCULATE ( [Training Cost], KEEPFILTERS ( Courses[HRDFEligible] = "Yes" ) )'''),
 ("5. Training", "Training Hours per Employee", "0.0", "Training hours per average employee.", '''
DIVIDE ( [Training Hours], [Avg Headcount] )'''),
 ("5. Training", "Employees Trained", "#,0", "Distinct employees who completed at least one course.", '''
CALCULATE ( DISTINCTCOUNT ( Training[EmployeeID] ), KEEPFILTERS ( Training[Status] = "Completed" ) )'''),
 ("5. Training", "Completion Rate %", "0.0%", "Completed enrolments / all enrolments.", '''
DIVIDE (
    CALCULATE ( COUNTROWS ( Training ), KEEPFILTERS ( Training[Status] = "Completed" ) ),
    COUNTROWS ( Training )
)'''),
 ("6. Performance", "Reviews", "#,0", "Number of performance reviews.", '''
COUNTROWS ( Performance )'''),
 ("6. Performance", "Avg Rating", "0.00", "Average performance rating (1-5).", '''
AVERAGE ( Performance[Rating] )'''),
 ("6. Performance", "High Performers %", "0.0%", "Share of reviews rated 4 or 5.", '''
DIVIDE ( CALCULATE ( [Reviews], KEEPFILTERS ( Performance[Rating] >= 4 ) ), [Reviews] )'''),
 ("6. Performance", "Low Performers %", "0.0%", "Share of reviews rated 1 or 2.", '''
DIVIDE ( CALCULATE ( [Reviews], KEEPFILTERS ( Performance[Rating] <= 2 ) ), [Reviews] )'''),
]

def measures_tmdl():
    lines = ["/// Central home for all DAX measures, grouped in display folders.", "table _Measures",
             f"{T}lineageTag: {tag('_Measures')}", ""]
    for folder, name, fmt, desc, dax in MEASURES:
        dax = dax.strip("\n")
        lines.append(f"{T}/// {desc}")
        if "\n" in dax:
            lines.append(f"{T}measure {q(name)} =")
            lines.append(ind(dax, 3))
        else:
            lines.append(f"{T}measure {q(name)} = {dax}")
        lines += [f"{T*2}formatString: {fmt}", f"{T*2}displayFolder: {folder}",
                  f"{T*2}lineageTag: {tag('m.' + name)}", ""]
    lines += [f"{T}column Placeholder", f"{T*2}dataType: string", f"{T*2}isHidden",
              f"{T*2}lineageTag: {tag('_Measures.Placeholder')}", f"{T*2}summarizeBy: none",
              f"{T*2}sourceColumn: Placeholder", "", f"{T*2}annotation SummarizationSetBy = Automatic", "",
              f"{T}partition _Measures = m", f"{T*2}mode: import", f"{T*2}source =",
              ind('let\n    Source = #table(type table [Placeholder = text], {})\nin\n    Source', 4), "",
              f"{T}annotation PBI_ResultType = Table", ""]
    return "\n".join(lines)

RELS = [("Payroll", "EmployeeID", "Employees", "EmployeeID"), ("Overtime", "EmployeeID", "Employees", "EmployeeID"),
        ("Absence", "EmployeeID", "Employees", "EmployeeID"), ("Training", "EmployeeID", "Employees", "EmployeeID"),
        ("Performance", "EmployeeID", "Employees", "EmployeeID"), ("Employees", "DepartmentID", "Departments", "DepartmentID"),
        ("Employees", "LocationID", "Locations", "LocationID"), ("Employees", "Grade", "Job Levels", "Grade"),
        ("Training", "CourseID", "Courses", "CourseID"), ("Payroll", "PayMonth", "Date", "Date"),
        ("Overtime", "OTMonth", "Date", "Date"), ("Absence", "StartDate", "Date", "Date"),
        ("Training", "SessionDate", "Date", "Date"), ("Performance", "ReviewDate", "Date", "Date")]

def build():
    if os.path.exists(SM): shutil.rmtree(SM)
    os.makedirs(os.path.join(DEF, "tables"))
    w = lambda p, s: open(os.path.join(SM, p), "w", encoding="utf-8", newline="\n").write(s)
    w("definition.pbism", json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
                                      "version": "4.0", "settings": {}}, indent=2))
    w(".platform", json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                               "metadata": {"type": "SemanticModel", "displayName": "HRAnalytics"},
                               "config": {"version": "2.0", "logicalId": tag("sm-logical")}}, indent=2))
    w("definition/database.tmdl", "database\n\tcompatibilityLevel: 1601\n\n")
    order = ["DataFolder", "Date"] + list(TABLES) + ["_Measures"]
    refs = "\n".join(f"ref table {q(t)}" for t in ["Date"] + list(TABLES) + ["_Measures"])
    w("definition/model.tmdl", f"""model Model
\tculture: en-US
\tdefaultPowerBIDataSourceVersion: powerBI_V3
\tdiscourageImplicitMeasures
\tsourceQueryCulture: en-US
\tdataAccessOptions
\t\tlegacyRedirects
\t\treturnErrorValuesAsNull

annotation __PBI_TimeIntelligenceEnabled = 0

annotation PBI_QueryOrder = {json.dumps(order)}

{refs}

""")
    w("definition/expressions.tmdl", f'''/// Folder that contains the CSV files. Change it in Power BI: Transform data > Edit parameters.
expression DataFolder = "C:\\HR-Analytics-PowerBI\\data\\" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]
\tlineageTag: {tag("DataFolder")}

\tannotation PBI_ResultType = Text

''')
    w("definition/tables/Date.tmdl", table_tmdl("Date", DATE_COLS, DATE_M, "Date dimension (Saudi work week Sun-Thu).",
                                                extra_header=f"{T}dataCategory: Time"))
    for name, spec in TABLES.items():
        w(f"definition/tables/{name}.tmdl", table_tmdl(name, spec["cols"], csv_partition(name, spec), spec["desc"]))
    w("definition/tables/_Measures.tmdl", measures_tmdl())
    rel = []
    for ft, fc, tt, tc in RELS:
        rel += [f"relationship {tag(f'{ft}.{fc}->{tt}.{tc}')}", f"\tfromColumn: {q(ft)}.{q(fc)}", f"\ttoColumn: {q(tt)}.{q(tc)}", ""]
    w("definition/relationships.tmdl", "\n".join(rel) + "\n")
    print(f"Model written: {len(TABLES) + 2} tables, {len(MEASURES)} measures, {len(RELS)} relationships")

if __name__ == "__main__":
    build()
