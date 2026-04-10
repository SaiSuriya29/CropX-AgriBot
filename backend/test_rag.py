import os
import sys
import asyncio
from dotenv import load_dotenv

# Re-load env just in case
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(env_path)

from langchain_ollama import ChatOllama
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate

def load_and_prepare_data():
    all_docs_content = []
    base_dir = os.path.dirname(os.path.abspath(__file__))
    pdf_dir = os.path.join(base_dir, "Agri_pdfs")
    pdf_names = [
        "Plant-Pathology-and-Disease-Management.pdf",
        "PRINCIPLES OF AGRONOMY AND AGRICULTURAL METEOROLOGY.pdf",
        "Crop-Pests-and-Stored-Grain-Pests-and-Their-Management.pdf",
        "INTRODUCTION TO SOIL SCIENCE.pdf",
        "LIVESTOCK PRODUCTION AND MANAGEMENT.pdf",
        "MANURES, FERTILIZERS AND AGROCHEMICALS.pdf"
    ]
    pdf_paths = [os.path.join(pdf_dir, name) for name in pdf_names]
    for pdf_path in pdf_paths:
        if os.path.exists(pdf_path):
            try:
                loader = PyPDFLoader(pdf_path)
                docs = loader.load()
                all_docs_content.extend([doc.page_content for doc in docs if doc.page_content])
            except Exception as e: pass
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    return splitter.create_documents(all_docs_content)

async def test():
    print("Loading data...")
    docs = load_and_prepare_data()
    print("Data loaded. Init embeddings...")
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vectorstore = FAISS.from_documents(docs[:200], embeddings) # truncate for speed, just need a functional retriever
    retriever = vectorstore.as_retriever(search_type="mmr", search_kwargs={"k": 4})
    
    ollama_llm = ChatOllama(model="kimi-k2.5:cloud", temperature=0.3, max_tokens=512)
    rag_prompt = ChatPromptTemplate.from_template("<context>{context}</context> Question: {input}")
    
    document_chain = create_stuff_documents_chain(ollama_llm, rag_prompt)
    retrieval_chain = create_retrieval_chain(retriever, document_chain)
    
    print("Invoking chain...")
    try:
        response = retrieval_chain.invoke({"input": "what are the symptoms of DBM?"})
        print("Success:", response.get("answer"))
    except Exception as e:
        print("LLM Error:", type(e).__name__, str(e))

asyncio.run(test())
