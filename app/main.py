"""
Hotel Review Intelligence API - Entry Point
C'est le fichier principal qui démarre l'application FastAPI
"""

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

# Import de la configuration
from app.config import settings

# Import du routeur principal (regroupe tous les endpoints)
from app.api.v1.router import api_router



app = FastAPI(
    # Titre qui apparaît dans la documentation Swagger
    title=settings.APP_NAME,
    
    # Description longue (aussi dans Swagger)
    description="""
    ## NLP-Powered Hotel Review Analyzer
    
    **Two analysis modes:**
    
    1. **VADER** (`/analyze`) - Fast, keyword-based, free
    2. **Groq LLM** (`/analyze/groq`) - Smart, context-aware
    
    ### Features:
    - Web scraping from review sites
    - Sentiment analysis
    - Problem classification (WiFi, Cleanliness, Service, Noise, Food, Room, Location, Value)
    - AI-generated insights
    - Chart generation (base64)
    """,
    
    # Version de l'API
    version=settings.APP_VERSION,
    
    # URL de la documentation Swagger UI
    docs_url="/docs",
    
    # URL de la documentation ReDoc
    redoc_url="/redoc"
)


# ═══════════════════════════════════════════════════════════════════════
# ENREGISTREMENT DES ROUTES (ENDPOINTS)
# ═══════════════════════════════════════════════════════════════════════

# Toutes les routes sont dans app/api/v1/router.py
# Le prefix "/api/v1" signifie que tous les endpoints commenceront par /api/v1
# Exemple: /api/v1/health, /api/v1/analyze, etc.

app.include_router(api_router, prefix="/api/v1")


# ═══════════════════════════════════════════════════════════════════════
# ROUTE RACINE (Page d'accueil)
# ═══════════════════════════════════════════════════════════════════════

@app.get("/", response_class=HTMLResponse)
async def root():
    """
    Page d'accueil de l'API
    Accessible sur: http://localhost:8000/
    """
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Hotel Review Intelligence API</title>
        <style>
            body { 
                font-family: 'Segoe UI', Arial, sans-serif; 
                max-width: 800px; 
                margin: 50px auto; 
                padding: 20px; 
                background: #f5f7fa; 
            }
            .card { 
                background: white; 
                border-radius: 12px; 
                padding: 30px; 
                box-shadow: 0 4px 20px rgba(0,0,0,0.08); 
            }
            h1 { color: #2c3e50; }
            .endpoint { 
                background: #f8f9fa; 
                border-left: 4px solid #3498db; 
                padding: 15px; 
                margin: 10px 0; 
                border-radius: 6px; 
            }
            .btn { 
                display: inline-block; 
                background: #3498db; 
                color: white; 
                padding: 12px 24px; 
                text-decoration: none; 
                border-radius: 6px; 
                margin-top: 20px; 
            }
        </style>
    </head>
    <body>
        <div class="card">
            <h1>🏨 Hotel Review Intelligence API</h1>
            <p>NLP-Powered Hotel Review Analyzer</p>
            
            <h3>📡 Endpoints</h3>
            <div class="endpoint">
                <strong>POST /api/v1/analyze</strong> - VADER Analysis (Fast & Free)
            </div>
            <div class="endpoint">
                <strong>POST /api/v1/analyze/groq</strong> - Groq LLM Analysis (Smart)
            </div>
            <div class="endpoint">
                <strong>POST /api/v1/demo</strong> - Demo Mode (No scraping)
            </div>
            <div class="endpoint">
                <strong>GET /api/v1/health</strong> - Health Check
            </div>
            
            <a href="/docs" class="btn">📖 API Documentation</a>
        </div>
    </body>
    </html>
    """