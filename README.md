# 🌱 CropX

**CropX** is a modern, AI-powered agricultural virtual assistant explicitly designed to help farmers, hobbyists, and agriculturists with pest identification, crop management, and domain-specific knowledge. 

It uses Retrieval-Augmented Generation (RAG) over agricultural PDFs to provide factually grounded answers to expert queries, integrated with vision AI, multi-lingual translation, and a sleek web UI.

---

## ✨ Features

- **Expert Agricultural Knowledge Base (RAG)**: Automatically processes PDF documents using `FAISS` and HuggingFace's `bge-small-en-v1.5` embeddings to perform semantic searches and generate informative answers.
- **AI Pest Identification**: Take a picture or upload an image of an infected plant. CropX uses Google GenAI (Gemini) to inspect the image and identify pests or diseases.
- **Multi-Lingual Support**: Out-of-the-box support for English, Hindi, Telugu, Tamil, Kannada, and Malayalam. Queries are dynamically translated on the backend to converse smoothly with the LLM.
- **Voice Interactions (TTS & STT)**: 
  - Speak your questions effortlessly using built-in web speech recognition.
  - Listen to the answers read aloud via TTS (Text-to-Speech) using Google GenAI / gTTS.
- **Local LLM Compatibility**: Fully supports running local models like `kimi-k2.5:cloud` via Ollama for privacy-focused and cost-effective local execution.
- **Modern UI**: A beautiful, glassmorphic conversational chat interface complete with animated CSS loaders and fully responsive design.

---

## 🛠️ Architecture / Tech Stack

- **Backend**: FastAPI, Python
- **AI / Agentic Framework**: Langchain (Agents, Tools, Memory, RAG chain)
- **Local Embeddings**: `HuggingFaceEmbeddings` (`BAAI/bge-small-en-v1.5`)
- **Vector Store**: FAISS
- **External APIs Options**:
    - **Google GenAI** (for Visual Pest Identification & TTS)
    - **Groq** (for fast remote inference)
    - **Ollama** (for `kimi-k2.5:cloud` local inference)
- **Frontend**: Vanilla HTML / CSS / JS (fetch API driven)

---

## 🚀 Setup & Installation

### 1. Prerequisites
- Python 3.9+ 
- (Optional but recommended) [Ollama](https://ollama.com/) established locally if you want to run local models like `kimi-k2.5:cloud`.

### 2. Environment Setup
Clone the repository, then set up a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On macOS/Linux
# venv\Scripts\activate  # On Windows
```

Install the typical dependencies:
```bash
pip install fastapi uvicorn langchain langchain-community langchain-ollama langchain-groq langchain-google-genai pypdf faiss-cpu sentence-transformers deep-translator gTTS
```

### 3. Environment Variables
Create a `.env` file in the root directory. You need to provide keys for the cloud models you intend to use:

```env
GROQ_API_KEY="your_groq_api_key_here"
GOOGLE_API_KEY="your_google_api_key_here"  # Required for Pest Identifier Vision & TTS!
```

### 4. Provide Knowledge Base Data
Place your Agricultural PDF documents in the local directory (by default, the application looks for `soyabean.pdf` or creates a fallback context if not found).

---

## 💡 Usage

### 1. Start the API Backend
To spin up the FastAPI server, run:
```bash
python main.py
```
*The server will start listening on `http://127.0.0.1:8000`. Upon startup, it will automatically embed the initial agricultural PDFs.*

### 2. Launch the Application
Simply open `index.html` in any modern web browser (Chrome/Edge/Firefox).
No front-end server is required, it works straight out of the box!

---

## ⚙️ Core Components Overview

- `main.py`: The main controller and API. Initializes the RAG chain, loads documents into the FAISS vectorspace, configures LLM Agents with tool definitions, and mounts FastAPI endpoints (`/query`, `/analyze-image`, `/tts`). 
- `index.html`: The monolithic view front-end containing the stunning semantic layout, animations, inline SVGs, and Vanilla JS fetch logic that communicates with the backend.
- `.env`: Holds the secret parameters for LLM endpoints.
- `favicon.png` / `Logo.png`: Visual branding assets heavily integrated into the glass window interface.
