# app/api/v1/endpoints/analyze.py

from fastapi import APIRouter
from datetime import datetime
from app.api.v1.schemas.request import AnalyzeRequest
from app.api.v1.schemas.response import AnalysisResponse
from app.core.scraper import HotelScraper
from app.core.analyzer import VaderAnalyzer

router = APIRouter()

DEMO_REVIEWS = [
    {"title": "Terrible WiFi", "text": "The WiFi was absolutely terrible...", "rating": 2, "review_date": "2024-01-15"},
    {"title": "Amazing!", "text": "Absolutely loved this hotel!", "rating": 5, "review_date": "2024-03-10"},
    # ... etc
]

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze(request: AnalyzeRequest):
    """Retourne UNIQUEMENT des données brutes pour visualisation frontend"""
    
    # 1. Get reviews
    if request.url == "demo":
        reviews = DEMO_REVIEWS
        hotel_name = "Demo Hotel"
    else:
        scraper = HotelScraper()
        reviews, hotel_name = scraper.scrape(request.url, request.max_reviews)
    
    # 2. Analyze
    analyzer = VaderAnalyzer()
    analyses = analyzer.analyze_all(reviews)
    
    # 3. Build response (NO charts, NO text, JUST data)
    return build_analysis_response(analyses, hotel_name)


def build_analysis_response(analyses, hotel_name):
    """Construit la réponse avec SEULEMENT des données"""
    
    from collections import Counter
    
    total = len(analyses)
    ratings = [a['rating'] for a in analyses if a['rating']]
    avg_rating = round(sum(ratings)/len(ratings), 1) if ratings else 0
    
    # Sentiment distribution
    sentiments = Counter(a['sentiment']['label'] for a in analyses)
    sentiment_dist = {
        "positive": {"count": sentiments.get('positive', 0), 
                     "percentage": round(sentiments.get('positive', 0)/total*100, 1)},
        "negative": {"count": sentiments.get('negative', 0), 
                     "percentage": round(sentiments.get('negative', 0)/total*100, 1)},
        "neutral": {"count": sentiments.get('neutral', 0), 
                    "percentage": round(sentiments.get('neutral', 0)/total*100, 1)}
    }
    
    # Rating distribution
    rating_dist = dict(sorted(Counter(ratings).items()))
    
    # Problems
    negative_reviews = [a for a in analyses if a['sentiment']['label'] == 'negative']
    problem_counts = Counter()
    for a in negative_reviews:
        for p in a['problems']:
            problem_counts[p] += 1
    
    total_neg = len(negative_reviews) or 1
    top_problems = [
        {
            "category": cat,
            "count": count,
            "percentage": round(count/total_neg*100, 1),
            "severity": "moderate",
            "top_quotes": []
        }
        for cat, count in problem_counts.most_common(10)
    ]
    
    # Aspect sentiments
    aspect_stats = {}
    for a in analyses:
        for aspect, data in a.get('aspect_sentiments', {}).items():
            if aspect not in aspect_stats:
                aspect_stats[aspect] = {"positive": 0, "negative": 0, "neutral": 0, "total": 0, "avg_score": 0.0}
            aspect_stats[aspect][data.get('sentiment', 'neutral')] += 1
            aspect_stats[aspect]["total"] += 1
            aspect_stats[aspect]["avg_score"] += data.get('score', 0)
    
    for aspect in aspect_stats:
        if aspect_stats[aspect]["total"] > 0:
            aspect_stats[aspect]["avg_score"] = round(
                aspect_stats[aspect]["avg_score"] / aspect_stats[aspect]["total"], 2
            )
    
    # Reviews data
    reviews_data = [
        {
            "title": a['title'],
            "text": a['text'][:200] + "..." if len(a['text']) > 200 else a['text'],
            "rating": a['rating'],
            "sentiment_label": a['sentiment']['label'],
            "sentiment_score": a['sentiment']['compound'],
            "problems": list(a['problems'].keys()),
            "aspects": {k: v['sentiment'] for k, v in a.get('aspect_sentiments', {}).items()}
        }
        for a in analyses
    ]
    
    return {
        "hotel_name": hotel_name,
        "total_reviews": total,
        "average_rating": avg_rating,
        "sentiment_distribution": sentiment_dist,
        "rating_distribution": rating_dist,
        "top_problems": top_problems,
        "aspect_sentiments": aspect_stats,
        "reviews": reviews_data
    }