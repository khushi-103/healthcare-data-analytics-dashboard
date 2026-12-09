# Healthcare Data Analytics Dashboard

An end-to-end healthcare analytics project involving data cleaning using Python, database design and management using MySQL, exploratory data analysis using SQL and Python, and interactive dashboard development using Power BI.

## Business Problem

Hospitals generate large volumes of admission data, but raw records give no clear view of condition patterns, admissions, hospitalization duration, test results and billing. This project turns that data into insights for decision-making.

## Objectives

- Analyze medical-condition and demographic patterns in admission records
- Understand admission trends and admission types
- Analyze hospitalization duration using Length of Stay (LOS)
- Examine test-result patterns across medical conditions
- Analyze billing patterns
- Deliver an interactive Power BI dashboard

## Workflow

Raw CSV -> Cleaning (Python) -> Normalised MySQL tables -> SQL validation and feature engineering -> Final analytical table -> EDA -> Power BI dashboard

## Data Preparation

| Step                                          | Records |
| --------------------------------------------- | ------- |
| Raw dataset (15 columns)                      | 55,500  |
| Duplicate rows removed                        | -534    |
| Records with negative billing amounts removed | -106    |
| Final analytical dataset                      | 54,860  |

- Dates converted to datetime.
- Data normalised into 4 MySQL tables: patients, hospitals, doctors, admissions.
- Referential integrity checks found 0 orphaned records.
- Final table `final_healthcare_analytical` (17 columns) built with a SQL CTE, adding LengthOfStay (DATEDIFF of discharge and admission dates) and AgeGroup (Child, Teen, Adult, Middle-Aged, Senior).
- Ingestion script includes logging (see `logs/`).

### Note on patient_id

The source dataset does not contain a patient identifier. A surrogate `patient_id` was generated using unique combinations of Name, Age, Gender and Blood Type. Since each admission record received its own key, it functions as a record-level identifier rather than a verified patient identifier. The dashboard therefore reports admissions (records), not unique patients.

## Key Findings

- The six conditions are evenly spread across admissions (16.5% to 16.8% each).
- Average age at admission is about 51.5. Middle-Aged and Senior age groups account for most admissions across every condition.
- Average LOS is about 15.5 days (range 1 to 30) and barely differs by admission type or condition.
- Admission types and test results (Normal / Abnormal / Inconclusive) are spread evenly, about one third each; 33.54% of tests are abnormal.
- Average billing is about $25.6K per admission and is similar across conditions and admission types ($24.9K to $26.1K in the SQL summary).
- Monthly admissions are steady with no clear seasonal spikes; the dip at the end of 2024 in the EDA timeline likely reflects incomplete data.

## Dashboard (Power BI)

**Home:** project overview with navigation buttons to the Trends and Admission pages.

**Trends page ("Patients Trends and Patterns")**

- KPIs: Avg Age, Top Condition, Abnormal Test %
- Visuals: Top Medical Conditions, Condition Distribution by Gender, Test Result Distribution, Disease Distribution By Age Group, Condition-wise Test Outcomes

**Admission page ("Admissions and Hospitalization")**

- KPIs: Avg LOS, Total Admission, Avg Billing Amount
- Visuals: Admission Type Distribution, Monthly Admission Trends, Average Length of Stay by Admission Type, Average Billing Amount by Condition

Filters on both pages: Condition, Year, Admission Type, Age Group

Custom DAX measures: Top Condition, Abnormal Test Result %

### Screenshots

![Home](images/dashboard/home.png)
![Trends](images/dashboard/trends.png)
![Admission](images/dashboard/admissions.png)

## Data Limitations

- No original patient ID: patient_id is a generated key, so unique patients and repeat admissions cannot be identified. All counts are admission records.
- Hospital and doctor names are almost all unique (39,815 hospitals, 40,276 doctors across 54,860 admissions), so hospital and doctor workload comparisons are not meaningful and were excluded from the dashboard.
- Values are very uniform across conditions, admission types and test results, so few strong differences stand out. The analysis reports this rather than forcing patterns.
- Data for late 2024 appears incomplete, so the end-of-period dip should not be read as a real decline.
- Name casing is inconsistent in the source (for example "DAvId muNoZ"); names were not used for analysis.

## Tech Stack

Python (Pandas, Matplotlib, Seaborn), SQLAlchemy, PyMySQL, MySQL, Jupyter Notebook, Power BI, DAX

## Repository Structure

```
Healthcare-Data-Analytics/
├── README.md
├── requirements.txt
├── .gitignore
├── data/            - raw dataset (healthcare_dataset.csv)
├── src/             - ingestion.py (cleaning and MySQL loading pipeline)
├── notebooks/       - data_preparation, EDA1 (SQL validation), EDA2 (exploratory analysis)
├── dashboard/       - dashboard.pbix (Power BI)
├── images/          - EDA charts and dashboard screenshots
├── assets/          - navigation icons/logos used in the dashboard
├── logs/            - pipeline logs
└── report/          - project report
```

## How to Run

1. Clone the repository and install dependencies:
   `pip install -r requirements.txt`
2. Create a MySQL database named `healthcare_db`.
3. Make sure `healthcare_dataset.csv` is in the `data/` folder and the `logs/` folder exists.
4. Set your own MySQL credentials in the connection string in `src/ingestion.py`, then run:
   `python src/ingestion.py`
5. Run the notebooks in order: data_preparation, EDA1, EDA2.
6. Open `dashboard/dashboard.pbix` in Power BI Desktop and refresh the data source.

## Future Scope

Predictive modelling (for example, LOS or admission-type prediction) on the prepared analytical dataset.
