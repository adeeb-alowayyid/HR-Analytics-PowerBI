"""
Synthetic HR dataset generator for the HR Analytics Power BI project.
Fictional company: "Najd Industrial Group" (manufacturing, Saudi Arabia).
All data is randomly generated - no real people or companies.

Usage:  python scripts/generate_data.py   (writes CSV files to ./data)
"""
import numpy as np, pandas as pd, os
from datetime import date, timedelta

rng = np.random.default_rng(2025)
OUT = os.path.join(os.path.dirname(__file__), "..", "data")
START, END = date(2022, 1, 1), date(2025, 12, 31)

# ---------------- Dimensions ----------------
departments = pd.DataFrame([
    ("D01", "Production", "Operations", 0.34, 0.22),
    ("D02", "Maintenance", "Operations", 0.11, 0.30),
    ("D03", "Quality", "Operations", 0.07, 0.45),
    ("D04", "Warehouse & Logistics", "Operations", 0.12, 0.30),
    ("D05", "HSE", "Operations", 0.04, 0.55),
    ("D06", "Sales", "Commercial", 0.08, 0.70),
    ("D07", "Procurement", "Commercial", 0.04, 0.65),
    ("D08", "Finance", "Support", 0.05, 0.70),
    ("D09", "Human Resources", "Support", 0.04, 0.90),
    ("D10", "IT", "Support", 0.05, 0.60),
    ("D11", "Engineering", "Operations", 0.06, 0.40),
], columns=["DepartmentID", "Department", "Division", "weight", "saudi_share"])

locations = pd.DataFrame([
    ("L01", "Riyadh HQ", "Riyadh", "Central", 0.18),
    ("L02", "Riyadh Plant - 2nd Industrial City", "Riyadh", "Central", 0.37),
    ("L03", "Dammam Plant", "Dammam", "Eastern", 0.25),
    ("L04", "Jeddah Branch", "Jeddah", "Western", 0.12),
    ("L05", "Qassim Warehouse", "Buraidah", "Qassim", 0.08),
], columns=["LocationID", "Site", "City", "Region", "weight"])

levels = pd.DataFrame([
    ("G1", "Entry", 1, 4500, 0.30), ("G2", "Staff", 2, 7000, 0.30),
    ("G3", "Senior Staff", 3, 10500, 0.20), ("G4", "Supervisor", 4, 14500, 0.10),
    ("G5", "Manager", 5, 22000, 0.06), ("G6", "Senior Manager", 6, 32000, 0.03),
    ("G7", "Executive", 7, 48000, 0.01),
], columns=["Grade", "JobLevel", "LevelOrder", "base", "weight"])

titles = {
    "Production": ["Machine Operator", "Production Technician", "Shift Leader", "Production Engineer"],
    "Maintenance": ["Maintenance Technician", "Electrician", "Mechanical Technician", "Maintenance Engineer"],
    "Quality": ["QC Inspector", "Lab Technician", "Quality Engineer"],
    "Warehouse & Logistics": ["Storekeeper", "Forklift Operator", "Logistics Coordinator", "Driver"],
    "HSE": ["Safety Officer", "HSE Specialist"],
    "Sales": ["Sales Representative", "Account Manager", "Sales Coordinator"],
    "Procurement": ["Buyer", "Procurement Specialist"],
    "Finance": ["Accountant", "Financial Analyst", "Payroll Specialist"],
    "Human Resources": ["HR Specialist", "Recruiter", "HR Business Partner", "HR Data Analyst"],
    "IT": ["IT Support Specialist", "System Administrator", "Data Analyst", "ERP Consultant"],
    "Engineering": ["Process Engineer", "Design Engineer", "Project Engineer"],
}
mgr_titles = {"G4": "Supervisor", "G5": "Manager", "G6": "Senior Manager", "G7": "Director"}

nationalities_non_saudi = ["Indian", "Pakistani", "Egyptian", "Filipino", "Bangladeshi", "Jordanian", "Sudanese", "Yemeni"]
nat_w = np.array([0.28, 0.18, 0.17, 0.12, 0.10, 0.06, 0.05, 0.04])
m_first = ["Abdullah", "Mohammed", "Faisal", "Khalid", "Saud", "Turki", "Fahad", "Omar", "Nasser", "Ahmed", "Sultan",
           "Majed", "Yousef", "Ibrahim", "Bandar", "Rakan", "Ali", "Hassan", "Rahul", "Imran", "Mahmoud", "Jose", "Karim", "Tariq"]
f_first = ["Noura", "Sara", "Reem", "Lama", "Hessa", "Shahad", "Aljawhara", "Maha", "Abeer", "Rana", "Dana", "Mashael",
           "Priya", "Fatima", "Maria", "Aisha", "Layan", "Ghada"]
last = ["Al-Otaibi", "Al-Qahtani", "Al-Harbi", "Al-Shammari", "Al-Dosari", "Al-Mutairi", "Al-Ghamdi", "Al-Zahrani",
        "Al-Anazi", "Al-Subaie", "Al-Rashidi", "Al-Saud", "Khan", "Sharma", "Hassan", "Mahmoud", "Santos", "Rahman", "Haddad", "Osman"]

def rand_date(a, b):
    return a + timedelta(days=int(rng.integers(0, (b - a).days + 1)))

# ---------------- Employees ----------------
rows = []
def make_employee(hire_date, year_bias):
    d = departments.sample(1, weights="weight", random_state=int(rng.integers(1e9))).iloc[0]
    loc = locations.sample(1, weights="weight", random_state=int(rng.integers(1e9))).iloc[0]
    if d.Department in ("Sales", "Finance", "Human Resources", "IT", "Procurement"):
        loc = locations.iloc[0] if rng.random() < 0.7 else loc
    lv = levels.sample(1, weights="weight", random_state=int(rng.integers(1e9))).iloc[0]
    # Saudization improves over time (Nitaqat push)
    saudi_p = min(0.95, d.saudi_share + year_bias)
    is_saudi = rng.random() < saudi_p
    female_p = {"Operations": 0.06, "Commercial": 0.28, "Support": 0.42}[d.Division] + (0.05 if is_saudi else 0)
    female_p += max(0, year_bias) * 0.6
    gender = "Female" if rng.random() < female_p else "Male"
    age_at_hire = int(np.clip(rng.normal(29 + 3.2 * (lv.LevelOrder - 1), 5), 20, 58))
    birth = hire_date - timedelta(days=int(age_at_hire * 365.25 + rng.integers(0, 365)))
    title = mgr_titles.get(lv.Grade, rng.choice(titles[d.Department]))
    if lv.Grade in mgr_titles:
        title = f"{d.Department} {mgr_titles[lv.Grade]}" if lv.Grade != "G7" else f"Director - {d.Department}"
    edu = rng.choice(["High School", "Diploma", "Bachelor", "Master"],
                     p=[0.35, 0.30, 0.30, 0.05] if lv.LevelOrder <= 2 else [0.05, 0.15, 0.6, 0.2])
    basic = round(lv.base * rng.uniform(0.85, 1.2) * (1.08 if is_saudi and lv.LevelOrder <= 3 else 1) / 50) * 50
    first = rng.choice(f_first if gender == "Female" else m_first)
    return dict(
        FullName=f"{first} {rng.choice(last)}", Gender=gender,
        Nationality="Saudi" if is_saudi else rng.choice(nationalities_non_saudi, p=nat_w / nat_w.sum()),
        NationalityGroup="Saudi" if is_saudi else "Non-Saudi",
        BirthDate=birth, HireDate=hire_date, DepartmentID=d.DepartmentID, LocationID=loc.LocationID,
        Grade=lv.Grade, JobTitle=title, Education=edu,
        EmploymentType="Contract" if rng.random() < 0.12 else "Full-time",
        BasicSalary=basic, HousingAllowance=round(basic * 0.25), TransportAllowance=round(basic * 0.10),
        _lvl=lv.LevelOrder, _saudi=is_saudi,
    )

# existing workforce at 2022-01-01 (~820)
for _ in range(820):
    yrs = rng.exponential(5.5)
    hd = START - timedelta(days=int(min(yrs, 22) * 365) + 1)
    rows.append(make_employee(hd, year_bias=-0.06))
# hiring through 2022-2025 (grows + replaces leavers)
hires_per_year = {2022: 150, 2023: 175, 2024: 190, 2025: 185}
for y, n in hires_per_year.items():
    for _ in range(n):
        # hiring seasonality: more in Q1 and Sep
        m = rng.choice(range(1, 13), p=np.array([12, 10, 9, 7, 6, 5, 6, 7, 11, 9, 8, 10]) / 100)
        hd = date(y, int(m), int(rng.integers(1, 28)))
        rows.append(make_employee(hd, year_bias=0.04 + 0.05 * (y - 2022)))

emp = pd.DataFrame(rows)
emp.insert(0, "EmployeeID", [f"E{10001 + i}" for i in range(len(emp))])

# ---------------- Performance (yearly) ----------------
perf_rows = []
latent = rng.normal(0, 1, len(emp))  # stable employee "quality"
emp["_latent"] = latent

# ---------------- Terminations ----------------
exit_vol = ["Better Opportunity", "Compensation", "Career Growth", "Relocation", "Personal / Family Reasons",
            "Work Environment", "Further Studies"]
exit_vol_w = np.array([0.27, 0.20, 0.16, 0.09, 0.13, 0.10, 0.05])
exit_inv = ["Performance", "Contract End", "Restructuring", "Misconduct"]
exit_inv_w = np.array([0.35, 0.35, 0.20, 0.10])

term_dates, exit_types, exit_reasons = [], [], []
for i, e in emp.iterrows():
    td = None
    day = max(e.HireDate, START)
    # yearly hazard
    base = 0.115
    if e.NationalityGroup == "Saudi" and e._lvl <= 2: base += 0.05
    if e.DepartmentID in ("D01", "D04"): base += 0.03
    if e._lvl >= 5: base -= 0.05
    base -= 0.03 * e._latent  # stronger performers stay a bit more
    d = day
    while d <= END:
        tenure = (d - e.HireDate).days / 365.25
        h = base * (1.8 if tenure < 1 else 1.0)
        # small seasonal drift: more exits after bonus (Mar/Apr) and before summer
        if rng.random() < max(0.01, h) / 12:
            td = d + timedelta(days=int(rng.integers(0, 28)))
            break
        d = (pd.Timestamp(d) + pd.DateOffset(months=1)).date()
    if td and td <= END and td > e.HireDate:
        vol = rng.random() < (0.72 if e._latent > -0.8 else 0.35)
        term_dates.append(td)
        exit_types.append("Voluntary" if vol else "Involuntary")
        exit_reasons.append(rng.choice(exit_vol, p=exit_vol_w / exit_vol_w.sum()) if vol
                            else rng.choice(exit_inv, p=exit_inv_w / exit_inv_w.sum()))
    else:
        term_dates.append(None); exit_types.append(None); exit_reasons.append(None)
emp["TerminationDate"] = term_dates
emp["ExitType"] = exit_types
emp["ExitReason"] = exit_reasons
emp["Status"] = np.where(emp.TerminationDate.isna(), "Active", "Terminated")

ref_end = emp.TerminationDate.fillna(END)
emp["TenureYears"] = ((pd.to_datetime(ref_end) - pd.to_datetime(emp.HireDate)).dt.days / 365.25).round(1)
emp["TenureBand"] = pd.cut(emp.TenureYears, [-1, 1, 3, 5, 10, 100],
                           labels=["< 1 yr", "1-3 yrs", "3-5 yrs", "5-10 yrs", "10+ yrs"]).astype(str)
age = ((pd.to_datetime(ref_end) - pd.to_datetime(emp.BirthDate)).dt.days / 365.25).astype(int)
emp["Age"] = age
emp["AgeBand"] = pd.cut(age, [0, 24, 34, 44, 54, 100], labels=["< 25", "25-34", "35-44", "45-54", "55+"]).astype(str)

for i, e in emp.iterrows():
    last_rating = None
    for y in range(2022, 2026):
        rd = date(y, 12, 15)
        if e.HireDate <= date(y, 9, 30) and (pd.isna(e.TerminationDate) or e.TerminationDate > rd):
            score = 3 + 0.9 * e._latent + rng.normal(0, 0.6)
            r = int(np.clip(round(score), 1, 5))
            perf_rows.append((e.EmployeeID, y, rd, r))
            last_rating = r
    emp.loc[i, "LastRating"] = last_rating
perf = pd.DataFrame(perf_rows, columns=["EmployeeID", "ReviewYear", "ReviewDate", "Rating"])
perf["RatingLabel"] = perf.Rating.map({1: "1 - Unsatisfactory", 2: "2 - Needs Improvement", 3: "3 - Meets Expectations",
                                       4: "4 - Exceeds Expectations", 5: "5 - Outstanding"})

# ---------------- Monthly payroll & overtime ----------------
months = pd.date_range(START, END, freq="MS").date
pay_rows, ot_rows = [], []
dept_ot = {"D01": 24, "D02": 27, "D04": 20, "D03": 11, "D05": 8, "D11": 10}
for _, e in emp.iterrows():
    for m in months:
        m_end = (pd.Timestamp(m) + pd.offsets.MonthEnd(0)).date()
        if e.HireDate > m_end or (pd.notna(e.TerminationDate) and e.TerminationDate < m):
            continue
        years_in = max(0, (m.year - max(2022, e.HireDate.year)))
        basic = round(e.BasicSalary * (1.03 ** years_in))
        housing, transport = round(basic * 0.25), round(basic * 0.10)
        gosi = round((basic + housing) * (0.1175 if e.NationalityGroup == "Saudi" else 0.02))
        pay_rows.append((e.EmployeeID, m, basic, housing, transport, basic + housing + transport, gosi))
        if e._lvl <= 4:
            mean_ot = dept_ot.get(e.DepartmentID, 4)
            # peak production season Oct-Mar, lower in Ramadan-ish month & summer
            season = {1: 1.2, 2: 1.15, 3: 1.1, 4: 0.8, 5: 0.9, 6: 0.85, 7: 0.75, 8: 0.8, 9: 1.0, 10: 1.15, 11: 1.25, 12: 1.3}[m.month]
            trend = 1 + 0.06 * (m.year - 2022)
            hrs = max(0, rng.gamma(2, mean_ot * season * trend / 2)) if rng.random() < 0.7 else 0
            hrs = round(min(hrs, 60), 1)
            if hrs > 0:
                rate = basic / 30 / 8 * 1.5  # Saudi Labour Law: hourly wage + 50%
                ot_rows.append((e.EmployeeID, m, hrs, round(hrs * rate, 2)))
payroll = pd.DataFrame(pay_rows, columns=["EmployeeID", "PayMonth", "BasicSalary", "HousingAllowance",
                                          "TransportAllowance", "GrossPay", "GOSIEmployerCost"])
overtime = pd.DataFrame(ot_rows, columns=["EmployeeID", "OTMonth", "OTHours", "OTCost"])

# ---------------- Absence ----------------
abs_rows = []
types = [("Sick Leave", "Unplanned", 5.0, 2.2), ("Unexcused Absence", "Unplanned", 1.4, 1.0),
         ("Emergency Leave", "Unplanned", 1.2, 2.0), ("Annual Leave", "Planned", 2.0, 11.0),
         ("Training Leave", "Planned", 0.4, 2.0)]
for _, e in emp.iterrows():
    a = max(e.HireDate, START); b = e.TerminationDate if pd.notna(e.TerminationDate) else END
    yrs = (b - a).days / 365.25
    if yrs <= 0: continue
    for t, cat, per_year, avg_len in types:
        mult = 1.0
        if cat == "Unplanned":
            mult *= np.exp(-0.25 * e._latent)
            if e.DepartmentID in ("D01", "D04"): mult *= 1.25
        n = rng.poisson(per_year / (avg_len if cat == "Unplanned" and t == "Sick Leave" else 1) * yrs * mult
                        if t != "Annual Leave" else 2 * yrs)
        for _ in range(n):
            s = rand_date(a, b)
            # Saudi working week Sun-Thu; move weekend starts to Sunday
            while s.weekday() in (4, 5): s += timedelta(days=1)
            days = max(1, int(round(rng.gamma(2, avg_len / 2)))) if t != "Unexcused Absence" else 1
            if s.month in (1, 2, 12) and t == "Sick Leave" and rng.random() < 0.3: days += 1  # flu season
            abs_rows.append((e.EmployeeID, s, t, cat, days))
absence = pd.DataFrame(abs_rows, columns=["EmployeeID", "StartDate", "AbsenceType", "AbsenceCategory", "Days"])
absence = absence[absence.StartDate <= END].sort_values("StartDate").reset_index(drop=True)
absence.insert(0, "AbsenceID", [f"A{i + 1:06d}" for i in range(len(absence))])

# ---------------- Training ----------------
courses = pd.DataFrame([
    ("C01", "Forklift Safety Certification", "Safety", "External", 16, 1800, "Yes"),
    ("C02", "Working at Heights", "Safety", "External", 8, 950, "Yes"),
    ("C03", "Fire Safety & First Aid", "Safety", "Internal", 8, 300, "No"),
    ("C04", "Lean Manufacturing Basics", "Technical", "External", 24, 3200, "Yes"),
    ("C05", "PLC Programming", "Technical", "External", 40, 6500, "Yes"),
    ("C06", "Preventive Maintenance", "Technical", "Internal", 16, 600, "No"),
    ("C07", "ISO 9001 Awareness", "Compliance", "Internal", 6, 250, "No"),
    ("C08", "Anti-Bribery & Code of Conduct", "Compliance", "Online", 2, 80, "No"),
    ("C09", "Leading Teams (Supervisors)", "Leadership", "External", 24, 5200, "Yes"),
    ("C10", "Strategic Leadership Program", "Leadership", "External", 40, 14500, "Yes"),
    ("C11", "Excel for Business", "Digital", "Online", 12, 700, "Yes"),
    ("C12", "Power BI Fundamentals", "Digital", "External", 16, 2400, "Yes"),
    ("C13", "SAP S/4HANA End User", "Digital", "Internal", 12, 500, "No"),
    ("C14", "Business English", "Soft Skills", "External", 30, 2600, "Yes"),
    ("C15", "Customer Service Excellence", "Soft Skills", "Online", 6, 350, "No"),
], columns=["CourseID", "CourseName", "Category", "DeliveryType", "DurationHours", "CostPerSeat", "HRDFEligible"])
ops = {"D01", "D02", "D03", "D04", "D05", "D11"}
tr_rows = []
for _, e in emp.iterrows():
    a = max(e.HireDate, START); b = e.TerminationDate if pd.notna(e.TerminationDate) else END
    yrs = (b - a).days / 365.25
    if yrs <= 0: continue
    n = rng.poisson(2.1 * yrs * (1.15 if e.NationalityGroup == "Saudi" else 1.0))
    for _ in range(n):
        if e.DepartmentID in ops:
            pool = ["C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", "C13", "C14"]
        else:
            pool = ["C07", "C08", "C11", "C12", "C13", "C14", "C15", "C03"]
        if e._lvl >= 4: pool = pool + ["C09", "C09", "C10"]
        c = courses.set_index("CourseID").loc[rng.choice(pool)]
        dt = rand_date(a, b)
        status = rng.choice(["Completed", "In Progress", "No-Show"], p=[0.86, 0.06, 0.08]) if dt > date(2025, 11, 1) \
            else rng.choice(["Completed", "No-Show"], p=[0.92, 0.08])
        hrs = c.DurationHours if status == "Completed" else (c.DurationHours // 2 if status == "In Progress" else 0)
        tr_rows.append((e.EmployeeID, c.name, dt, status, hrs, c.CostPerSeat))
training = pd.DataFrame(tr_rows, columns=["EmployeeID", "CourseID", "SessionDate", "Status", "HoursAttended", "Cost"])
training = training.sort_values("SessionDate").reset_index(drop=True)
training.insert(0, "TrainingID", [f"T{i + 1:06d}" for i in range(len(training))])

# ---------------- Write ----------------
emp_out = emp[["EmployeeID", "FullName", "Gender", "Nationality", "NationalityGroup", "BirthDate", "Age", "AgeBand",
               "HireDate", "TerminationDate", "Status", "ExitType", "ExitReason", "TenureYears", "TenureBand",
               "DepartmentID", "LocationID", "Grade", "JobTitle", "Education", "EmploymentType",
               "BasicSalary", "HousingAllowance", "TransportAllowance", "LastRating"]].copy()
emp_out["LastRating"] = emp_out.LastRating.astype("Int64")
os.makedirs(OUT, exist_ok=True)
emp_out.to_csv(f"{OUT}/employees.csv", index=False)
departments.drop(columns=["weight", "saudi_share"]).to_csv(f"{OUT}/departments.csv", index=False)
locations.drop(columns=["weight"]).to_csv(f"{OUT}/locations.csv", index=False)
levels.drop(columns=["base", "weight"]).to_csv(f"{OUT}/job_levels.csv", index=False)
payroll.to_csv(f"{OUT}/payroll.csv", index=False)
overtime.to_csv(f"{OUT}/overtime.csv", index=False)
absence.to_csv(f"{OUT}/absence.csv", index=False)
courses.to_csv(f"{OUT}/courses.csv", index=False)
training.to_csv(f"{OUT}/training.csv", index=False)
perf.to_csv(f"{OUT}/performance.csv", index=False)
for f in sorted(os.listdir(OUT)):
    print(f"{f:20s} {len(pd.read_csv(os.path.join(OUT, f))):>7,} rows")
