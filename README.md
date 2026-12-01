# 🏥 Healthcare Analytics

## 📌 Project Overview

Healthcare Analytics is a comprehensive data analysis project focused on exploring healthcare operations, patient demographics, medical conditions, hospital performance, and financial activities.

The project aims to transform raw healthcare data into meaningful insights through data cleaning, data preparation, data modeling, exploratory data analysis, and interactive dashboard development.

By analyzing patient records, admission patterns, medical conditions, billing information, and insurance providers, the project seeks to identify trends, evaluate healthcare performance, and support data-driven decision-making.

## 🎯 Project Objectives

- Analyze patient demographics, including age and gender distribution.
- Explore medical conditions and their distribution across patients.
- Evaluate hospital performance and patient admission patterns.
- Analyze healthcare billing and financial trends.
- Examine insurance providers and their contribution to healthcare costs.
- Investigate admission types and length of hospital stays.
- Identify patterns and relationships between medical and financial indicators.
- Generate meaningful insights and business recommendations to support better healthcare management.

## 📂 Dataset

**Dataset Name:** Healthcare Dataset

**Source:** Kaggle

**Original Dataset:** 54,966 Records

**Working Sample:** 5,000 Records

**Number of Columns:** 18

The dataset contains healthcare-related information covering patient demographics, medical conditions, hospital admissions, treatment details, billing amounts, insurance providers, and test results.

### Dataset Features

- Patient Information: Name, Age, Gender, Blood Type.
- Medical Information: Medical Condition, Medication, Test Results.
- Admission Information: Date of Admission, Discharge Date, Admission Type, Duration of Stay.
- Financial Information: Billing Amount, Billing Category, Insurance Provider.
- Hospital Information: Hospital, Doctor, Room Number.
- Age Classification: Age Group.

A representative sample of 5,000 records was created using Stratified Random Sampling to maintain the proportional distribution of Medical Condition and Admission Type.

## 🔍 Project Scope

The analysis covers the following areas:

1. **Patient Demographics Analysis:** Understanding patient distribution by age, gender, and age groups.
2. **Medical Conditions Analysis:** Exploring the prevalence of different medical conditions.
3. **Hospital Performance Analysis:** Examining hospital-related records and operational indicators.
4. **Admission Type Analysis:** Comparing Elective, Urgent, and Emergency admissions.
5. **Financial Analysis:** Evaluating billing amounts, billing categories, and healthcare costs.
6. **Insurance Analysis:** Comparing insurance providers and their financial contributions.
7. **Length of Stay Analysis:** Investigating hospital stay duration and its relationship with medical conditions.
8. **Medication Analysis:** Exploring medication distribution across patient records.
9. **Test Results Analysis:** Examining Normal, Abnormal, and Inconclusive test results.

## 📊 Key Performance Indicators (KPIs)

The project focuses on the following performance indicators:

| KPI | Description |
|---|---|
| Total Patient Records | Total number of healthcare records |
| Total Hospitals | Number of distinct hospital names |
| Average Age | Average patient age |
| Average Length of Stay | Average hospital stay duration |
| Total Billing Amount | Overall healthcare billing |
| Average Billing Amount | Average cost per record |
| Emergency Admission Rate | Percentage of emergency admissions |
| Abnormal Test Results Rate | Percentage of abnormal test results |

## 💡 Key Insights & Business Recommendations

Based on the analysis of the original dataset, several important patterns were identified.

### 1. Medical Conditions & Healthcare Costs

- Cancer has the highest average billing amount at approximately 31,100.51.
- Cancer records also have the highest average length of stay at approximately 10.99 days.
- Hypertension represents the largest medical condition category, accounting for approximately 24.14% of records.

**Recommendation:** Further investigate the cost and length-of-stay patterns associated with different medical conditions to support resource planning.

### 2. Admission Type & Financial Performance

- Elective admissions account for approximately 49.95% of records.
- Emergency admissions account for approximately 21.01%.
- Emergency admissions have a higher average billing amount (25,570.19) compared with Elective admissions (17,898.17).
- Emergency admissions also have a longer average stay.

**Recommendation:** Examine emergency admission patterns and resource utilization to identify opportunities for improving operational efficiency.

### 3. Test Results & Length of Stay

- Abnormal test results represent approximately 34.02% of records.
- Records with abnormal results have an average stay of 8.70 days.
- Records with normal results have an average stay of 7.91 days.

**Recommendation:** Explore the relationship between test outcomes, admission types, and hospital stay duration.

### 4. Insurance Provider Analysis

- Cigna represents approximately 30.07% of all records.
- Medicare represents approximately 24.19%.
- Cigna also has the largest total billing contribution among the insurance providers.

**Recommendation:** Compare insurance providers using patient volume, average billing, and total billing to better understand financial distribution.

### 5. Financial Overview

- Total Billing Amount: Approximately 1.145 billion.
- Average Billing Amount: Approximately 20,835.91.
- Average Length of Stay: Approximately 8.22 days.

**Recommendation:** Monitor billing distribution and length-of-stay patterns to identify areas requiring further financial and operational investigation.

*Note: These findings describe patterns within the available dataset. They do not establish causal relationships or clinical conclusions.*

## 🛠️ Tools & Technologies

The project uses the following technologies:

| Tool | Purpose |
|---|---|
| Microsoft Excel | Data analysis and reporting |
| Power Query | Data cleaning and transformation |
| SQL | Database creation, querying, and data modeling |
| Python | Data preprocessing and exploratory analysis |
| Power BI | Interactive dashboards and visualization |
| Tableau | Data visualization and dashboard development |
| Streamlit | Interactive analytical web application |

## ⚙️ Project Workflow

The project follows a structured data analysis workflow:

1. **Data Understanding:** Exploring the dataset structure, variables, and data types.
2. **Data Cleaning:** Handling missing values, duplicates, inconsistencies, and outliers.
3. **Data Preparation:** Standardizing formats, transforming variables, and validating data.
4. **Data Modeling:** Building Fact and Dimension tables using a Star Schema.
5. **Exploratory Data Analysis (EDA):** Discovering trends, distributions, and relationships.
6. **KPI Development:** Defining and calculating relevant healthcare performance indicators.
7. **Dashboard Development:** Building interactive dashboards using Excel, Power BI, Tableau, and Streamlit.
8. **Insights & Recommendations:** Translating analytical findings into meaningful recommendations.

## 🗄️ Data Modeling

A Star Schema approach was used to organize the healthcare data and support efficient analytical queries.

The model includes a central Fact Table connected to relevant Dimension Tables, including:

- Dim_Patient
- Dim_Hospital
- Dim_Doctor
- Dim_Date
- Dim_Insurance
- Dim_Medical_Condition

The model supports multidimensional analysis of patient records, hospital admissions, medical conditions, and financial indicators.

## 👥 Team Members

**Team Name:** Healthcare Analytics Team

| Team Member | Role |
|---|---|
| Ahmed Hany | Team Leader |
| Maria Fayez | Team Member |
| Soty Nabih | Team Member |
| Ahmed Mohamed | Team Member |

## 👨‍🏫 Instructor

**Dr. Amal Mahmoud**

## 📅 Work Plan

| Phase | Activities |
|---|---|
| Phase 1 | Dataset Exploration & Understanding |
| Phase 2 | Data Cleaning & Preparation |
| Phase 3 | Data Modeling & SQL Analysis |
| Phase 4 | Exploratory Data Analysis |
| Phase 5 | KPI Development & Dashboard Creation |
| Phase 6 | Insights, Recommendations & Final Presentation |

## 📁 Project Structure

```text
Healthcare-Analytics/
│
├── Dataset/
│   ├── healthcare_sample_5000.csv
│   └── README.md
│
├── Excel/
│   ├── Analysis.xlsx
│   └── Dashboard.xlsx
│
├── SQL/
│   ├── Database_Creation.sql
│   ├── Data_Modeling.sql
│   └── Analysis_Queries.sql
│
├── Python/
│   ├── Data_Cleaning.ipynb
│   └── Exploratory_Data_Analysis.ipynb
│
├── Power-BI/
│   └── Healthcare_Dashboard.pbix
│
├── Tableau/
│   └── Healthcare_Dashboard.twbx
│
├── Streamlit/
│   ├── app.py
│   └── requirements.txt
│
├── Documentation/
│   ├── Project_Documentation.pdf
│   └── Project_Insights.md
│
└── README.md
```

---

**Healthcare Analytics | Turning Healthcare Data into Meaningful Insights.**
