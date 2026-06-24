"""
Groq LLM Analyzer - Intelligence artificielle pour l'analyse des avis
"""
import os
import json
import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

try:
    from groq import Groq
    HAS_GROQ = True
except ImportError:
    HAS_GROQ = False


@dataclass
class ReviewAnalysis:
    """Résultat d'analyse d'un review par Groq"""
    sentiment: str  # "positive", "negative", "neutral", "mixed"
    sentiment_score: float  # -1.0 to 1.0
    problems: List[Dict[str, Any]]  # Liste des problèmes détectés
    aspects: Dict[str, Dict]  # Sentiment par aspect
    summary: str  # Résumé du review
    key_quotes: List[str]  # Citations importantes


class GroqReviewAnalyzer:
    """
    Analyzer utilisant Groq LLM pour une compréhension profonde des avis
    """
    
    SYSTEM_PROMPT = """You are an expert hotel review analyst. Analyze the given hotel review and extract structured information.

Return ONLY a valid JSON object with this exact structure:
{
    "sentiment": "positive|negative|neutral|mixed",
    "sentiment_score": <float between -1.0 and 1.0>,
    "problems": [
        {
            "category": "wifi|cleanliness|service|noise|food|room|location|value|other",
            "severity": "minor|moderate|severe|critical",
            "description": "brief description of the issue",
            "quote": "exact quote from the review"
        }
    ],
    "aspects": {
        "wifi": {"sentiment": "positive|negative|neutral", "score": <float>},
        "cleanliness": {"sentiment": "positive|negative|neutral", "score": <float>},
        "service": {"sentiment": "positive|negative|neutral", "score": <float>},
        "noise": {"sentiment": "positive|negative|neutral", "score": <float>},
        "food": {"sentiment": "positive|negative|neutral", "score": <float>},
        "room": {"sentiment": "positive|negative|neutral", "score": <float>},
        "location": {"sentiment": "positive|negative|neutral", "score": <float>},
        "value": {"sentiment": "positive|negative|neutral", "score": <float>}
    },
    "summary": "one sentence summary",
    "key_quotes": ["important quote 1", "important quote 2"]
}

Rules:
- If the review mentions both good and bad things, sentiment is "mixed"
- sentiment_score reflects the overall feeling (-1 = terrible, 1 = amazing)
- Only include problems with negative or neutral aspect sentiment
- Be precise with quotes - use exact text from the review
- "severity" should reflect how bad the problem is for the guest experience
"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("Groq API key required. Set GROQ_API_KEY env var or pass api_key parameter.")
        
        if HAS_GROQ:
            self.client = Groq(api_key=self.api_key)
        else:
            raise ImportError("groq package not installed. Run: pip install groq")
        
        # Model selection - llama-3.1-70b is fast and good for this task
        self.model = "llama-3.1-70b-versatile"
    
    def analyze_single_review(self, review_text: str, title: str = "") -> ReviewAnalysis:
        """
        Analyse un seul review avec Groq LLM
        """
        # Combine title and text for context
        full_text = f"{title}. {review_text}" if title else review_text
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": f"Analyze this hotel review:\n\n{full_text}"}
                ],
                temperature=0.1,  # Low temperature for consistent results
                max_tokens=1000,
                response_format={"type": "json_object"}
            )
            
            # Parse JSON response
            result = json.loads(response.choices[0].message.content)
            
            return ReviewAnalysis(
                sentiment=result.get("sentiment", "neutral"),
                sentiment_score=result.get("sentiment_score", 0.0),
                problems=result.get("problems", []),
                aspects=result.get("aspects", {}),
                summary=result.get("summary", ""),
                key_quotes=result.get("key_quotes", [])
            )
            
        except Exception as e:
            print(f"Groq error: {e}")
            # Fallback to basic analysis
            return self._fallback_analysis(review_text)
    
    def analyze_batch(self, reviews: List[Dict], batch_size: int = 5) -> List[ReviewAnalysis]:
        """
        Analyse plusieurs reviews en batch (plus efficace)
        """
        results = []
        
        for i in range(0, len(reviews), batch_size):
            batch = reviews[i:i + batch_size]
            
            # Build batch prompt
            batch_text = ""
            for idx, review in enumerate(batch):
                batch_text += f"\n--- REVIEW {idx + 1} ---\n"
                batch_text += f"Title: {review.get('title', '')}\n"
                batch_text += f"Text: {review.get('text', '')}\n"
            
            batch_prompt = f"""Analyze these {len(batch)} hotel reviews. 
For EACH review, return a separate JSON object with the same structure as before.
Return as a JSON array: [{{review1}}, {{review2}}, ...]

Reviews:{batch_text}"""
            
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self.SYSTEM_PROMPT},
                        {"role": "user", "content": batch_prompt}
                    ],
                    temperature=0.1,
                    max_tokens=2000,
                    response_format={"type": "json_object"}
                )
                
                # Parse batch response
                content = response.choices[0].message.content
                
                # Try to parse as array first
                try:
                    batch_results = json.loads(content)
                    if isinstance(batch_results, list):
                        results.extend([
                            ReviewAnalysis(
                                sentiment=r.get("sentiment", "neutral"),
                                sentiment_score=r.get("sentiment_score", 0.0),
                                problems=r.get("problems", []),
                                aspects=r.get("aspects", {}),
                                summary=r.get("summary", ""),
                                key_quotes=r.get("key_quotes", [])
                            )
                            for r in batch_results
                        ])
                    else:
                        # Single object returned
                        results.append(ReviewAnalysis(
                            sentiment=batch_results.get("sentiment", "neutral"),
                            sentiment_score=batch_results.get("sentiment_score", 0.0),
                            problems=batch_results.get("problems", []),
                            aspects=batch_results.get("aspects", {}),
                            summary=batch_results.get("summary", ""),
                            key_quotes=batch_results.get("key_quotes", [])
                        ))
                except:
                    # Fallback: analyze individually
                    for review in batch:
                        results.append(self.analyze_single_review(
                            review.get('text', ''),
                            review.get('title', '')
                        ))
                        
            except Exception as e:
                print(f"Batch error: {e}")
                # Fallback to individual analysis
                for review in batch:
                    results.append(self.analyze_single_review(
                        review.get('text', ''),
                        review.get('title', '')
                    ))
        
        return results
    
    def _fallback_analysis(self, text: str) -> ReviewAnalysis:
        """Analyse de secours si Groq échoue"""
        from nltk.sentiment.vader import SentimentIntensityAnalyzer
        
        analyzer = SentimentIntensityAnalyzer()
        scores = analyzer.polarity_scores(text)
        
        compound = scores['compound']
        sentiment = "positive" if compound >= 0.05 else "negative" if compound <= -0.05 else "neutral"
        
        return ReviewAnalysis(
            sentiment=sentiment,
            sentiment_score=compound,
            problems=[],
            aspects={},
            summary="",
            key_quotes=[]
        )
    
    def generate_dashboard_data(self, analyses: List[ReviewAnalysis], hotel_name: str) -> Dict:
        """
        Génère les données du dashboard à partir des analyses Groq
        """
        total = len(analyses)
        
        # Sentiment distribution
        sentiments = {"positive": 0, "negative": 0, "neutral": 0, "mixed": 0}
        total_score = 0
        
        for a in analyses:
            sentiments[a.sentiment] += 1
            total_score += a.sentiment_score
        
        avg_sentiment = total_score / total if total > 0 else 0
        
        # Convert mixed to negative for simplicity in dashboard
        negative_count = sentiments["negative"] + sentiments["mixed"]
        
        # Rating estimation from sentiment score (-1 to 1 → 1 to 5)
        avg_rating = round((avg_sentiment + 1) * 2.5, 1)
        avg_rating = max(1, min(5, avg_rating))
        
        # Aggregate problems with severity weighting
        problem_counts = {}
        severity_weights = {"minor": 1, "moderate": 2, "severe": 3, "critical": 4}
        
        for a in analyses:
            for p in a.problems:
                cat = p["category"]
                weight = severity_weights.get(p.get("severity", "moderate"), 2)
                
                if cat not in problem_counts:
                    problem_counts[cat] = {
                        "count": 0,
                        "weighted_count": 0,
                        "quotes": [],
                        "descriptions": []
                    }
                
                problem_counts[cat]["count"] += 1
                problem_counts[cat]["weighted_count"] += weight
                problem_counts[cat]["quotes"].append(p.get("quote", ""))
                problem_counts[cat]["descriptions"].append(p.get("description", ""))
        
        # Sort by weighted count
        sorted_problems = sorted(
            problem_counts.items(),
            key=lambda x: x[1]["weighted_count"],
            reverse=True
        )
        
        # Build top problems
        total_negative = negative_count if negative_count > 0 else 1
        top_problems = []
        
        for cat, data in sorted_problems[:10]:
            pct = round(data["count"] / total_negative * 100, 1)
            top_problems.append({
                "category": cat,
                "count": data["count"],
                "percentage": pct,
                "severity_score": data["weighted_count"],
                "top_quotes": data["quotes"][:3],
                "descriptions": list(set(data["descriptions"]))[:3]
            })
        
        # Aspect sentiment aggregation
        aspect_stats = {}
        for a in analyses:
            for aspect, data in a.aspects.items():
                if aspect not in aspect_stats:
                    aspect_stats[aspect] = {"positive": 0, "negative": 0, "neutral": 0, "total": 0}
                
                sentiment = data.get("sentiment", "neutral")
                aspect_stats[aspect][sentiment] += 1
                aspect_stats[aspect]["total"] += 1
        
        # Generate AI insights with LLM
        insights = self._generate_llm_insights(analyses, hotel_name, top_problems)
        
        return {
            "hotel_name": hotel_name,
            "total_reviews": total,
            "average_rating": avg_rating,
            "sentiment_distribution": {
                "positive": {
                    "count": sentiments["positive"],
                    "percentage": round(sentiments["positive"] / total * 100, 1)
                },
                "negative": {
                    "count": negative_count,
                    "percentage": round(negative_count / total * 100, 1)
                },
                "neutral": {
                    "count": sentiments["neutral"],
                    "percentage": round(sentiments["neutral"] / total * 100, 1)
                }
            },
            "rating_distribution": self._estimate_rating_distribution(analyses),
            "top_problems": top_problems,
            "aspect_sentiments": aspect_stats,
            "ai_insights": insights,
            "llm_analyzed": True
        }
    
    def _generate_llm_insights(self, analyses: List[ReviewAnalysis], hotel_name: str, top_problems: List[Dict]) -> str:
        """Génère des insights avec Groq LLM"""
        
        # Build summary of all problems
        problem_summary = "\n".join([
            f"- {p['category']}: mentioned {p['count']} times ({p['percentage']}% of complaints). Examples: {', '.join(p['top_quotes'][:2])}"
            for p in top_problems[:5]
        ])
        
        # Get some representative quotes
        all_quotes = []
        for a in analyses:
            all_quotes.extend(a.key_quotes)
        
        quotes_sample = "\n".join([f"- \"{q}\"" for q in all_quotes[:10]])
        
        prompt = f"""You are a hotel management consultant. Based on the following guest review analysis, write a detailed, actionable report.

Hotel: {hotel_name}
Total Reviews Analyzed: {len(analyses)}

Top Problems:
{problem_summary}

Representative Guest Quotes:
{quotes_sample}

Write a professional report in this format:
1. Executive Summary (2-3 sentences)
2. Key Findings (bullet points)
3. Top Priority Issues (ranked by impact)
4. Specific Recommendations (actionable steps)
5. Positive Aspects to Maintain (what guests love)

Be specific, professional, and actionable. Use the exact guest quotes to support your points."""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert hotel management consultant. Write concise, actionable reports."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1500
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"LLM insights error: {e}")
            return self._generate_basic_insights(hotel_name, top_problems)
    
    def _generate_basic_insights(self, hotel_name: str, top_problems: List[Dict]) -> str:
        """Insights de base si Groq échoue"""
        lines = [f"{hotel_name} Review Analysis\n"]
        
        if top_problems:
            main = top_problems[0]
            lines.append(f"\nMain Issue: {main['category'].upper()}")
            lines.append(f"Affects {main['percentage']}% of negative reviews.")
            lines.append(f"Guest quotes: {', '.join(main['top_quotes'][:2])}")
        
        lines.append("\nRecommendations:")
        for i, p in enumerate(top_problems[:3], 1):
            lines.append(f"{i}. Address {p['category']} issues urgently.")
        
        return "\n".join(lines)
    
    def _estimate_rating_distribution(self, analyses: List[ReviewAnalysis]) -> Dict[int, int]:
        """Estime la distribution des ratings à partir des sentiment scores"""
        distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        
        for a in analyses:
            # Convert -1 to 1 score to 1 to 5 stars
            score = a.sentiment_score
            if score <= -0.6:
                rating = 1
            elif score <= -0.2:
                rating = 2
            elif score <= 0.2:
                rating = 3
            elif score <= 0.6:
                rating = 4
            else:
                rating = 5
            
            distribution[rating] += 1
        
        return distribution