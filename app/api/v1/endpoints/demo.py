"""
Demo Endpoints - Pour tester sans scraping
"""
from fastapi import APIRouter
from datetime import datetime

from app.api.v1.schemas.request import DemoRequest
from app.api.v1.schemas.response import AnalysisResponse
from app.core.analyzer import VaderAnalyzer
from app.core.visualizer import ChartVisualizer

router = APIRouter()

DEMO_REVIEWS = [
    {"title": "Terrible WiFi and dirty room", "text": "The WiFi was absolutely terrible, could not even load a webpage. The room was dirty with stains on the carpet and mold in the bathroom. The staff at the front desk were rude when I complained.", "rating": 2, "review_date": "2024-01-15"},
    {"title": "Amazing experience!", "text": "Absolutely loved this hotel! The staff were incredibly helpful and polite. The room was spotlessly clean and spacious. The restaurant served delicious food and the breakfast buffet was outstanding.", "rating": 5, "review_date": "2024-03-10"},
    {"title": "Good but could be better", "text": "Overall a decent stay. The room was clean and the bed comfortable. However, the WiFi kept disconnecting in the evenings. The breakfast was good but limited options.", "rating": 4, "review_date": "2024-04-05"},
    {"title": "Worst service ever", "text": "The receptionist was incredibly rude from the moment we arrived. We waited 30 minutes to check in despite having a reservation. The manager refused to speak with us about our complaints.", "rating": 1, "review_date": "2024-06-10"},
]


@router.post("/demo", response_model=AnalysisResponse)
async def demo_vader(request: Optional[DemoRequest] = None):
    """Demo avec VADER"""
    start_time = datetime.now()
    
    include_charts = request.include_charts if request else True
    
    analyzer = VaderAnalyzer()
    analyses = analyzer.analyze_all(DEMO_REVIEWS)
    dashboard_data = analyzer.generate_dashboard(analyses, "Demo Hotel")
    
    charts = None
    if include_charts:
        viz = ChartVisualizer()
        charts = viz.generate_all(dashboard_data)
    
    return {
        **dashboard_data,
        "charts": charts,
        "analysis_method": "VADER (Demo)",
        "processing_time": str(datetime.now() - start_time),
        "status": "success (demo)"
    }