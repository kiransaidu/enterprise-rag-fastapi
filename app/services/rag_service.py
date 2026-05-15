from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_community.vectorstores import Chroma

from langchain_community.embeddings import SentenceTransformerEmbeddings

from app.utils.file_loader import load_pdf

from langchain_groq import ChatGroq

from app.core.config import GROQ_API_KEY

CHROMA_PATH = "chroma_db"


def process_pdf(file_path: str):

    documents = load_pdf(file_path)

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = text_splitter.split_documents(documents)

    embedding_function = SentenceTransformerEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    db = Chroma.from_documents(
        chunks,
        embedding_function,
        persist_directory=CHROMA_PATH
    )

    return {
        "message": "PDF processed successfully",
        "chunks": len(chunks)
    }



llm = ChatGroq(
    groq_api_key=GROQ_API_KEY,
    model_name="llama-3.1-8b-instant"
)

def ask_question(question: str):

    print("Question:", question)

    embedding_function = SentenceTransformerEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    db = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embedding_function
    )

    results = db.similarity_search(question, k=3)

    print("Results:", results)

    context = "\n".join(
        [doc.page_content for doc in results]
    )

    print("Context:", context)

    prompt = f"""
    Answer the question using below context.

    Context:
    {context}

    Question:
    {question}
    """

    response = llm.invoke(prompt)

    print("LLM Response:", response)

    return response.content