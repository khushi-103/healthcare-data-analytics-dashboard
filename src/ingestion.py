import pandas as pd
from sqlalchemy import create_engine
import logging
import time

# ---------------- LOGGING ----------------
logging.basicConfig(
    filename='logs/healthcare_pipeline.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filemode='a'
)

# ---------------- DB CONNECTION ----------------
engine = create_engine("mysql+pymysql://root:admin@localhost:3306/healthcare_db")

# ---------------- STEP 1: LOAD DATA ----------------
def load_data():
    df = pd.read_csv("healthcare_dataset.csv")
    logging.info("Raw data loaded")
    return df

# ---------------- STEP 2: CLEAN DATA ----------------
def clean_data(df):
    df.drop_duplicates(inplace=True)
    df = df[df['Billing Amount'] >= 0]

    df = df.copy()

    df.loc[:, 'Date of Admission'] = pd.to_datetime(df['Date of Admission'])
    df.loc[:, 'Discharge Date'] = pd.to_datetime(df['Discharge Date'])

    logging.info("Data cleaned")
    return df

# ---------------- STEP 3: CREATE TABLES ----------------
def create_tables(df):

    # Patients
    patients = df[['Name', 'Age', 'Gender', 'Blood Type']].drop_duplicates().reset_index(drop=True)
    patients['patient_id'] = patients.index + 1

    # Hospitals
    hospitals = df[['Hospital']].drop_duplicates().reset_index(drop=True)
    hospitals['hospital_id'] = hospitals.index + 1

    # Doctors
    doctors = df[['Doctor']].drop_duplicates().reset_index(drop=True)
    doctors['doctor_id'] = doctors.index + 1

    # Mapping
    df = df.merge(patients, on=['Name', 'Age', 'Gender', 'Blood Type'], how='left')
    df = df.merge(hospitals, on='Hospital', how='left')
    df = df.merge(doctors, on='Doctor', how='left')

    # Admissions
    admissions = df[['patient_id', 'hospital_id', 'doctor_id',
                     'Medical Condition', 'Admission Type', 'Room Number',
                     'Date of Admission', 'Discharge Date',
                     'Billing Amount', 'Insurance Provider',
                     'Medication', 'Test Results']].copy()

    admissions.columns = ['patient_id', 'hospital_id', 'doctor_id',
                          'medical_condition', 'admission_type', 'room_number',
                          'admission_date', 'discharge_date',
                          'billing_amount', 'insurance_provider',
                          'medication', 'test_results']

    admissions = admissions.reset_index(drop=True)
    admissions['admission_id'] = admissions.index + 1

    logging.info("Tables created")

    return patients, hospitals, doctors, admissions

# ---------------- STEP 4: INGEST ----------------
def ingest_db(df, table_name):
    try:
        if df.empty:
            logging.warning(f"{table_name} is empty")
            return

        df.to_sql(table_name, engine, if_exists='replace', index=False)
        logging.info(f"{table_name} loaded. Rows: {len(df)}")

    except Exception as e:
        logging.error(f"{table_name} failed: {e}")
        raise

# ---------------- MAIN PIPELINE ----------------
def run_pipeline():
    start = time.time()

    df = load_data()
    df = clean_data(df)
    patients, hospitals, doctors, admissions = create_tables(df)

    ingest_db(patients, "patients")
    ingest_db(hospitals, "hospitals")
    ingest_db(doctors, "doctors")
    ingest_db(admissions, "admissions")

    end = time.time()
    logging.info(f"Pipeline completed in {(end-start)/60:.2f} minutes")

# ---------------- RUN ----------------
if __name__ == '__main__':
    run_pipeline()