from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from datasets import load_dataset
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import PromptTemplate, ChatPromptTemplate, MessagesPlaceholder
from langchain.memory import ConversationBufferMemory
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama
from langchain.agents import Tool, create_react_agent, AgentExecutor
from deep_translator import GoogleTranslator
from dotenv import load_dotenv
import os
import sys
import signal
import traceback

import base64 # For TTS audio encoding
from gtts import gTTS
import io
import edge_tts
import os
# --- Google API Imports ---
# Using the core google library for TTS as LangChain integration might be less direct
import google.generativeai as genai
from google.generativeai import types as genai_types
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
# --- End Google API Imports ---

from langchain.tools.render import render_text_description
from langchain import hub

# ------------------- Environment and App Setup -------------------
# Load from root dir (one level up from this file)
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(env_path)
groq_api_key = os.getenv("GROQ_API_KEY")
google_api_key = os.getenv("GOOGLE_API_KEY")

if not groq_api_key: print("Warning: GROQ_API_KEY environment variable not set.")
else: os.environ["GROQ_API_KEY"] = groq_api_key

if not google_api_key: print("Warning: GOOGLE_API_KEY not set. Image analysis & TTS will fail.")
else:
    os.environ["GOOGLE_API_KEY"] = google_api_key
    # Configure the core Google GenAI client for TTS
    try:
        genai.configure(api_key=google_api_key)
        print("✅ Google GenAI client configured successfully for TTS.")
    except Exception as e:
        print(f"❌ Error configuring Google GenAI client: {e}")


app = FastAPI(title="🌾 Agriculture Bot API (v2 with Voice)")

# --- CORS ---
origins = ["*"]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

# --- Language & Translation ---
# Maps Language Name (from HTML) to ISO 639-1 code (for translator)
lang_name_to_code = {"English": "en", "Telugu": "te", "Hindi": "hi", "Kannada": "kn", "Malayalam": "ml", "Tamil": "ta"}
# Maps ISO 639-1 code (potentially from STT or translator) back to Language Name
lang_code_to_name = {v: k for k, v in lang_name_to_code.items()}

def translate_text(text, src, dest):
    """Translates text using deep_translator, handling potential errors."""
    if not text: return ""
    # Ensure src/dest are valid codes known to the translator
    src_code = lang_name_to_code.get(src, src) # Use name if code not found, fallback to original
    dest_code = lang_name_to_code.get(dest, dest)

    # Handle cases where input might already be a code (e.g., 'en' instead of 'English')
    if src not in lang_name_to_code.values(): src_code = src
    if dest not in lang_name_to_code.values(): dest_code = dest

    # Basic check if codes are valid before calling API
    supported_langs = GoogleTranslator().get_supported_languages(as_dict=True).values()
    if src_code not in supported_langs:
        print(f"Warning: Source language code '{src_code}' might not be supported by translator.")
    if dest_code not in supported_langs:
         print(f"Warning: Destination language code '{dest_code}' might not be supported by translator.")
         # Allow translation attempt anyway, translator might handle it or raise error
         # return f"[Translation Error: Unsupported destination language '{dest_code}']"

    try:
        # print(f"Translating from '{src_code}' to '{dest_code}'")
        translated = GoogleTranslator(source=src_code, target=dest_code).translate(text)
        # Handle None return from translator
        return translated if translated else text # Return original if translation is empty or None
    except Exception as e:
        print(f"Translation Error ({src_code}->{dest_code}): {e}")
        return f"[Translation Error]" # Return error message

# --- Data Loading ---
def load_and_prepare_data():
    """Loads and splits documents from datasets and PDFs."""
    all_docs_content = []
    # Load from Hugging Face Dataset
    try:
        dataset = load_dataset("KisanVaani/agriculture-qa-english-only")["train"]
        for item in dataset.select(range(300)): # Limit size
             q = item.get("question", "")
             a = item.get("answers", ["No answer available"])[0]
             if q and a: all_docs_content.append(f"Question: {q}\nAnswer: {a}")
    except Exception as e:
        print(f"HF Dataset load error: {e}. Trying ignore_verifications=True.")
        try: # Fallback loading
             dataset = load_dataset("KisanVaani/agriculture-qa-english-only", ignore_verifications=True)["train"]
             for item in dataset.select(range(300)):
                 q = item.get("question", "")
                 a = item.get("answers", ["No answer available"])[0]
                 if q and a: all_docs_content.append(f"Question: {q}\nAnswer: {a}")
             print("Loaded HF dataset with ignore_verifications=True.")
        except Exception as e_ignore: print(f"HF Dataset load failed completely: {e_ignore}")

    # Load from local PDFs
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

    os.makedirs(pdf_dir, exist_ok=True) # Ensure directory exists
    for pdf_path in pdf_paths:
        if os.path.exists(pdf_path):
            try:
                loader = PyPDFLoader(pdf_path)
                docs = loader.load()
                all_docs_content.extend([doc.page_content for doc in docs if doc.page_content])
            except Exception as e: print(f"PDF load error ({pdf_path}): {e}. Skipping.")
        else: print(f"PDF not found, skipping: {pdf_path}.")

    # Handle no documents loaded
    if not all_docs_content:
        print("Warning: No documents loaded. RAG tool knowledge base will be empty.")
        all_docs_content.append("No agriculture data available.") # Add placeholder

    # Split documents
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    return splitter.create_documents(all_docs_content)

# --- Bot Initialization ---
print("Initializing bot...")
docs = load_and_prepare_data()
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# FAISS Initialization with error handling
vectorstore, retriever = None, None
if docs:
    try:
        vectorstore = FAISS.from_documents(docs, embeddings)
        retriever = vectorstore.as_retriever(search_type="mmr", search_kwargs={"k": 4})
        print("✅ FAISS vector store initialized.")
    except Exception as e: print(f"❌ FAISS init error: {e}")
else: print("⚠️ Skipping FAISS initialization (no documents).")

# LLM Initialization
#groq_llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.3, max_tokens=512) if groq_api_key else None
ollama_llm = ChatOllama(model="kimi-k2.5:cloud", temperature=0.3, max_tokens=512)
google_llm_vision = ChatGoogleGenerativeAI(model="gemini-2.5-flash-preview-09-2025") if google_api_key else None
if not ollama_llm: print("⚠️ Ollama LLM not initialized)")
if not google_llm_vision: print("⚠️ Google Vision LLM not initialized (missing API key?)")

# Memory
memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True, output_key='output')

# RAG Chain Initialization (conditional)
retrieval_chain = None
if retriever and ollama_llm: # Need retriever and LLM for RAG chain
    rag_prompt = ChatPromptTemplate.from_template("""
    Answer the following question based only on the provided context.
    If the context doesn't contain the answer, say "I don't have information on that specific topic in my knowledge base."

    <context>{context}</context>

    Question: {input}
    """)
    try:
        document_chain = create_stuff_documents_chain(ollama_llm, rag_prompt)
        retrieval_chain = create_retrieval_chain(retriever, document_chain)
        print("✅ RAG chain initialized.")
    except Exception as e: print(f"❌ RAG chain init error: {e}")
else: print("⚠️ RAG chain NOT initialized (retriever or LLM missing).")

# RAG Tool Function
def run_agri_knowledge_tool(query: str) -> str:
    """Runs the RAG chain for agriculture questions."""
    if not retrieval_chain: return "Sorry, my knowledge base is currently unavailable."
    print(f"Tool received query: {query}")
    try:
        response = retrieval_chain.invoke({"input": query}) # Use invoke for sync tool
        return response.get("answer", "No answer found in the knowledge base.")
    except Exception as e:
        print(f"Error invoking retrieval chain: {e}")
        return "Sorry, I encountered an error accessing my knowledge base."

# Agent Tools
tools = [
    Tool(
        name="Agri Knowledge Tool",
        func=run_agri_knowledge_tool,
        description="Use this tool ONLY to answer questions about agriculture, farming, pests, diseases, and crop management. Pass the user's full question as the input."
    )
]

# Agent Prompt Setup
# --- THIS IS THE START OF THE MULTI-LINE STRING ---
react_base_template_str = """
TOOLS:
------
Assistant has access to the following tools:

{tools}

To use a tool, please use the following format:

```
Thought: Do I need to use a tool? Yes. Is the question about agriculture? Yes. I should use the Agri Knowledge Tool.
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
```

When you have a response to say to the Human, or if you do not need to use a tool (e.g., for simple greetings), you MUST use the format:

```
Thought: Do I need to use a tool? No.
Final Answer: [your response here]
```

Begin!

Previous conversation history:
{chat_history}

New input: {input}
{agent_scratchpad}
"""
# --- THIS IS THE END OF THE MULTI-LINE STRING ---

custom_system_message = (
    "You are 'Cropix,' a helpful and knowledgeable agricultural expert. "
    "Maintain a friendly and professional tone."
    "\n"
    "Your primary goal is to directly answer agriculture questions using your 'Agri Knowledge Tool'. "
    "**If the user asks a clear question about agriculture, farming, pests, diseases, or crops, use the 'Agri Knowledge Tool' immediately.** Do not ask clarifying questions unless the user's query is truly ambiguous or incomplete."
    "\n"
    "If the user just says 'hi' or makes simple small talk, respond conversationally without using the tool. "
    "Use the chat history to understand the context of follow-up questions."
)

final_prompt_str = custom_system_message + "\n\n" + react_base_template_str

react_prompt = PromptTemplate.from_template(final_prompt_str)

react_prompt = react_prompt.partial(
    tools=render_text_description(tools),
    tool_names=", ".join([t.name for t in tools]),
)

# Agent Initialization (conditional)
agent_executor = None
if ollama_llm: # Agent requires an LLM
    try:
        agent_logic = create_react_agent(
            llm=ollama_llm,
            tools=tools,
            prompt=react_prompt
        )
        agent_executor = AgentExecutor(
            agent=agent_logic,
            tools=tools,
            memory=memory,
            verbose=True,
            handle_parsing_errors=True,
        )
        print("✅ Text agent initialized successfully!")
    except Exception as e:
         print(f"❌ Error initializing text agent: {e}")
         traceback.print_exc()
else:
    print("⚠️ Text agent NOT initialized (Groq LLM missing).")


# --- API Models ---
class QueryRequest(BaseModel): language: str; query: str
class ImageAnalysisRequest(BaseModel): language: str; base64ImageData: str; mimeType: str
class TTSRequest(BaseModel): text: str; language: str = 'English' # Default language NAME

# --- API Endpoints ---
@app.post("/query")
async def ask_question(req: QueryRequest):
    """Handles text queries using the agent."""
    if not agent_executor:
        return {"query": req.query, "response": "Sorry, the text processing agent is unavailable.", "language": req.language}

    lang_name = req.language
    target_lang_code = lang_name_to_code.get(lang_name, "en") # Get code for translation

    # Translate query to English if necessary
    if target_lang_code != "en":
        translated_query = translate_text(req.query, target_lang_code, "en")
    else:
        translated_query = req.query

    if not translated_query or "[Translation Error]" in translated_query:
        # Handle empty or failed translation
        error_msg = "Could not process empty query." if not translated_query else translated_query
        return {"query": req.query, "response": f"Error: {error_msg}", "language": lang_name}

    # Invoke Agent
    try:
        response_dict = await agent_executor.ainvoke({"input": translated_query})
        result = response_dict.get("output", "Sorry, I couldn't generate a response.")
    except Exception as e:
        print("="*50); print(f"Agent execution error for input: '{translated_query}'");
        print(f"Error Type: {type(e).__name__}"); print(f"Error Details: {e}");
        traceback.print_exc(); print("="*50)
        result = "Sorry, an internal error occurred. Please check server logs."

    # Translate response back if necessary
    if target_lang_code != "en":
        translated_result = translate_text(result, "en", target_lang_code)
    else:
        translated_result = result

    return {"query": req.query, "response": translated_result, "language": lang_name}

@app.post("/analyze_image")
async def analyze_image(req: ImageAnalysisRequest):
    """Handles image analysis using Gemini Vision."""
    if not google_llm_vision:
        return {"response": "Image analysis is unavailable (check API key/initialization)."}

    lang_name = req.language
    target_lang_code = lang_name_to_code.get(lang_name, "en")

    system_prompt = (
        "You are an expert agricultural biologist. Analyze the image provided. "
        "1. Identify the plant, pest, or disease. "
        "2. If problematic, describe it briefly. "
        "3. Provide actionable recommendations. "
        "4. If unrelated to agriculture, state that politely."
    )

    try:
        message = HumanMessage(content=[
            {"type": "text", "text": system_prompt},
            {"type": "image_url", "image_url": f"data:{req.mimeType};base64,{req.base64ImageData}"}
        ])
        response = await google_llm_vision.ainvoke([message])
        result = response.content

    except Exception as e:
        print(f"Gemini Vision API Error: {e}")
        result = f"Sorry, an error occurred during image analysis: {e}"

    # Translate response back if necessary
    if target_lang_code != "en":
        translated_result = translate_text(result, "en", target_lang_code)
    else:
        translated_result = result

    return {"response": translated_result}

EDGE_VOICES = {
    "English": "en-US-AriaNeural",
    "Hindi": "hi-IN-SwaraNeural",
    "Telugu": "te-IN-ShrutiNeural",
    "Tamil": "ta-IN-PallaviNeural",
    "Kannada": "kn-IN-SapnaNeural",
    "Malayalam": "ml-IN-SobhanaNeural"
}

@app.post("/tts")
async def text_to_speech(req: TTSRequest):
    """Generates speech using Microsoft Edge TTS for highly natural, fast audio."""
    text_to_speak = req.text
    if not text_to_speak:
        raise HTTPException(status_code=400, detail="Cannot generate speech for empty text.")
    
    lang_name = req.language
    voice = EDGE_VOICES.get(lang_name, "en-US-AriaNeural")

    try:
        communicate = edge_tts.Communicate(text_to_speak, voice)
        audio_data = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_data += chunk["data"]
        
        audio_base64 = base64.b64encode(audio_data).decode("utf-8")
        return JSONResponse(content={"audioData": audio_base64, "mimeType": "audio/mpeg"})
    
    except Exception as e:
        print(f"❌ Edge-TTS Error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate speech: {e}")

@app.post("/restart")
def restart_chat():
    """Clears the agent's memory."""
    print("Restarting chat memory...")
    try:
        if memory:
            memory.clear()
            return {"status": "success", "message": "Chat memory cleared."}
        else: # Should not happen if initialization is structured well
            return {"status": "warning", "message": "Memory object not available."}
    except Exception as e:
        print(f"Error clearing memory: {e}")
        return {"status": "error", "message": str(e)}

@app.post("/stop")
def stop_server():
    """Stops the Uvicorn server gracefully using SIGTERM."""
    print("Received stop signal. Sending SIGTERM to process...")
    pid = os.getpid()
    try:
        os.kill(pid, signal.SIGTERM)
        # Note: The response might not be sent if shutdown is too fast
        return {"status": "success", "message": "Shutdown signal sent."}
    except Exception as e:
        print(f"Error sending SIGTERM: {e}")
        # This response might also fail if the server is already stopping
        return {"status": "error", "message": f"Could not stop server: {e}"}

# ------------------- Run the App -------------------
if __name__ == "__main__":
    import uvicorn
    print(f"Starting FastAPI server at http://127.0.0.1:8000")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

