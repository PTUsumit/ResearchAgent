from openai import OpenAI
import os
import json
import logging
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Fallback to GEMINI_API_KEY if not renamed
api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("GEMINI_API_KEY")

if api_key:
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )
    # Using GPT-4o-mini via OpenRouter for fast and cheap processing
    MODEL = "openai/gpt-4o-mini"
else:
    logger.warning("OPENROUTER_API_KEY is not set.")
    client = None

def optimize_query(user_query: str) -> str:
    if not client: return user_query
    
    prompt = f"""
    You are an expert academic research assistant.
    Convert the following user request into a concise search query consisting ONLY of keywords.
    Do NOT include operators like 'site:arxiv.org' or quotes. Just the keywords.
    
    User request: {user_query}
    
    Optimized keywords:
    """
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"Query optimization failed: {e}")
        return user_query

def analyze_papers(user_query: str, papers: list) -> list:
    if not client or not papers: return papers

    papers_context = []
    for i, p in enumerate(papers):
        papers_context.append(f"--- Paper {i+1} ---\nTitle: {p['title']}\nAbstract: {p['abstract'][:1500]}")
    
    context_str = "\n\n".join(papers_context)
    
    prompt = f"""
    You are an expert AI research assistant.
    Analyze the following academic papers based on the user's research query: "{user_query}"
    
    For each paper, you must provide:
    1. A relevance score from 0 to 100 representing how well it answers the user query.
    2. A structured summary (approx 150 words) with these exact sections (using Markdown bullet points):
       - What problem does this paper solve?
       - Main idea
       - Method used
       - Key contribution
       - Strengths
       - Possible limitations
       
    Return the result strictly as a JSON array of objects, in the exact same order as the papers were provided.
    Format exactly like this example (do not wrap in markdown code blocks like ```json):
    [
      {{
        "relevance_score": 95,
        "ai_summary": "..."
      }}
    ]
    
    Papers:
    {context_str}
    """
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}]
        )
        content = response.choices[0].message.content.strip()
        
        # Clean up markdown code blocks if the model still adds them
        if content.startswith("```json"):
            content = content[7:]
        elif content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()
            
        analysis_data = json.loads(content)
        
        for i, analysis in enumerate(analysis_data):
            if i < len(papers):
                papers[i]["relevance_score"] = analysis.get("relevance_score", 0)
                papers[i]["ai_summary"] = analysis.get("ai_summary", "Summary generation failed.")
                
        papers.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
        return papers
    except Exception as e:
        logger.error(f"Paper analysis failed: {e}")
        for p in papers:
            p["relevance_score"] = 0
            p["ai_summary"] = "Analysis failed."
        return papers

def answer_follow_up(history: list, papers: list, user_query: str) -> str:
    if not client: return "AI is not configured."
    
    papers_context = []
    for i, p in enumerate(papers):
        papers_context.append(
            f"Paper {i+1}: {p['title']}\n"
            f"Authors: {', '.join(p['authors'])}\n"
            f"Summary: {p.get('ai_summary', '')}\n"
            f"Abstract: {p['abstract'][:1000]}"
        )
    
    context_str = "\n\n".join(papers_context)
    
    system_prompt = f"""
    You are a helpful AI research assistant. Answer follow-up questions about the papers below.
    You MUST answer ONLY using the information provided in the Context Papers.
    If the answer is not in the context, state that you don't know based on the provided papers.
    
    Context Papers:
    {context_str}
    """
    
    messages = [{"role": "system", "content": system_prompt}]
    
    for msg in history:
        # the history contains roles 'user' and 'assistant' matching OpenAI standard
        messages.append({"role": msg["role"], "content": msg["content"]})
        
    messages.append({"role": "user", "content": user_query})
    
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Follow up failed: {e}")
        return "An error occurred answering your question."
