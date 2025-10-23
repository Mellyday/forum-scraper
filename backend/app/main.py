from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .schemas import ScrapeRequest, ScrapeResponse
from .services.scraper import scrape_thread

app = FastAPI(title='Liquidify Scraper API')

# Allow local dev frontends
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

@app.post('/api/scrape', response_model=ScrapeResponse)
def api_scrape(req: ScrapeRequest):
    try:
        return scrape_thread(req)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
