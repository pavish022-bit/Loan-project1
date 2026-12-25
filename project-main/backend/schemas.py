
from pydantic import BaseModel


# Input data for loan prediction
class LoanApplicant(BaseModel):

    Gender: str
    Married: str
    Dependents: str
    Education: str
    Self_Employed: str

    ApplicantIncome: float
    CoapplicantIncome: float
    LoanAmount: float
    Loan_Amount_Term: float

    Credit_History: float
    Property_Area: str


# Input data for RAG chatbot
class QuestionRequest(BaseModel):

    question: str
