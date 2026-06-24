"""
Pydantic Request Models - Validation des entrées
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, Literal


class AnalyzeRequest(BaseModel):
    """Requête d'analyse standard (VADER)"""
    url: str = Field(
        ...,
        description="URL de la page d'avis ou 'demo' pour le mode démo",
        examples=["https://www.example.com/hotel/reviews", "demo"]
    )
    max_reviews: int = Field(
        default=100,
        ge=1,
        le=500,
        description="Nombre maximum d'avis à analyser"
    )
    include_charts: bool = Field(
        default=True,
        description="Inclure les graphiques en base64"
    )
    use_selenium: bool = Field(
        default=False,
        description="Utiliser Selenium pour le scraping"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "url": "demo",
                "max_reviews": 100,
                "include_charts": True,
                "use_selenium": False
            }
        }


class GroqAnalyzeRequest(BaseModel):
    """Requête d'analyse Groq LLM (plus intelligente)"""
    url: str = Field(
        ...,
        description="URL de la page d'avis ou 'demo'",
        examples=["https://www.example.com/hotel/reviews", "demo"]
    )
    max_reviews: int = Field(
        default=50,
        ge=1,
        le=200,
        description="Nombre max d'avis (plus bas pour Groq = coût API)"
    )
    include_charts: bool = Field(
        default=True,
        description="Inclure les graphiques en base64"
    )
    use_selenium: bool = Field(
        default=False,
        description="Utiliser Selenium pour le scraping"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "url": "demo",
                "max_reviews": 50,
                "include_charts": True
            }
        }


class DemoRequest(BaseModel):
    """Requête demo simple"""
    include_charts: bool = Field(default=True)
    analysis_type: Literal["vader", "groq"] = Field(default="vader")