
SET GLOBAL local_infile = 1;

CREATE DATABASE IF NOT EXISTS Hospital_DB;

USE Hospital_DB;

DROP TABLE IF EXISTS hospital_patients;

CREATE TABLE hospital_patients (

    Name VARCHAR(100),
    Age INT,
    Gender VARCHAR(10),
    Blood_Type VARCHAR(5),
    Medical_Condition VARCHAR(50),
    Date_of_Admission DATE,
    Discharge_Date DATE,
    Duration_of_Stay INT,
    Doctor VARCHAR(100),
    Insurance_Provider VARCHAR(50),
    Billing_Amount DECIMAL(12,2),
    Billing_Category VARCHAR(20),
    Room_Number INT,
    Admission_Type VARCHAR(20),
    Medication VARCHAR(50),
    Test_Results VARCHAR(30),
    Hospital VARCHAR(150),
    Age_Group VARCHAR(20)

);

LOAD DATA LOCAL INFILE
'C:/Users/Maria/OneDrive/Desktop/Final project Depi.csv'

INTO TABLE hospital_patients
/* ===================================================================================================================== */
 USE Hospital_DB;

-- Clear old records before reloading
TRUNCATE TABLE hospital_patients;

-- Load CSV again
LOAD DATA LOCAL INFILE
'C:/Users/Maria/OneDrive/Desktop/Final project Depi.csv'

INTO TABLE hospital_patients

CHARACTER SET utf8mb4

FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'

LINES TERMINATED BY '\r\n'

IGNORE 1 ROWS

(
    Name,
    Age,
    Gender,
    Blood_Type,
    Medical_Condition,
    @Admission_Date,
    @Discharge_Date,
    Duration_of_Stay,
    Doctor,
    Insurance_Provider,
    Billing_Amount,
    Billing_Category,
    Room_Number,
    Admission_Type,
    Medication,
    Test_Results,
    Hospital,
    Age_Group
)

SET
    Date_of_Admission =
        STR_TO_DATE(TRIM(@Admission_Date), '%e/%c/%Y'),

    Discharge_Date =
        STR_TO_DATE(TRIM(@Discharge_Date), '%e/%c/%Y');


-- Check the loaded dates
SELECT
    Name,
    Date_of_Admission,
    Discharge_Date
FROM hospital_patients
LIMIT 10;


-- Check missing dates
SELECT
    COUNT(*) AS Total_Records,
    SUM(Date_of_Admission IS NULL) AS Missing_Admission_Dates,
    SUM(Discharge_Date IS NULL) AS Missing_Discharge_Dates
FROM hospital_patients;
