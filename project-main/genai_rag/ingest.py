
from pathlib import Path
import chromadb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

# Automatically identify the genai_rag folder
BASE_DIR = Path(__file__).resolve().parent

# Correct folder paths
DOCUMENTS_DIR = BASE_DIR / "documents"
CHROMA_DIR = BASE_DIR / "chroma_db"

print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

# Create ChromaDB database
client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = client.get_or_create_collection(
    name="loan_policy"
)


# Split text into smaller chunks
def split_text(text, chunk_size=500, overlap=80):

    chunks = []
    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


# Check documents folder
print("Looking for PDF files in:", DOCUMENTS_DIR)

DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)

pdf_files = list(DOCUMENTS_DIR.glob("*.pdf"))

if not pdf_files:
    raise FileNotFoundError(
        f"No PDF files found in {DOCUMENTS_DIR}. "
        "Please add a PDF to genai_rag/documents/"
    )


all_chunks = []
all_ids = []
all_metadata = []


# Read PDF documents
for pdf_path in pdf_files:

    print("Reading PDF:", pdf_path.name)

    reader = PdfReader(str(pdf_path))

    for page_number, page in enumerate(
        reader.pages, start=1
    ):

        page_text = page.extract_text() or ""

        chunks = split_text(page_text)

        for chunk_number, chunk in enumerate(
            chunks, start=1
        ):

            all_chunks.append(chunk)

            all_ids.append(
                f"{pdf_path.stem}_page{page_number}_chunk{chunk_number}"
            )

            all_metadata.append({
                "source": pdf_path.name,
                "page": page_number
            })


# Check extracted content
if not all_chunks:
    raise ValueError(
        "No readable text found in the PDFs. "
        "Check whether the PDFs contain selectable text."
    )


# Generate embeddings
print("Creating embeddings...")

embeddings = model.encode(
    all_chunks,
    normalize_embeddings=True
).tolist()


# Save to ChromaDB
collection.upsert(
    ids=all_ids,
    documents=all_chunks,
    embeddings=embeddings,
    metadatas=all_metadata
)


print("--------------------------------")
print("DOCUMENT INGESTION SUCCESSFUL!")
print("PDF files processed:", len(pdf_files))
print("Total chunks stored:", len(all_chunks))
print("ChromaDB location:", CHROMA_DIR)
print("--------------------------------")
