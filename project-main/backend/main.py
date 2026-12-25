
from pathlib import Path

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException

from backend.schemas import LoanApplicant, QuestionRequest

from genai_rag.chatbot import (
    retrieve_documents,
    generate_answer,
    collection
)


# --------------------------------------------------
# 1. CREATE FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="FinTech Loan Risk & Policy Advisor",
    description="Machine Learning Loan Prediction and RAG-based Loan Policy Chatbot API",
    version="1.0.0"
)


# --------------------------------------------------
# 2. LOAD MACHINE LEARNING MODEL
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = BASE_DIR / "ml_model" / "loan_model.joblib"

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Machine learning model not found: {MODEL_PATH}"
    )

model = joblib.load(MODEL_PATH)


# --------------------------------------------------
# 3. HEALTH CHECK ENDPOINT
# --------------------------------------------------

@app.get("/health")
def health_check():

    return {
        "status": "success",
        "message": "FinTech Loan Advisor API is running"
    }


# --------------------------------------------------
# 4. LOAN PREDICTION ENDPOINT
# --------------------------------------------------

@app.post("/predict")
def predict_loan(applicant: LoanApplicant):

    try:

        input_data = pd.DataFrame(
            [applicant.model_dump()]
        )

        prediction = model.predict(input_data)[0]

        if str(prediction).upper() == "Y":
            result = "Approved"
        else:
            result = "Rejected"

        return {
            "status": "success",
            "prediction": str(prediction),
            "message": f"Loan approval predicted: {result}"
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# --------------------------------------------------
# 5. RAG LOAN POLICY CHATBOT ENDPOINT
# --------------------------------------------------

@app.post("/ask")
def ask_question(request: QuestionRequest):

    question = request.question.strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    if collection.count() == 0:

        raise HTTPException(
            status_code=404,
            detail="No loan policy documents found. Please ingest policy documents first."
        )

    try:

        # Retrieve relevant policy documents
        documents, metadatas = retrieve_documents(question)

        # Generate answer using Llama 3.2
        answer = generate_answer(
            question,
            documents,
            metadatas
        )

        return {
            "status": "success",
            "question": question,
            "answer": answer
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
