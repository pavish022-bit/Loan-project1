
from pathlib import Path

import chromadb
import ollama
from sentence_transformers import SentenceTransformer


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
CHROMA_DIR = BASE_DIR / "chroma_db"


# --------------------------------------------------
# 2. LOAD EMBEDDING MODEL
# --------------------------------------------------

print("Loading embedding model...")

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


# --------------------------------------------------
# 3. CONNECT TO CHROMADB
# --------------------------------------------------

client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = client.get_or_create_collection(
    name="loan_policy"
)


# --------------------------------------------------
# 4. RETRIEVE RELEVANT POLICY DOCUMENTS
# --------------------------------------------------

def retrieve_documents(question, number_of_results=3):

    if collection.count() == 0:
        return [], []

    question_embedding = embedding_model.encode(
        [question],
        normalize_embeddings=True
    ).tolist()

    results = collection.query(
        query_embeddings=question_embedding,
        n_results=min(number_of_results, collection.count())
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    return documents, metadatas


# --------------------------------------------------
# 5. GENERATE ANSWER USING OLLAMA
# --------------------------------------------------

def generate_answer(question, documents, metadatas):

    if not documents:
        return "No relevant loan policy information was found."

    context_parts = []

    for document, metadata in zip(documents, metadatas):

        source = metadata.get(
            "source",
            "Unknown document"
        )

        page = metadata.get(
            "page",
            "Unknown page"
        )

        context_parts.append(
            f"Source: {source}, Page: {page}\n{document}"
        )

    context = "\n\n".join(context_parts)

    prompt = f"""
You are a helpful FinTech Loan Policy Advisor.

Answer the user's question using ONLY the loan policy
information provided below.

Rules:
1. Do not invent loan policies or eligibility requirements.
2. If the answer is unavailable, say:
   "The provided policy documents do not contain this information."
3. Do not make a final loan approval decision.
4. Explain the answer in simple language.
5. Mention the source document and page number when possible.

LOAN POLICY INFORMATION:

{context}

USER QUESTION:

{question}

Provide a clear and accurate answer.
"""

    response = ollama.chat(
        model="llama3.2",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]


# --------------------------------------------------
# 6. COMMAND-LINE CHATBOT
# --------------------------------------------------

def main():

    print("\n===================================")
    print("     FINTECH LOAN POLICY ADVISOR")
    print("===================================")

    if collection.count() == 0:

        print("No policy documents found.")
        print("Please run: python -m genai_rag.ingest")
        return

    print("\nAsk questions about your loan policies.")
    print("Type 'exit' to stop the chatbot.")

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit"]:
            print("Chatbot stopped.")
            break

        if not question:
            print("Please enter a question.")
            continue

        try:

            documents, metadatas = retrieve_documents(question)

            answer = generate_answer(
                question,
                documents,
                metadatas
            )

            print("\nLoan Advisor:", answer)

        except Exception as error:

            print("\nAn error occurred:", error)


# --------------------------------------------------
# 7. RUN CHATBOT
# --------------------------------------------------

if __name__ == "__main__":
    main()
