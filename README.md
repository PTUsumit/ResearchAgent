# AI Research Assistant 🤖📚

An intelligent, full-stack application that transforms natural language queries into optimized academic searches, discovers research papers from arXiv, and synthesizes the findings using advanced AI models. 

Built with a **Python FastAPI** backend and a **Vue 3** frontend, featuring a stunning glassmorphism design.

---

## 🌟 Key Features

- **No Official API Required:** The agent autonomously searches DuckDuckGo/arXiv and scrapes HTML directly, relying entirely on web browsing capabilities.
- **Query Optimization:** Automatically rewrites your natural language questions into precise academic keyword searches.
- **AI Synthesis:** Generates a structured 150-word AI summary (Problem, Method, Contributions, Limitations) for every discovered paper.
- **Relevance Ranking:** Semantically ranks papers based on how well they answer your specific query, displaying a percentage match ring.
- **Context-Aware Follow-up Chat:** Ask complex comparative questions about the retrieved papers in a dedicated chat interface.
- **Premium UI:** Dark mode, glassmorphism panels, live streaming Server-Sent Events (SSE) status updates, and micro-animations.

---

## 🚀 Getting Started

To run this project locally, you will need to start both the Python backend and the Vue frontend.

### Prerequisites
- Python 3.9+
- Node.js 18+
- An [OpenRouter API Key](https://openrouter.ai/) (Or Gemini API Key)

### 1. Backend Setup

The backend handles web scraping and AI inference.

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv myenv
   # Windows:
   myenv\Scripts\activate
   # Mac/Linux:
   source myenv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure your API key:
   - Copy `.env.example` to `.env`
   - Open `.env` and add your OpenRouter API key:
     ```env
     OPENROUTER_API_KEY="sk-or-v1-..."
     ```
5. Start the server:
   ```bash
   uvicorn main:app --reload
   ```
   *The backend will run at `http://localhost:8000`*

### 2. Frontend Setup

The frontend provides the interactive user interface.

1. Open a **new terminal window** and navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install Node dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
4. **Open the App:** `Ctrl+Click` the local link provided in the terminal (usually `http://localhost:5173`).

---

## 💡 How to Search

1. **Enter a Query:** Use natural, conversational language in the search bar. 
   - *Example:* "What are the latest architectures for multimodal LLMs in robotics?"
2. **Watch the Process:** The UI will display live updates as the AI Agent optimizes your query, searches the web, downloads arXiv HTML pages, and extracts abstracts.
3. **Review Results:** Browse the AI-generated summaries and relevance scores.
4. **Ask Follow-ups:** Scroll down to the chat interface to ask questions strictly constrained to the papers retrieved. (e.g., "Which of these papers focuses on reinforcement learning?")
