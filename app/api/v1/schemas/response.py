# app/api/v1/schemas/response.py

from pydantic import BaseModel
from typing import List, Dict, Optional


class SentimentDist(BaseModel):
    count: int
    percentage: float


class ProblemItem(BaseModel):
    category: str
    count: int
    percentage: float
    severity: str = "moderate"
    top_quotes: List[str] = []


class AspectSentiment(BaseModel):
    positive: int = 0
    negative: int = 0
    neutral: int = 0
    total: int = 0
    avg_score: float = 0.0


class ReviewData(BaseModel):
    title: str
    text: str
    rating: Optional[int]
    sentiment_label: str
    sentiment_score: float
    problems: List[str]
    aspects: Dict[str, str]


class AnalysisResponse(BaseModel):
    """Seulement des données, pas de charts, pas de texte"""
    hotel_name: str
    total_reviews: int
    average_rating: float
    sentiment_distribution: Dict[str, SentimentDist]
    rating_distribution: Dict[int, int]
    top_problems: List[ProblemItem]
    aspect_sentiments: Dict[str, AspectSentiment]
    reviews: List[ReviewData]