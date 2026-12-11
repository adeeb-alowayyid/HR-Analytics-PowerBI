# DAX Measures Catalogue

All **47** measures live in the `_Measures` table, organised in display folders.

## 1. Workforce

### Headcount
Active employees as of the last date in the current filter context.  
Format: `#,0`

```dax
Headcount =
VAR _AsOf = MAX ( 'Date'[Date] )
RETURN
    CALCULATE (
        COUNTROWS ( Employees ),
        Employees[HireDate] <= _AsOf,
        OR ( ISBLANK ( Employees[TerminationDate] ), Employees[TerminationDate] > _AsOf )
    )
```

### Headcount PY
Headcount at the same point last year.  
Format: `#,0`

```dax
Headcount PY =
CALCULATE ( [Headcount], DATEADD ( 'Date'[Date], -1, YEAR ) )
```

### Headcount YoY %
Year-over-year change in headcount.  
Format: `0.0%`

```dax
Headcount YoY % =
VAR _PY = [Headcount PY]
RETURN IF ( NOT ISBLANK ( _PY ), DIVIDE ( [Headcount] - _PY, _PY ) )
```

### Avg Headcount
Average of month-end headcount across the months in context (denominator for rates).  
Format: `#,0`

```dax
Avg Headcount =
AVERAGEX ( VALUES ( 'Date'[Year Month Key] ), [Headcount] )
```

### New Hires
Employees whose hire date falls in the selected period.  
Format: `#,0`

```dax
New Hires =
CALCULATE ( COUNTROWS ( Employees ), TREATAS ( VALUES ( 'Date'[Date] ), Employees[HireDate] ) )
```

### Net Headcount Change
New hires minus terminations.  
Format: `+#,0;-#,0;0`

```dax
Net Headcount Change =
[New Hires] - [Terminations]
```

### Saudi Headcount
Active Saudi employees.  
Format: `#,0`

```dax
Saudi Headcount =
CALCULATE ( [Headcount], KEEPFILTERS ( Employees[NationalityGroup] = "Saudi" ) )
```

### Saudization %
Share of Saudi nationals in the active workforce (Nitaqat).  
Format: `0.0%`

```dax
Saudization % =
DIVIDE ( [Saudi Headcount], [Headcount] )
```

### Saudization Target %
Illustrative Nitaqat target used as a reference line.  
Format: `0.0%`

```dax
Saudization Target % =
0.45
```

### Female %
Share of female employees in the active workforce.  
Format: `0.0%`

```dax
Female % =
DIVIDE ( CALCULATE ( [Headcount], KEEPFILTERS ( Employees[Gender] = "Female" ) ), [Headcount] )
```

### Avg Age
Average age of active employees as of the period end.  
Format: `0.0`

```dax
Avg Age =
VAR _AsOf = MAX ( 'Date'[Date] )
RETURN
    AVERAGEX (
        FILTER (
            Employees,
            Employees[HireDate] <= _AsOf
                && ( ISBLANK ( Employees[TerminationDate] ) || Employees[TerminationDate] > _AsOf )
        ),
        DATEDIFF ( Employees[BirthDate], _AsOf, DAY ) / 365.25
    )
```

### Avg Tenure (Yrs)
Average years of service of active employees as of the period end.  
Format: `0.0`

```dax
Avg Tenure (Yrs) =
VAR _AsOf = MAX ( 'Date'[Date] )
RETURN
    AVERAGEX (
        FILTER (
            Employees,
            Employees[HireDate] <= _AsOf
                && ( ISBLANK ( Employees[TerminationDate] ) || Employees[TerminationDate] > _AsOf )
        ),
        DATEDIFF ( Employees[HireDate], _AsOf, DAY ) / 365.25
    )
```

## 2. Attrition

### Terminations
Employees whose termination date falls in the selected period.  
Format: `#,0`

```dax
Terminations =
CALCULATE ( COUNTROWS ( Employees ), TREATAS ( VALUES ( 'Date'[Date] ), Employees[TerminationDate] ) )
```

### Voluntary Terminations
Resignations.  
Format: `#,0`

```dax
Voluntary Terminations =
CALCULATE ( [Terminations], KEEPFILTERS ( Employees[ExitType] = "Voluntary" ) )
```

### Involuntary Terminations
Company-initiated exits.  
Format: `#,0`

```dax
Involuntary Terminations =
CALCULATE ( [Terminations], KEEPFILTERS ( Employees[ExitType] = "Involuntary" ) )
```

### Turnover Rate %
Terminations / average headcount for the selected period.  
Format: `0.0%`

```dax
Turnover Rate % =
DIVIDE ( [Terminations], [Avg Headcount] )
```

### Voluntary Turnover %
Voluntary terminations / average headcount.  
Format: `0.0%`

```dax
Voluntary Turnover % =
DIVIDE ( [Voluntary Terminations], [Avg Headcount] )
```

### Annualized Turnover %
Turnover scaled to 12 months - comparable across months, quarters and years.  
Format: `0.0%`

```dax
Annualized Turnover % =
VAR _Months = DISTINCTCOUNT ( 'Date'[Year Month Key] )
RETURN DIVIDE ( [Terminations], [Avg Headcount] ) * DIVIDE ( 12, _Months )
```

### Turnover Rate % PY
Turnover rate for the same period last year.  
Format: `0.0%`

```dax
Turnover Rate % PY =
CALCULATE ( [Turnover Rate %], DATEADD ( 'Date'[Date], -1, YEAR ) )
```

### Regretted Leavers
Voluntary leavers whose last rating was 4 or 5.  
Format: `#,0`

```dax
Regretted Leavers =
CALCULATE ( [Voluntary Terminations], KEEPFILTERS ( Employees[LastRating] >= 4 ) )
```

### Regretted Attrition %
Share of all exits that were regretted (high performers resigning).  
Format: `0.0%`

```dax
Regretted Attrition % =
DIVIDE ( [Regretted Leavers], [Terminations] )
```

### Early Leavers (<1 Yr)
Exits within the first year of service.  
Format: `#,0`

```dax
Early Leavers (<1 Yr) =
CALCULATE ( [Terminations], KEEPFILTERS ( Employees[TenureBand] = "< 1 yr" ) )
```

### Early Attrition %
Share of exits that happened within the first year.  
Format: `0.0%`

```dax
Early Attrition % =
DIVIDE ( [Early Leavers (<1 Yr)], [Terminations] )
```

## 3. Absence

### Unplanned Absence Days
Sick, emergency and unexcused absence days.  
Format: `#,0`

```dax
Unplanned Absence Days =
CALCULATE ( SUM ( Absence[Days] ), KEEPFILTERS ( Absence[AbsenceCategory] = "Unplanned" ) )
```

### Total Leave Days
All absence and leave days (planned + unplanned).  
Format: `#,0`

```dax
Total Leave Days =
SUM ( Absence[Days] )
```

### Absence Occurrences
Number of unplanned absence spells.  
Format: `#,0`

```dax
Absence Occurrences =
CALCULATE ( COUNTROWS ( Absence ), KEEPFILTERS ( Absence[AbsenceCategory] = "Unplanned" ) )
```

### Workdays
Working days (Sun-Thu) in the selected period.  
Format: `#,0`

```dax
Workdays =
CALCULATE ( COUNTROWS ( 'Date' ), 'Date'[Is Workday] = TRUE () )
```

### Absence Rate %
Unplanned absence days / (average headcount x workdays).  
Format: `0.00%`

```dax
Absence Rate % =
DIVIDE ( [Unplanned Absence Days], [Avg Headcount] * [Workdays] )
```

### Absence Days per Employee
Unplanned absence days per average employee.  
Format: `0.0`

```dax
Absence Days per Employee =
DIVIDE ( [Unplanned Absence Days], [Avg Headcount] )
```

## 4. Compensation & Overtime

### Payroll Cost
Gross pay (basic + housing + transport) in SAR.  
Format: `#,0`

```dax
Payroll Cost =
SUM ( Payroll[GrossPay] )
```

### GOSI Employer Cost
Employer social-insurance contributions in SAR.  
Format: `#,0`

```dax
GOSI Employer Cost =
SUM ( Payroll[GOSIEmployerCost] )
```

### OT Hours
Overtime hours worked.  
Format: `#,0`

```dax
OT Hours =
SUM ( Overtime[OTHours] )
```

### OT Cost
Overtime cost in SAR (hourly basic wage + 50%, per Saudi Labour Law).  
Format: `#,0`

```dax
OT Cost =
SUM ( Overtime[OTCost] )
```

### OT % of Payroll
Overtime cost as a share of gross payroll.  
Format: `0.0%`

```dax
OT % of Payroll =
DIVIDE ( [OT Cost], [Payroll Cost] )
```

### OT Hours per Employee
Overtime hours per average employee.  
Format: `0.0`

```dax
OT Hours per Employee =
DIVIDE ( [OT Hours], [Avg Headcount] )
```

### Total Workforce Cost
Payroll + GOSI + overtime in SAR.  
Format: `#,0`

```dax
Total Workforce Cost =
[Payroll Cost] + [GOSI Employer Cost] + [OT Cost]
```

### Avg Monthly Gross Pay
Average gross pay per employee-month in SAR.  
Format: `#,0`

```dax
Avg Monthly Gross Pay =
DIVIDE ( [Payroll Cost], COUNTROWS ( Payroll ) )
```

## 5. Training

### Training Hours
Training hours attended.  
Format: `#,0`

```dax
Training Hours =
SUM ( Training[HoursAttended] )
```

### Training Cost
Training spend in SAR.  
Format: `#,0`

```dax
Training Cost =
SUM ( Training[Cost] )
```

### HRDF Eligible Cost
Training spend on HRDF-eligible courses (potential subsidy claims).  
Format: `#,0`

```dax
HRDF Eligible Cost =
CALCULATE ( [Training Cost], KEEPFILTERS ( Courses[HRDFEligible] = "Yes" ) )
```

### Training Hours per Employee
Training hours per average employee.  
Format: `0.0`

```dax
Training Hours per Employee =
DIVIDE ( [Training Hours], [Avg Headcount] )
```

### Employees Trained
Distinct employees who completed at least one course.  
Format: `#,0`

```dax
Employees Trained =
CALCULATE ( DISTINCTCOUNT ( Training[EmployeeID] ), KEEPFILTERS ( Training[Status] = "Completed" ) )
```

### Completion Rate %
Completed enrolments / all enrolments.  
Format: `0.0%`

```dax
Completion Rate % =
DIVIDE (
    CALCULATE ( COUNTROWS ( Training ), KEEPFILTERS ( Training[Status] = "Completed" ) ),
    COUNTROWS ( Training )
)
```

## 6. Performance

### Reviews
Number of performance reviews.  
Format: `#,0`

```dax
Reviews =
COUNTROWS ( Performance )
```

### Avg Rating
Average performance rating (1-5).  
Format: `0.00`

```dax
Avg Rating =
AVERAGE ( Performance[Rating] )
```

### High Performers %
Share of reviews rated 4 or 5.  
Format: `0.0%`

```dax
High Performers % =
DIVIDE ( CALCULATE ( [Reviews], KEEPFILTERS ( Performance[Rating] >= 4 ) ), [Reviews] )
```

### Low Performers %
Share of reviews rated 1 or 2.  
Format: `0.0%`

```dax
Low Performers % =
DIVIDE ( CALCULATE ( [Reviews], KEEPFILTERS ( Performance[Rating] <= 2 ) ), [Reviews] )
```
