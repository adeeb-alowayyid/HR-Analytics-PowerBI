# Data Dictionary

Source files live in `/data` (CSV, UTF-8). All data is synthetic.

## Employees  (`employees.csv`)
Employee master (one row per employee, incl. leavers).

| Column | Type |
|---|---|
| EmployeeID | text |
| FullName | text |
| Gender | text |
| Nationality | text |
| NationalityGroup | text |
| BirthDate | date |
| Age | int |
| AgeBand | text |
| HireDate | date |
| TerminationDate | date |
| Status | text |
| ExitType | text |
| ExitReason | text |
| TenureYears | num |
| TenureBand | text |
| DepartmentID | text |
| LocationID | text |
| Grade | text |
| JobTitle | text |
| Education | text |
| EmploymentType | text |
| BasicSalary | num |
| HousingAllowance | num |
| TransportAllowance | num |
| LastRating | int |
| AgeBandOrder | int (added in Power Query) |
| TenureBandOrder | int (added in Power Query) |

## Departments  (`departments.csv`)
Department dimension.

| Column | Type |
|---|---|
| DepartmentID | text |
| Department | text |
| Division | text |

## Locations  (`locations.csv`)
Work locations / sites.

| Column | Type |
|---|---|
| LocationID | text |
| Site | text |
| City | text |
| Region | text |

## Job Levels  (`job_levels.csv`)
Grade / job level dimension.

| Column | Type |
|---|---|
| Grade | text |
| JobLevel | text |
| LevelOrder | int |

## Courses  (`courses.csv`)
Training course catalogue.

| Column | Type |
|---|---|
| CourseID | text |
| CourseName | text |
| Category | text |
| DeliveryType | text |
| DurationHours | int |
| CostPerSeat | num |
| HRDFEligible | text |

## Payroll  (`payroll.csv`)
Monthly payroll per employee (fact).

| Column | Type |
|---|---|
| EmployeeID | text |
| PayMonth | date |
| BasicSalary | num |
| HousingAllowance | num |
| TransportAllowance | num |
| GrossPay | num |
| GOSIEmployerCost | num |

## Overtime  (`overtime.csv`)
Monthly overtime hours and cost per employee (fact).

| Column | Type |
|---|---|
| EmployeeID | text |
| OTMonth | date |
| OTHours | num |
| OTCost | num |

## Absence  (`absence.csv`)
Absence / leave events (fact).

| Column | Type |
|---|---|
| AbsenceID | text |
| EmployeeID | text |
| StartDate | date |
| AbsenceType | text |
| AbsenceCategory | text |
| Days | int |

## Training  (`training.csv`)
Training attendance records (fact).

| Column | Type |
|---|---|
| TrainingID | text |
| EmployeeID | text |
| CourseID | text |
| SessionDate | date |
| Status | text |
| HoursAttended | int |
| Cost | num |

## Performance  (`performance.csv`)
Annual performance review ratings (fact).

| Column | Type |
|---|---|
| EmployeeID | text |
| ReviewYear | int |
| ReviewDate | date |
| Rating | int |
| RatingLabel | text |

## Date (generated in Power Query)
| Column | Type |
|---|---|
| Date | date |
| Year | int |
| Month Number | int |
| Month | text |
| Year Month | text |
| Year Month Key | int |
| Month Start | date |
| Quarter | text |
| Year Quarter | text |
| Day Name | text |
| Is Workday | bool |
