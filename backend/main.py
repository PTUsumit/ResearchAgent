from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Dict, Any
import json
import asyncio

from scraper import get_papers, search_arxiv
from agent import optimize_query, analyze_papers, answer_follow_up

app = FastAPI(title="AI Research Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SearchRequest(BaseModel):
    query: str
    max_results: int = 5

class ChatRequest(BaseModel):
    query: str
    papers: List[Dict[str, Any]]
    history: List[Dict[str, str]]

@app.post("/api/search")
async def search_endpoint(req: SearchRequest):
    async def event_generator():
        try:
            # 1. Optimize query
            yield f"event: status\ndata: {json.dumps({'message': 'Optimizing query...'})}\n\n"
            await asyncio.sleep(0.1)
            optimized = optimize_query(req.query)
            
            # 2. Search web
            yield f"event: status\ndata: {json.dumps({'message': 'Searching web...'})}\n\n"
            await asyncio.sleep(0.1)
            urls = search_arxiv(optimized, max_results=req.max_results)
            
            if not urls:
                yield f"event: error\ndata: {json.dumps({'message': 'No papers found. Please try different keywords.'})}\n\n"
                return

            # 3. Extracting abstracts (scrapping)
            yield f"event: status\ndata: {json.dumps({'message': 'Opening arXiv pages and extracting abstracts...'})}\n\n"
            await asyncio.sleep(0.1)
            
            from scraper import scrape_arxiv_page
            papers = []
            for url in urls:
                if not any(p.get("arxiv_url") == url for p in papers):
                    paper_data = scrape_arxiv_page(url)
                    if paper_data["title"]:
                        papers.append(paper_data)
            
            if not papers:
                yield f"event: error\ndata: {json.dumps({'message': 'Failed to extract papers. Suggest broader search.'})}\n\n"
                return

            # 4. Ranking & Summarizing
            yield f"event: status\ndata: {json.dumps({'message': 'Ranking papers and generating AI summaries...'})}\n\n"
            await asyncio.sleep(0.1)
            analyzed_papers = analyze_papers(req.query, papers)
            
            # 5. Done
            yield f"event: status\ndata: {json.dumps({'message': 'Done.'})}\n\n"
            yield f"event: result\ndata: {json.dumps({'papers': analyzed_papers})}\n\n"
            
        except Exception as e:
            yield f"event: error\ndata: {json.dumps({'message': str(e)})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest):
    try:
        answer = answer_follow_up(req.history, req.papers, req.query)
        return {"answer": answer}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
