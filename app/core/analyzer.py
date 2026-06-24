"""
NLP Review Analyzer - Sentiment, Problem Classification, AI Insights
"""
import re
from collections import Counter, defaultdict
from typing import List, Dict, Any

try:
    from nltk.sentiment.vader import SentimentIntensityAnalyzer
    import nltk
    for pkg in ['punkt', 'stopwords', 'vader_lexicon', 'wordnet']:
        try: nltk.data.find(f'tokenizers/{pkg}' if pkg=='punkt' else f'corpora/{pkg}')
        except: nltk.download(pkg, quiet=True)
    HAS_NLTK = True
except ImportError:
    HAS_NLTK = False


class VaderAnalyzer:
    """NLP analysis: sentiment, problem classification, AI insights"""
    
    PROBLEM_CATEGORIES = {
        'wifi': ['wifi', 'internet', 'connection', 'network', 'wireless', 'broadband', 'signal', 'online', 'connectivity', 'wi-fi', 'wlan', 'ethernet'],
        'cleanliness': ['clean', 'dirty', 'filthy', 'hygiene', 'stain', 'mold', 'mould', 'dust', 'smell', 'odor', 'odour', 'cockroach', 'bug', 'bedbug', 'pest', 'unclean', 'sanitary', 'messy', 'tidy', 'housekeeping', 'maid', 'cleaning'],
        'service': ['service', 'staff', 'reception', 'concierge', 'rude', 'unfriendly', 'helpful', 'polite', 'manager', 'employee', 'worker', 'check-in', 'checkout', 'check out', 'front desk', 'customer service', 'hospitality'],
        'noise': ['noise', 'noisy', 'loud', 'quiet', 'sound', 'music', 'party', 'traffic', 'construction', 'neighbors', 'neighbours', 'thin walls', 'hear', 'disturbance', 'sleep', 'insomnia', 'earplug', 'silent'],
        'food': ['food', 'breakfast', 'restaurant', 'dining', 'meal', 'lunch', 'dinner', 'buffet', 'cuisine', 'eat', 'kitchen', 'chef', 'menu', 'coffee', 'tea', 'bar', 'snack', 'beverage', 'drink', 'taste', 'delicious', 'gross'],
        'room': ['room', 'bed', 'bedroom', 'bathroom', 'shower', 'toilet', 'ac', 'air conditioning', 'heating', 'tv', 'television', 'minibar', 'fridge', 'refrigerator', 'balcony', 'view', 'window', 'size', 'small', 'cramped', 'spacious', 'comfortable', 'uncomfortable', 'mattress', 'pillow', 'linen', 'towel'],
        'location': ['location', 'area', 'neighborhood', 'distance', 'far', 'close', 'near', 'transport', 'metro', 'subway', 'bus', 'train', 'airport', 'beach', 'city center', 'downtown', 'convenient', 'isolated', 'safe', 'dangerous'],
        'value': ['price', 'expensive', 'cheap', 'cost', 'money', 'value', 'worth', 'overpriced', 'budget', 'affordable', 'refund', 'charge', 'fee', 'payment', 'rate', 'deal']
    }
    
    def __init__(self):
        self.sentiment_analyzer = SentimentIntensityAnalyzer() if HAS_NLTK else None
    
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Sentiment analysis using VADER or fallback"""
        if HAS_NLTK and self.sentiment_analyzer:
            scores = self.sentiment_analyzer.polarity_scores(text)
            compound = scores['compound']
        else:
            text_lower = text.lower()
            pos = sum(1 for w in ['good', 'great', 'excellent', 'amazing', 'perfect', 'love', 'clean', 'friendly', 'helpful', 'delicious', 'comfortable', 'spacious', 'recommend'] if w in text_lower)
            neg = sum(1 for w in ['bad', 'terrible', 'awful', 'horrible', 'worst', 'dirty', 'rude', 'broken', 'noisy', 'expensive', 'disappointing', 'never', 'avoid'] if w in text_lower)
            compound = (pos - neg) / max(pos + neg, 1)
        
        label = 'positive' if compound >= 0.05 else 'negative' if compound <= -0.05 else 'neutral'
        return {'compound': round(compound, 3), 'label': label}
    
    def classify_problems(self, text: str) -> Dict[str, Any]:
        """Detect problem categories in review text"""
        text_lower = text.lower()
        detected = {}
        
        for category, keywords in self.PROBLEM_CATEGORIES.items():
            matches = [(kw, text_lower.count(kw)) for kw in keywords if kw in text_lower]
            if matches:
                detected[category] = {
                    'keywords_found': [kw for kw, _ in matches],
                    'mention_count': sum(c for _, c in matches)
                }
        return detected
    
    def analyze_all(self, reviews: List[Dict]) -> List[Dict]:
        """Analyze all reviews"""
        analyses = []
        for review in reviews:
            text = review.get('text', '')
            if not text:
                continue
            
            sentiment = self.analyze_sentiment(text)
            problems = self.classify_problems(text)
            
            analyses.append({
                'title': review.get('title', ''),
                'text': text,
                'rating': review.get('rating'),
                'sentiment': sentiment,
                'problems': problems,
                'review_date': review.get('review_date', ''),
                'author': review.get('author', 'Anonymous')
            })
        return analyses
    
    def generate_dashboard_data(self, analyses: List[Dict], hotel_name: str = "Hotel") -> Dict:
        """Generate dashboard statistics"""
        total = len(analyses)
        if total == 0:
            return None
        
        ratings = [a['rating'] for a in analyses if a['rating'] is not None]
        avg_rating = round(sum(ratings) / len(ratings), 1) if ratings else 0
        
        sentiments = Counter(a['sentiment']['label'] for a in analyses)
        positive_pct = round(sentiments.get('positive', 0) / total * 100, 1)
        negative_pct = round(sentiments.get('negative', 0) / total * 100, 1)
        neutral_pct = round(sentiments.get('neutral', 0) / total * 100, 1)
        
        rating_dist = Counter(ratings)
        
        negative_reviews = [a for a in analyses if a['sentiment']['label'] == 'negative']
        problem_counts = Counter()
        problem_keywords = defaultdict(list)
        
        for review in negative_reviews:
            for problem, details in review['problems'].items():
                problem_counts[problem] += 1
                problem_keywords[problem].extend(details['keywords_found'])
        
        total_negative = len(negative_reviews) if negative_reviews else 1
        top_problems = []
        for problem, count in problem_counts.most_common(10):
            pct = round(count / total_negative * 100, 1)
            keywords = Counter(problem_keywords[problem]).most_common(3)
            top_problems.append({
                'category': problem,
                'count': count,
                'percentage': pct,
                'top_keywords': [k for k, _ in keywords]
            })
        
        insights = self._generate_ai_insights(avg_rating, positive_pct, negative_pct, top_problems, hotel_name)
        
        return {
            'hotel_name': hotel_name,
            'total_reviews': total,
            'average_rating': avg_rating,
            'sentiment_distribution': {
                'positive': {'count': sentiments.get('positive', 0), 'percentage': positive_pct},
                'negative': {'count': sentiments.get('negative', 0), 'percentage': negative_pct},
                'neutral': {'count': sentiments.get('neutral', 0), 'percentage': neutral_pct}
            },
            'rating_distribution': dict(sorted(rating_dist.items())),
            'top_problems': top_problems,
            'ai_insights': insights,
            'negative_review_count': len(negative_reviews)
        }
    
    def _generate_ai_insights(self, avg_rating, positive_pct, negative_pct, top_problems, hotel_name):
        """Generate AI-powered insights text"""
        lines = []
        
        if avg_rating >= 4.0:
            lines.append(f"{hotel_name} is generally well-rated with an average of {avg_rating}/5.")
        elif avg_rating >= 3.0:
            lines.append(f"{hotel_name} has a moderate rating of {avg_rating}/5, with room for improvement.")
        else:
            lines.append(f"{hotel_name} has a below-average rating of {avg_rating}/5, indicating significant issues.")
        
        if positive_pct > 70:
            lines.append(f"The majority of guests ({positive_pct}%) leave positive reviews, indicating strong satisfaction.")
        elif positive_pct > 50:
            lines.append(f"While {positive_pct}% of reviews are positive, {negative_pct}% express dissatisfaction, suggesting mixed experiences.")
        else:
            lines.append(f"Guest satisfaction is concerning, with only {positive_pct}% positive reviews and {negative_pct}% negative.")
        
        if top_problems:
            main = top_problems[0]
            lines.append(f"\nThe main issue affecting this hotel is {main['category'].upper()}.")
            lines.append(f"{main['percentage']}% of negative reviews mention problems with {main['category']}.")
            
            detail_map = {
                'wifi': "Guests frequently complain about slow or unstable internet connectivity.",
                'cleanliness': "Hygiene standards are a major concern, with mentions of dirt, stains, and mold.",
                'service': "Staff behavior and responsiveness are the primary pain points for guests.",
                'noise': "Sleep quality is severely impacted by noise from neighbors, street, or construction.",
                'food': "Dining experiences disappoint guests, with complaints about quality and variety.",
                'room': "Room amenities and comfort are below expectations, affecting guest satisfaction.",
                'location': "The location is inconvenient or not as advertised, causing guest frustration.",
                'value': "Guests feel the price does not match the quality of service provided."
            }
            lines.append(detail_map.get(main['category'], f"Improvements in {main['category']} would significantly enhance guest satisfaction."))
            
            if len(top_problems) > 1:
                second = top_problems[1]
                lines.append(f"\n{second['category'].upper()} is the second major concern, mentioned in {second['percentage']}% of complaints.")
        
        lines.append("\nRecommendations:")
        if top_problems:
            lines.append(f"1. Prioritize improving {top_problems[0]['category']} as it affects the most guests.")
        if negative_pct > 30:
            lines.append("2. Implement a guest feedback system to address issues before checkout.")
        if avg_rating < 3.5:
            lines.append("3. Consider staff retraining and operational audits to raise service standards.")
        lines.append("4. Monitor online reviews regularly and respond to negative feedback promptly.")
        
        return "\n".join(lines)