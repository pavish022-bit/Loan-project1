
import pandas as pd
from pathlib import Path
from getpass import getpass

from sqlalchemy import (
    create_engine,
    URL,
    text,
    MetaData,
    Table,
    Column,
    String,
    Integer,
    Float,
    ForeignKey
)

# ==========================================
# STEP 1: PROJECT PATH
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

CSV_PATH = BASE_DIR / "data" / "loan_applicants.csv"

# ==========================================
# STEP 2: DATABASE DETAILS
# ==========================================

DB_HOST = "localhost"
DB_PORT = 3306
DB_USER = "root"
DB_NAME = "fintech_loan_db"

# Enter MySQL password securely
DB_PASSWORD = getpass("Enter MySQL password: ")

# ==========================================
# STEP 3: CONNECT TO MYSQL
# ==========================================

url = URL.create(
    drivername="mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME
)

engine = create_engine(
    url,
    pool_pre_ping=True
)

# ==========================================
# STEP 4: CHECK CSV FILE
# ==========================================

if not CSV_PATH.exists():
    raise FileNotFoundError(
        f"CSV file not found: {CSV_PATH}"
    )

df = pd.read_csv(CSV_PATH)

print("\nOriginal dataset shape:", df.shape)

# ==========================================
# STEP 5: CHECK REQUIRED COLUMNS
# ==========================================

required_columns = [
    "Loan_ID",
    "Gender",
    "Married",
    "Dependents",
    "Education",
    "Self_Employed",
    "ApplicantIncome",
    "CoapplicantIncome",
    "LoanAmount",
    "Loan_Amount_Term",
    "Credit_History",
    "Property_Area",
    "Loan_Status"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing columns in CSV: {missing_columns}"
    )

df = df[required_columns].copy()

# ==========================================
# STEP 6: REMOVE DUPLICATES
# ==========================================

print("\nDuplicate rows:", df.duplicated().sum())

df = df.drop_duplicates()

df["Loan_ID"] = df["Loan_ID"].astype("string").str.strip()

df = df.dropna(subset=["Loan_ID"])

df = df[df["Loan_ID"] != ""]

df = df.drop_duplicates(
    subset=["Loan_ID"],
    keep="first"
)

# ==========================================
# STEP 7: CLEAN TEXT COLUMNS
# ==========================================

text_columns = [
    "Gender",
    "Married",
    "Dependents",
    "Education",
    "Self_Employed",
    "Property_Area",
    "Loan_Status"
]

for col in text_columns:
    df[col] = df[col].astype("string").str.strip()

    df[col] = df[col].replace("", pd.NA)

# ==========================================
# STEP 8: CLEAN NUMERIC COLUMNS
# ==========================================

numeric_columns = [
    "ApplicantIncome",
    "CoapplicantIncome",
    "LoanAmount",
    "Loan_Amount_Term",
    "Credit_History"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

# ==========================================
# STEP 9: VALIDATE LOAN STATUS
# ==========================================

df["Loan_Status"] = df["Loan_Status"].str.upper()

df = df[
    df["Loan_Status"].isin(["Y", "N"])
].copy()

print("\nCleaned dataset shape:", df.shape)

print("\nMissing values after cleaning:")
print(df.isnull().sum())

# ==========================================
# STEP 10: SPLIT INTO TWO TABLES
# ==========================================

applicants = df[
    [
        "Loan_ID",
        "Gender",
        "Married",
        "Dependents",
        "Education",
        "Self_Employed"
    ]
].copy()

loan_details = df[
    [
        "Loan_ID",
        "ApplicantIncome",
        "CoapplicantIncome",
        "LoanAmount",
        "Loan_Amount_Term",
        "Credit_History",
        "Property_Area",
        "Loan_Status"
    ]
].copy()

# ==========================================
# STEP 11: CREATE DATABASE TABLES
# ==========================================

metadata = MetaData()

applicants_table = Table(
    "applicants",
    metadata,

    Column("Loan_ID", String(20), primary_key=True),
    Column("Gender", String(20)),
    Column("Married", String(10)),
    Column("Dependents", String(10)),
    Column("Education", String(30)),
    Column("Self_Employed", String(10))
)

loan_details_table = Table(
    "loan_details",
    metadata,

    Column(
        "Loan_ID",
        String(20),
        ForeignKey("applicants.Loan_ID"),
        primary_key=True
    ),

    Column("ApplicantIncome", Float),
    Column("CoapplicantIncome", Float),
    Column("LoanAmount", Float),
    Column("Loan_Amount_Term", Float),
    Column("Credit_History", Float),
    Column("Property_Area", String(30)),
    Column("Loan_Status", String(5))
)

# ==========================================
# STEP 12: LOAD DATA INTO MYSQL
# ==========================================

try:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
        print("\nMySQL connection successful!")

    metadata.create_all(engine)

    # Replace old records safely and reload
    with engine.begin() as conn:

        conn.execute(
            text("DELETE FROM loan_details")
        )

        conn.execute(
            text("DELETE FROM applicants")
        )

        applicants.to_sql(
            name="applicants",
            con=conn,
            if_exists="append",
            index=False
        )

        loan_details.to_sql(
            name="loan_details",
            con=conn,
            if_exists="append",
            index=False
        )

    print("\nETL PROCESS COMPLETED SUCCESSFULLY!")

    # ======================================
    # STEP 13: VERIFY RECORD COUNTS
    # ======================================

    with engine.connect() as conn:

        applicant_count = conn.execute(
            text("SELECT COUNT(*) FROM applicants")
        ).scalar_one()

        loan_count = conn.execute(
            text("SELECT COUNT(*) FROM loan_details")
        ).scalar_one()

        print("\n========== MYSQL VERIFICATION ==========")

        print("Applicants records:", applicant_count)

        print("Loan details records:", loan_count)

        print("\n========================================")

except Exception as error:

    print("\nETL PROCESS FAILED!")

    print("Error:", error)

    raise

finally:
    engine.dispose()