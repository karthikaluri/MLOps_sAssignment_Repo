# Student Dropout and Academic Success Feature Store Using Feast

## Student Details
- **Name:** Karthikeya Sarma Aluri
- **Register Number:** 231FA04476
- **Section:** Sec-03

---

## Problem Statement
Predicting student dropout and academic success is a critical challenge for higher education institutions. Early identification of at-risk students allows universities to implement timely interventions (such as tutoring, financial aid, or counseling) to improve retention rates. 
To build an effective predictive system, we must combine student demographics, socio-economic backgrounds, academic performance across semesters, and macroeconomic indicators. 
By utilizing **Feast**, we establish a centralized feature store that:
1. Prevents training-serving skew by serving features from a single source.
2. Supports historical retrieval with point-in-time correctness.
3. Serves low-latency online queries for real-time risk assessment in production.

---

## Dataset
The dataset is the UCI **"Predict Students Dropout and Academic Success"** dataset, containing records of **4,424 students**.

- **Number of Students:** 4,424
- **Target Variable:** `is_dropout` (Binary: `1` if the student dropped out, `0` otherwise, which includes graduates and currently enrolled students)
- **Dataset Columns (total 39):**
  - Demographics & Socio-economics: `marital_status`, `nationality`, `displaced`, `gender`, `age_at_enrollment`, `international`, `educational_special_needs`, `debtor`, `tuition_fees_up_to_date`, `scholarship_holder`
  - Parents' Background: `mothers_qualification`, `fathers_qualification`, `mothers_occupation`, `fathers_occupation`
  - Academic History: `application_mode`, `application_order`, `course`, `daytime_evening_attendance`, `previous_qualification`, `previous_qualification_grade`, `admission_grade`
  - Curricular Units (1st Sem): `curricular_units_1st_sem_credited`, `curricular_units_1st_sem_enrolled`, `curricular_units_1st_sem_evaluations`, `curricular_units_1st_sem_approved`, `curricular_units_1st_sem_grade`, `curricular_units_1st_sem_without_evaluations`
  - Curricular Units (2nd Sem): `curricular_units_2nd_sem_credited`, `curricular_units_2nd_sem_enrolled`, `curricular_units_2nd_sem_evaluations`, `curricular_units_2nd_sem_approved`, `curricular_units_2nd_sem_grade`, `curricular_units_2nd_sem_without_evaluations`
  - Macroeconomics: `unemployment_rate`, `inflation_rate`, `gdp`
  - Feast Metadata: `student_id` (Entity), `event_timestamp`, `created_timestamp`
- **How Entries Were Created:**
  The entries represent actual academic records from a Portuguese higher education institution. Demographics and socio-economic variables were collected upon enrollment. Semestral features represent administrative records of registered, evaluated, and approved credits alongside final grades. The original target was mapped to a binary label `is_dropout = 1` if target was 'Dropout', and `0` if 'Graduate' or 'Enrolled'.

---

## Feature Engineering
We register the following Feast features in the FeatureView:
- **Demographics & Social Status**: Includes `gender`, `marital_status`, `displaced`, `debtor`, `tuition_fees_up_to_date`, `scholarship_holder`, and `age_at_enrollment`.
- **Academic Performance**: Includes semester credit registration (`enrolled`), credit approvals (`approved`), evaluations (`evaluations`), and average grades (`grade`) for both the 1st and 2nd semesters.
- **Socio-Economic & Macroeconomic Factors**: Includes parents' background (education and occupation codes) and national economic indicators (`unemployment_rate`, `inflation_rate`, `gdp`).

---

## Feast Architecture

```
Original Dataset (CSV)
      ↓
Feature Engineering / Sanitization
      ↓
Parquet Offline Data (data/student_features.parquet)
      ↓
Feast FeatureView (definitions.py)
      ↓
 ┌─────────────────────────────────────────┐
 ↓                                         ↓
Historical Features (get_historical_features)  Materialization (feast materialize)
 ↓                                         ↓
Model Training (Random Forest)           Online Store (SQLite database)
                                           ↓
                                      Online Retrieval (get_online_features)
                                           ↓
                                        Prediction (Inference)
```

---

## Implementation
- **Entity:** `student_id` (Integer value type) representing the unique student key.
- **Data Source:** A local `FileSource` pointing to `data/student_features.parquet` with `event_timestamp` as the primary timeline column.
- **FeatureView:** `student_features` which defines the schema of the 36 student features, references the `student_id` entity, sets a TTL of 365 days, and binds to the offline Parquet source.
- **Historical Retrieval:** Implemented in `historical_retrieval.py` using `store.get_historical_features()` to join our target labels with our feature views using point-in-time correctness.
- **Model:** A Random Forest Classifier trained on the historical dataset to predict `is_dropout` using the 36 student features.
- **Online Retrieval:** Implemented in `online_retrieval.py` using `store.get_online_features()` to pull active feature values from the SQLite database for a set of entity keys.

---

## Results

### Historical Feature Output
A sample of the retrieved historical features:
```
   student_id  admission_grade  tuition_fees_up_to_date  curricular_units_1st_sem_grade  is_dropout
0           1            127.3                        1                        0.000000           1
1           4            119.6                        1                       13.428571           0
2           5            141.5                        1                       12.333333           0
3           6            114.8                        1                       11.857143           0
4           7            128.4                        1                       13.300000           0
```

### Model Accuracy
The Random Forest model trained on the retrieved Feast features achieved:
- **Accuracy:** **0.8633** (86.33%)
- **Precision (Dropout=1):** **0.85**
- **Recall (Dropout=1):** **0.70**
- **F1-Score (Dropout=1):** **0.77**

### Online Feature Output
Features retrieved in real-time from the SQLite online store for Student IDs `100`, `500`, and `1000`:
```
   student_id  admission_grade  tuition_fees_up_to_date  curricular_units_1st_sem_grade   gdp
0         100       111.500000                        1                        11.96000  0.79
1         500       131.500000                        1                        12.77125 -3.12
2        1000       143.600006                        1                        12.50000  0.32
```

### Sample Prediction
Real-time prediction using Feast online features fed into the trained model:
- **Student ID: 100** -> **Dropout** (Probability of Dropout: **0.9529**)
- **Student ID: 500** -> **Non-Dropout** (Probability of Dropout: **0.0496**)
- **Student ID: 1000** -> **Non-Dropout** (Probability of Dropout: **0.1723**)

---

## Required Analysis

### 1. What is the entity in your Feast implementation?
The entity is `student_id`. It uniquely identifies each student and serves as the join key to retrieve features from both the offline and online stores.

### 2. List the features stored in your FeatureView.
A total of 36 features are stored, including:
- Demographics: `marital_status`, `nacionality`, `gender`, `age_at_enrollment`, `international`, `displaced`, `educational_special_needs`
- Financial/Social: `debtor`, `tuition_fees_up_to_date`, `scholarship_holder`
- Academic History: `application_mode`, `application_order`, `course`, `daytime_evening_attendance`, `previous_qualification`, `previous_qualification_grade`, `admission_grade`
- 1st Sem Performance: `curricular_units_1st_sem_credited`, `curricular_units_1st_sem_enrolled`, `curricular_units_1st_sem_evaluations`, `curricular_units_1st_sem_approved`, `curricular_units_1st_sem_grade`, `curricular_units_1st_sem_without_evaluations`
- 2nd Sem Performance: `curricular_units_2nd_sem_credited`, `curricular_units_2nd_sem_enrolled`, `curricular_units_2nd_sem_evaluations`, `curricular_units_2nd_sem_approved`, `curricular_units_2nd_sem_grade`, `curricular_units_2nd_sem_without_evaluations`
- Family Background: `mothers_qualification`, `fathers_qualification`, `mothers_occupation`, `fathers_occupation`
- Economic Indicators: `unemployment_rate`, `inflation_rate`, `gdp`

### 3. Explain how one feature was calculated.
The feature `curricular_units_1st_sem_grade` is calculated as the weighted average grade of the student's approved curricular units in their first semester, scaled from 0 to 20. If a student does not complete any evaluations, it is set to 0.

### 4. What is the difference between your original dataset and the feature dataset?
- **Original Dataset:** Semicolon-separated CSV (`data.csv` inside zip) containing the target column `'target'` as string values ('Dropout', 'Graduate', 'Enrolled'), with no student IDs, and features containing spaces/special characters in column headers.
- **Feature Dataset:** Saved as a Parquet file (`student_features.parquet`) with all column headers sanitized to valid Python identifiers (e.g. `curricular_units_1st_sem_grade`). It contains an added unique `student_id` column, mandatory Feast timeline columns (`event_timestamp`, `created_timestamp`), and excludes the target column to prevent data leakage during model training and inference.

### 5. What is the purpose of the offline store?
The offline store (Parquet file) houses the historical record of features over time. It is optimized for high-throughput batch reads, allowing data scientists to retrieve features at specific historical points in time (point-in-time joins) for training machine learning models without data leakage.

### 6. What is the purpose of the online store?
The online store (SQLite database) maintains only the latest, most up-to-date feature values for each entity. It is optimized for ultra-low latency reads, enabling real-time production applications to fetch features in milliseconds during model inference.

### 7. What is the purpose of feast apply?
`feast apply` registers the feature store configuration and entity/FeatureView schemas in the registry database (`registry.db`). It also updates or creates the necessary tables in the online database (SQLite) so it is ready to receive materialized features.

### 8. What does materialization do?
Materialization loads the latest feature values from the offline store (Parquet) to the online store (SQLite) for a given date window. This populates the low-latency online database, preparing it for real-time online retrieval.

### 9. What is the advantage of retrieving features through Feast instead of manually calculating them separately during training and prediction?
Retrieving features through Feast eliminates **training-serving skew** because both the training pipeline and the real-time inference pipeline fetch features from the same unified definition source. It also eliminates manual re-implementation of feature extraction logic in production, promotes feature reuse across different models/teams, and ensures point-in-time correctness.

### 10. State two limitations of your current dataset.
- **Single Institution Scope:** The data is gathered from a single higher education institution in Portugal, meaning it may not generalize well to other regions or academic systems.
- **Coarse Temporal Granularity:** The academic performance features are aggregated on a semester-by-semester basis rather than weekly/continuous records, making it harder to predict dropout risk early in a semester.

### 11. State two ways your feature store could be improved when more curriculum and industry evidence becomes available.
- **Streaming/Dynamic Updates:** Integrate the online store with streaming platforms (like Apache Kafka) to ingest real-time logs from LMS platforms (e.g. click rates on learning materials, quiz submissions), keeping online features fresh.
- **Curriculum-to-Career Mapping:** Expand the entity model to map courses to industry job skills (such as Java, Git, SQL) and join with current job market postings APIs. This allows predicting not just university dropouts, but also graduates' workforce readiness gap.
