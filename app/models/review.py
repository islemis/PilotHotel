"""
Data Models - Structure des données
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime


@dataclass
class Review:
    """Représente un avis d'hôtel"""
    text: str
    title: str = ""
    rating: Optional[int] = None
    review_date: str = ""
    author: str = "Anonymous"
    date_of_stay: str = ""
    trip_type: str = "Unknown"
    source_url: str = ""  # URL de la source (generic)


@dataclass
class SentimentResult:
    """Résultat d'analyse sentimentale"""
    label: str  # positive, negative, neutral, mixed
    score: float  # -1.0 to 1.0
    confidence: float = 1.0


@dataclass
class Problem:
    """Problème détecté dans un avis"""
    category: str
    severity: str  # minor, moderate, severe, critical
    description: str
    quote: str
    sentiment: str = "negative"


@dataclass
class ReviewAnalysis:
    """Analyse complète d'un avis"""
    review: Review
    sentiment: SentimentResult
    problems: List[Problem] = field(default_factory=list)
    aspects: Dict[str, Dict] = field(default_factory=dict)
    summary: str = ""
    key_quotes: List[str] = field(default_factory=list)
    analyzed_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "review": {
                "title": self.review.title,
                "text": self.review.text[:200] + "..." if len(self.review.text) > 200 else self.review.text,
                "rating": self.review.rating,
                "date": self.review.review_date
            },
            "sentiment": {
                "label": self.sentiment.label,
                "score": self.sentiment.score
            },
            "problems": [p.__dict__ for p in self.problems],
            "aspects": self.aspects,
            "summary": self.summary,
            "key_quotes": self.key_quotes
        }