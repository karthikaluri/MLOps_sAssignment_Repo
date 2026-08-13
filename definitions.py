from datetime import timedelta
from feast import Entity, FeatureView, Field, FileSource
from feast.types import Float32, Int64
from feast.value_type import ValueType

# 1. Entity creation: student_id represents the primary key/entity in our student feature store
student = Entity(
    name="student_id",
    value_type=ValueType.INT64,
    description="ID of the student"
)

# 2. Data source creation: references the offline Parquet file containing student features
student_source = FileSource(
    name="student_dropout_source",
    path="data/student_features.parquet",
    timestamp_field="event_timestamp",
    created_timestamp_column="created_timestamp",
)

# 3. FeatureView creation: defines the features schema, TTL, and references the source
student_fv = FeatureView(
    name="student_features",
    entities=[student],
    ttl=timedelta(days=365),
    schema=[
        Field(name="marital_status", dtype=Int64),
        Field(name="application_mode", dtype=Int64),
        Field(name="application_order", dtype=Int64),
        Field(name="course", dtype=Int64),
        Field(name="daytime_evening_attendance", dtype=Int64),
        Field(name="previous_qualification", dtype=Int64),
        Field(name="previous_qualification_grade", dtype=Float32),
        Field(name="nacionality", dtype=Int64),
        Field(name="mothers_qualification", dtype=Int64),
        Field(name="fathers_qualification", dtype=Int64),
        Field(name="mothers_occupation", dtype=Int64),
        Field(name="fathers_occupation", dtype=Int64),
        Field(name="admission_grade", dtype=Float32),
        Field(name="displaced", dtype=Int64),
        Field(name="educational_special_needs", dtype=Int64),
        Field(name="debtor", dtype=Int64),
        Field(name="tuition_fees_up_to_date", dtype=Int64),
        Field(name="gender", dtype=Int64),
        Field(name="scholarship_holder", dtype=Int64),
        Field(name="age_at_enrollment", dtype=Int64),
        Field(name="international", dtype=Int64),
        Field(name="curricular_units_1st_sem_credited", dtype=Int64),
        Field(name="curricular_units_1st_sem_enrolled", dtype=Int64),
        Field(name="curricular_units_1st_sem_evaluations", dtype=Int64),
        Field(name="curricular_units_1st_sem_approved", dtype=Int64),
        Field(name="curricular_units_1st_sem_grade", dtype=Float32),
        Field(name="curricular_units_1st_sem_without_evaluations", dtype=Int64),
        Field(name="curricular_units_2nd_sem_credited", dtype=Int64),
        Field(name="curricular_units_2nd_sem_enrolled", dtype=Int64),
        Field(name="curricular_units_2nd_sem_evaluations", dtype=Int64),
        Field(name="curricular_units_2nd_sem_approved", dtype=Int64),
        Field(name="curricular_units_2nd_sem_grade", dtype=Float32),
        Field(name="curricular_units_2nd_sem_without_evaluations", dtype=Int64),
        Field(name="unemployment_rate", dtype=Float32),
        Field(name="inflation_rate", dtype=Float32),
        Field(name="gdp", dtype=Float32),
    ],
    online=True,
    source=student_source,
)
