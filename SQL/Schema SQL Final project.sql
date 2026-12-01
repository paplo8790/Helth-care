/* =====================================================================
   Star Schema built from the existing table: Hospital_DB.hospital_patients
   (data already loaded - no LOAD DATA needed here)
   ===================================================================== */
USE Hospital_DB;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS fact_admissions;
DROP TABLE IF EXISTS dim_patient;
DROP TABLE IF EXISTS dim_doctor;
DROP TABLE IF EXISTS dim_hospital;
DROP TABLE IF EXISTS dim_insurance;
DROP TABLE IF EXISTS dim_condition;
DROP TABLE IF EXISTS dim_medication;
DROP TABLE IF EXISTS dim_admissiontype;
DROP TABLE IF EXISTS dim_date;
SET FOREIGN_KEY_CHECKS = 1;

-- ---------------------------------------------------------------------
-- Dimensions
-- ---------------------------------------------------------------------
CREATE TABLE dim_patient (
  patient_key INT AUTO_INCREMENT PRIMARY KEY,
  name        VARCHAR(100),
  age         INT,
  gender      VARCHAR(20),
  blood_type  VARCHAR(10),
  UNIQUE KEY uq_patient (name, age, gender, blood_type)
);

CREATE TABLE dim_doctor (
  doctor_key  INT AUTO_INCREMENT PRIMARY KEY,
  doctor_name VARCHAR(100),
  UNIQUE KEY uq_doctor (doctor_name)
);

CREATE TABLE dim_hospital (
  hospital_key  INT AUTO_INCREMENT PRIMARY KEY,
  hospital_name VARCHAR(150),
  UNIQUE KEY uq_hospital (hospital_name)
);

CREATE TABLE dim_insurance (
  insurance_key INT AUTO_INCREMENT PRIMARY KEY,
  provider_name VARCHAR(100),
  UNIQUE KEY uq_insurance (provider_name)
);

CREATE TABLE dim_condition (
  condition_key     INT AUTO_INCREMENT PRIMARY KEY,
  medical_condition VARCHAR(100),
  UNIQUE KEY uq_condition (medical_condition)
);

CREATE TABLE dim_medication (
  medication_key INT AUTO_INCREMENT PRIMARY KEY,
  medication     VARCHAR(100),
  UNIQUE KEY uq_medication (medication)
);

CREATE TABLE dim_admissiontype (
  admission_type_key INT AUTO_INCREMENT PRIMARY KEY,
  admission_type     VARCHAR(50),
  UNIQUE KEY uq_admtype (admission_type)
);

CREATE TABLE dim_date (
  date_key   INT PRIMARY KEY,          -- yyyymmdd e.g. 20240131
  full_date  DATE,
  day        INT,
  month      INT,
  month_name VARCHAR(20),
  quarter    INT,
  year       INT,
  day_name   VARCHAR(20),
  UNIQUE KEY uq_full_date (full_date)
);

-- ---------------------------------------------------------------------
-- Fact
-- ---------------------------------------------------------------------
CREATE TABLE fact_admissions (
  admission_key      INT AUTO_INCREMENT PRIMARY KEY,
  patient_key        INT,
  doctor_key         INT,
  hospital_key       INT,
  insurance_key      INT,
  condition_key      INT,
  medication_key     INT,
  admission_type_key INT,
  admission_date_key INT,
  discharge_date_key INT,
  billing_amount     DECIMAL(12,2),
  duration_of_stay   INT,
  room_number        INT,
  test_results       VARCHAR(50),
  billing_category   VARCHAR(50),
  CONSTRAINT fk_fa_patient   FOREIGN KEY (patient_key)        REFERENCES dim_patient(patient_key),
  CONSTRAINT fk_fa_doctor    FOREIGN KEY (doctor_key)         REFERENCES dim_doctor(doctor_key),
  CONSTRAINT fk_fa_hospital  FOREIGN KEY (hospital_key)       REFERENCES dim_hospital(hospital_key),
  CONSTRAINT fk_fa_insurance FOREIGN KEY (insurance_key)      REFERENCES dim_insurance(insurance_key),
  CONSTRAINT fk_fa_condition FOREIGN KEY (condition_key)      REFERENCES dim_condition(condition_key),
  CONSTRAINT fk_fa_medic     FOREIGN KEY (medication_key)     REFERENCES dim_medication(medication_key),
  CONSTRAINT fk_fa_admtype   FOREIGN KEY (admission_type_key) REFERENCES dim_admissiontype(admission_type_key),
  CONSTRAINT fk_fa_admdate   FOREIGN KEY (admission_date_key) REFERENCES dim_date(date_key),
  CONSTRAINT fk_fa_disdate   FOREIGN KEY (discharge_date_key) REFERENCES dim_date(date_key)
);

-- ---------------------------------------------------------------------
-- Fill dimensions
-- ---------------------------------------------------------------------
INSERT INTO dim_patient (name, age, gender, blood_type)
SELECT DISTINCT Name, Age, Gender, Blood_Type FROM hospital_patients;

INSERT INTO dim_doctor (doctor_name)
SELECT DISTINCT Doctor FROM hospital_patients;

INSERT INTO dim_hospital (hospital_name)
SELECT DISTINCT Hospital FROM hospital_patients;

INSERT INTO dim_insurance (provider_name)
SELECT DISTINCT Insurance_Provider FROM hospital_patients;

INSERT INTO dim_condition (medical_condition)
SELECT DISTINCT Medical_Condition FROM hospital_patients;

INSERT INTO dim_medication (medication)
SELECT DISTINCT Medication FROM hospital_patients;

INSERT INTO dim_admissiontype (admission_type)
SELECT DISTINCT Admission_Type FROM hospital_patients;

-- Full calendar: first admission -> last discharge
SET SESSION cte_max_recursion_depth = 10000;

INSERT INTO dim_date (date_key, full_date, day, month, month_name, quarter, year, day_name)
WITH RECURSIVE cal (d) AS (
  SELECT (SELECT MIN(Date_of_Admission) FROM hospital_patients)
  UNION ALL
  SELECT d + INTERVAL 1 DAY
  FROM cal
  WHERE d < (SELECT MAX(Discharge_Date) FROM hospital_patients)
)
SELECT CAST(DATE_FORMAT(d, '%Y%m%d') AS UNSIGNED),
       d, DAY(d), MONTH(d), MONTHNAME(d), QUARTER(d), YEAR(d), DAYNAME(d)
FROM cal;

-- ---------------------------------------------------------------------
-- Fill fact
-- ---------------------------------------------------------------------
INSERT INTO fact_admissions
  (patient_key, doctor_key, hospital_key, insurance_key, condition_key,
   medication_key, admission_type_key, admission_date_key, discharge_date_key,
   billing_amount, duration_of_stay, room_number, test_results, billing_category)
SELECT p.patient_key,
       d.doctor_key,
       h.hospital_key,
       i.insurance_key,
       c.condition_key,
       m.medication_key,
       t.admission_type_key,
       CAST(DATE_FORMAT(s.Date_of_Admission, '%Y%m%d') AS UNSIGNED),
       CAST(DATE_FORMAT(s.Discharge_Date,    '%Y%m%d') AS UNSIGNED),
       s.Billing_Amount,
       s.Duration_of_Stay,
       s.Room_Number,
       s.Test_Results,
       s.Billing_Category
FROM hospital_patients s
JOIN dim_patient       p ON p.name = s.Name AND p.age = s.Age
                        AND p.gender = s.Gender AND p.blood_type = s.Blood_Type
JOIN dim_doctor        d ON d.doctor_name       = s.Doctor
JOIN dim_hospital      h ON h.hospital_name     = s.Hospital
JOIN dim_insurance     i ON i.provider_name     = s.Insurance_Provider
JOIN dim_condition     c ON c.medical_condition = s.Medical_Condition
JOIN dim_medication    m ON m.medication        = s.Medication
JOIN dim_admissiontype t ON t.admission_type    = s.Admission_Type;

-- ---------------------------------------------------------------------
-- Check (fact should equal the row count of hospital_patients)
-- ---------------------------------------------------------------------
SELECT 'hospital_patients' AS tbl, COUNT(*) AS rows_count FROM hospital_patients
UNION ALL SELECT 'fact_admissions',  COUNT(*) FROM fact_admissions
UNION ALL SELECT 'dim_patient',       COUNT(*) FROM dim_patient
UNION ALL SELECT 'dim_doctor',        COUNT(*) FROM dim_doctor
UNION ALL SELECT 'dim_hospital',      COUNT(*) FROM dim_hospital
UNION ALL SELECT 'dim_insurance',     COUNT(*) FROM dim_insurance
UNION ALL SELECT 'dim_condition',     COUNT(*) FROM dim_condition
UNION ALL SELECT 'dim_medication',    COUNT(*) FROM dim_medication
UNION ALL SELECT 'dim_admissiontype', COUNT(*) FROM dim_admissiontype
UNION ALL SELECT 'dim_date',          COUNT(*) FROM dim_date;

-- Diagram: Database > Reverse Engineer... > choose Hospital_DB