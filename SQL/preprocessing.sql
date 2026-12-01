/* =====================================================================
   Preprocessing / Data Cleaning for Hospital_DB.hospital_patients
   Run BEFORE building the star schema (then re-run the star script).
   ===================================================================== */
USE Hospital_DB;
SET SQL_SAFE_UPDATES = 0;

-- Safety backup (one time)
DROP TABLE IF EXISTS hospital_patients_backup;
CREATE TABLE hospital_patients_backup AS SELECT * FROM hospital_patients;

/* =====================================================================
   PART 1: CHECKS BEFORE CLEANING
   ===================================================================== */

-- 1.1 NULLs in every column
SELECT
  COUNT(*)                                   AS total_rows,
  SUM(Name IS NULL)               AS null_name,
  SUM(Age IS NULL)                AS null_age,
  SUM(Gender IS NULL)             AS null_gender,
  SUM(Blood_Type IS NULL)         AS null_blood,
  SUM(Medical_Condition IS NULL)  AS null_condition,
  SUM(Date_of_Admission IS NULL)  AS null_adm_date,
  SUM(Discharge_Date IS NULL)     AS null_dis_date,
  SUM(Duration_of_Stay IS NULL)   AS null_duration,
  SUM(Doctor IS NULL)             AS null_doctor,
  SUM(Insurance_Provider IS NULL) AS null_insurance,
  SUM(Billing_Amount IS NULL)     AS null_billing,
  SUM(Billing_Category IS NULL)   AS null_bill_cat,
  SUM(Room_Number IS NULL)        AS null_room,
  SUM(Admission_Type IS NULL)     AS null_adm_type,
  SUM(Medication IS NULL)         AS null_medication,
  SUM(Test_Results IS NULL)       AS null_test,
  SUM(Hospital IS NULL)           AS null_hospital,
  SUM(Age_Group IS NULL)          AS null_age_group
FROM hospital_patients;

-- 1.2 Empty strings / spaces only
SELECT SUM(TRIM(Name)='') AS empty_name, SUM(TRIM(Doctor)='') AS empty_doctor,
       SUM(TRIM(Hospital)='') AS empty_hospital, SUM(TRIM(Insurance_Provider)='') AS empty_insurance
FROM hospital_patients;

-- 1.3 Names with extra spaces (leading/trailing/double)
SELECT SUM(Name     <> TRIM(REGEXP_REPLACE(Name,     '\\s+', ' '))) AS bad_spaces_name,
       SUM(Doctor   <> TRIM(REGEXP_REPLACE(Doctor,   '\\s+', ' '))) AS bad_spaces_doctor,
       SUM(Hospital <> TRIM(REGEXP_REPLACE(Hospital, '\\s+', ' '))) AS bad_spaces_hospital
FROM hospital_patients;

-- 1.4 Doctor format (should be "Dr. Firstname Lastname")
SELECT COUNT(*) AS doctor_without_space_after_dr
FROM hospital_patients WHERE Doctor REGEXP '^Dr\\.[^ ]';

-- 1.5 Case problems: names that are ALL CAPS or all lowercase
SELECT COUNT(*) AS name_case_problems
FROM hospital_patients
WHERE BINARY Name = BINARY UPPER(Name) OR BINARY Name = BINARY LOWER(Name);

-- 1.6 Fully duplicated rows
SELECT COUNT(*) AS duplicate_rows FROM (
  SELECT 1 FROM hospital_patients
  GROUP BY Name, Age, Gender, Blood_Type, Medical_Condition, Date_of_Admission,
           Discharge_Date, Duration_of_Stay, Doctor, Insurance_Provider, Billing_Amount,
           Billing_Category, Room_Number, Admission_Type, Medication, Test_Results, Hospital
  HAVING COUNT(*) > 1
) d;

-- 1.7 Invalid values
SELECT
  SUM(Age < 0 OR Age > 120)                              AS bad_age,
  SUM(Billing_Amount <= 0)                               AS bad_billing,
  SUM(Discharge_Date < Date_of_Admission)                AS discharge_before_admission,
  SUM(Duration_of_Stay <> DATEDIFF(Discharge_Date, Date_of_Admission)) AS bad_duration,
  SUM(Room_Number <= 0)                                  AS bad_room
FROM hospital_patients;

-- 1.8 Categorical columns: look for variants
SELECT 'Gender' col, Gender val, COUNT(*) n FROM hospital_patients GROUP BY Gender
UNION ALL SELECT 'Blood_Type', Blood_Type, COUNT(*) FROM hospital_patients GROUP BY Blood_Type
UNION ALL SELECT 'Condition', Medical_Condition, COUNT(*) FROM hospital_patients GROUP BY Medical_Condition
UNION ALL SELECT 'Insurance', Insurance_Provider, COUNT(*) FROM hospital_patients GROUP BY Insurance_Provider
UNION ALL SELECT 'Billing_Category', Billing_Category, COUNT(*) FROM hospital_patients GROUP BY Billing_Category
UNION ALL SELECT 'Admission_Type', Admission_Type, COUNT(*) FROM hospital_patients GROUP BY Admission_Type
UNION ALL SELECT 'Medication', Medication, COUNT(*) FROM hospital_patients GROUP BY Medication
UNION ALL SELECT 'Test_Results', Test_Results, COUNT(*) FROM hospital_patients GROUP BY Test_Results
UNION ALL SELECT 'Age_Group', Age_Group, COUNT(*) FROM hospital_patients GROUP BY Age_Group;



/* =======================================================================================================================================================
   PART 2: CLEANING
  ==================================================================================================================================================== */

-- 2.1 Helper function: Proper Case (John Smith) - unify big/small letters.
--     Words that are mixed-case (McDonald) are left untouched;
--     LLC / PLC stay uppercase.
DROP FUNCTION IF EXISTS proper_case;
DELIMITER $$
CREATE FUNCTION proper_case(s VARCHAR(255)) RETURNS VARCHAR(255)
DETERMINISTIC
BEGIN
  DECLARE i INT DEFAULT 1;
  DECLARE n INT;
  DECLARE w VARCHAR(255);
  DECLARE r VARCHAR(255) DEFAULT '';
  SET s = TRIM(REGEXP_REPLACE(s, '\\s+', ' '));
  SET n = LENGTH(s) - LENGTH(REPLACE(s, ' ', '')) + 1;
  WHILE i <= n DO
    SET w = SUBSTRING_INDEX(SUBSTRING_INDEX(s, ' ', i), ' ', -1);
    IF UPPER(w) IN ('LLC', 'PLC') THEN
      SET w = UPPER(w);
    ELSEIF BINARY w = BINARY UPPER(w) OR BINARY w = BINARY LOWER(w) THEN
      SET w = CONCAT(UPPER(LEFT(w, 1)), LOWER(SUBSTRING(w, 2)));
    END IF;
    SET r = CONCAT(r, IF(i = 1, '', ' '), w);
    SET i = i + 1;
  END WHILE;
  RETURN r;
END$$
DELIMITER ;

-- 2.2 Doctor: add the missing space after "Dr."  (Dr.Kim -> Dr. Kim)
UPDATE hospital_patients
SET Doctor = REGEXP_REPLACE(TRIM(Doctor), '^Dr\\.\\s*', 'Dr. ');

-- 2.3 Names: remove extra spaces + unify case
UPDATE hospital_patients
SET Name     = proper_case(Name),
    Doctor   = proper_case(Doctor),
    Hospital = proper_case(Hospital);

-- 2.4 Categorical columns: trim + unify case
UPDATE hospital_patients
SET Gender             = proper_case(Gender),
    Blood_Type         = UPPER(TRIM(Blood_Type)),
    Medical_Condition  = proper_case(Medical_Condition),
    Insurance_Provider = TRIM(REGEXP_REPLACE(Insurance_Provider, '\\s+', ' ')),
    Billing_Category   = proper_case(Billing_Category),
    Admission_Type     = proper_case(Admission_Type),
    Medication         = proper_case(Medication),
    Test_Results       = proper_case(Test_Results),
    Age_Group          = TRIM(Age_Group);

-- 2.5 Recalculate Duration_of_Stay from the dates (only where it differs)
UPDATE hospital_patients
SET Duration_of_Stay = DATEDIFF(Discharge_Date, Date_of_Admission)
WHERE Duration_of_Stay <> DATEDIFF(Discharge_Date, Date_of_Admission);

-- 2.6 Rebuild Age_Group from Age (only where it differs)
UPDATE hospital_patients
SET Age_Group = CASE
      WHEN Age BETWEEN 13 AND 25 THEN '13-25'
      WHEN Age BETWEEN 26 AND 40 THEN '26-40'
      WHEN Age BETWEEN 41 AND 55 THEN '41-55'
      WHEN Age BETWEEN 56 AND 70 THEN '56-70'
      ELSE '71-89' END
WHERE Age_Group <> CASE
      WHEN Age BETWEEN 13 AND 25 THEN '13-25'
      WHEN Age BETWEEN 26 AND 40 THEN '26-40'
      WHEN Age BETWEEN 41 AND 55 THEN '41-55'
      WHEN Age BETWEEN 56 AND 70 THEN '56-70'
      ELSE '71-89' END;

-- 2.7 NULL handling (safe even if there are none)
DELETE FROM hospital_patients
WHERE Name IS NULL OR Date_of_Admission IS NULL OR Discharge_Date IS NULL
   OR Billing_Amount IS NULL OR Doctor IS NULL OR Hospital IS NULL;

UPDATE hospital_patients SET Insurance_Provider = 'Unknown' WHERE Insurance_Provider IS NULL OR Insurance_Provider = '';
UPDATE hospital_patients SET Medication         = 'Unknown' WHERE Medication IS NULL OR Medication = '';
UPDATE hospital_patients SET Test_Results       = 'Unknown' WHERE Test_Results IS NULL OR Test_Results = '';

-- 2.8 Remove fully duplicated rows (keeps one copy of each)
CREATE TABLE hospital_patients_dedup AS SELECT DISTINCT * FROM hospital_patients;
DROP TABLE hospital_patients;
RENAME TABLE hospital_patients_dedup TO hospital_patients;

/* =====================================================================
   PART 3: CHECKS AFTER CLEANING (everything should be 0)
   ===================================================================== */
SELECT
  (SELECT COUNT(*) FROM hospital_patients)                                              AS total_rows_after,
  (SELECT COUNT(*) FROM hospital_patients_backup)                                       AS total_rows_before,
  (SELECT COUNT(*) FROM hospital_patients WHERE Name <> TRIM(REGEXP_REPLACE(Name,'\\s+',' '))
        OR Doctor <> TRIM(REGEXP_REPLACE(Doctor,'\\s+',' '))
        OR Hospital <> TRIM(REGEXP_REPLACE(Hospital,'\\s+',' ')))                       AS bad_spaces,
  (SELECT COUNT(*) FROM hospital_patients WHERE Doctor REGEXP '^Dr\\.[^ ]')             AS bad_doctor_format,
  (SELECT COUNT(*) FROM hospital_patients
     WHERE Name IS NULL OR Doctor IS NULL OR Hospital IS NULL)                          AS nulls_left,
  (SELECT COUNT(DISTINCT Name)     FROM hospital_patients)                              AS distinct_names,
  (SELECT COUNT(DISTINCT Doctor)   FROM hospital_patients)                              AS distinct_doctors,
  (SELECT COUNT(DISTINCT Hospital) FROM hospital_patients)                              AS distinct_hospitals;

-- Before vs after: how many distinct names/doctors/hospitals were duplicates because of spaces/case
SELECT 'before' AS stage, COUNT(DISTINCT Name) n_names, COUNT(DISTINCT Doctor) n_doctors, COUNT(DISTINCT Hospital) n_hospitals
FROM hospital_patients_backup
UNION ALL
SELECT 'after', COUNT(DISTINCT Name), COUNT(DISTINCT Doctor), COUNT(DISTINCT Hospital)
FROM hospital_patients;

-- NEXT: re-run the star schema script so the dimensions use the cleaned data.