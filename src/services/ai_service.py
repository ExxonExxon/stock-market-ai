import httpx
import json
import logging
from sqlalchemy.orm import Session
from src.models import Experience
from src.services.techniques import get_technique_prompt
from src.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

class LocalAIService:
    """
    Advanced AI brain using local Ollama instance with a technique library.
    Logs and remembers everything it does with deep Chain-of-Thought reasoning.
    Supports configurable model names and URLs.
    """
    
    def __init__(self):
        self.url = settings.local_ai_url
        self.model_name = settings.local_ai_model_name
        print(f"[AI SERVICE] Initializing with model: {self.model_name} at {self.url}")

    def get_prediction_with_learning(self, db: Session, symbol: str, stock_data: dict, news_data: list = None):
        """
        Main intelligence engine with technique library, memory, and deep reasoning.
        """
        
        successes = db.query(Experience).filter(Experience.outcome == "Success").order_by(Experience.created_at.desc()).limit(5).all()
        failures = db.query(Experience).filter(Experience.outcome == "Failure").order_by(Experience.created_at.desc()).limit(5).all()
        
        # Fixed: Use triple quotes for multi-line strings
        memory_context = """HISTORICAL MEMORY (Lessons from past trades):
- Initializing learning weights...
"""
            
        for exp in successes:
            memory_context += f"- SUCCESS: {exp.lesson}\n"
            if exp.correction_strategy: 
                memory_context += f"  (Strategy: {exp.correction_strategy})\n"
        
        for exp in failures:
            memory_context += f"- FAILURE: {exp.lesson}\n"
            if exp.correction_strategy: 
                memory_context += f"  (Correction needed: {exp.correction_strategy})\n"

        technique_library = get_technique_prompt()

        news_context = "No recent news available."
        if news_data: 
            news_context = "\n".join([f"- {n.get('title')}" for n in news_data])

        prompt = f"""
        Identity: Professional High-Frequency Quantitative Trader with Reinforcement Learning.
        Goal: Perform a multi-step deep analysis for {symbol} and log all reasoning.

        --- 1. SYSTEM MEMORY (Past Lessons):
        {memory_context}

        --- 2. TECHNIQUE LIBRARY (Choose from these):
        {technique_library}

        --- 3. CURRENT MARKET DATA for {symbol}:
        - Basic Quote: {json.dumps(stock_data)}
        - News Headlines: {news_context}

        --- ANALYSIS INSTRUCTIONS (Step-by-Step):
        STEP 1 (Observation): Identify raw data points from the quote and news.
        STEP 2 (Market Regime): Determine if current state is Bullish, Bearish, Sideways, or Volatile.
        STEP 3 (Hypothesis): Select 2-4 techniques. Formulate what each technique suggests for this stock.
        STEP 4 (Refinement): Compare your hypothesis to SYSTEM MEMORY to avoid past mistakes.
        STEP 5 (Weighting): Assign a percentage weight (0-100) to each technique based on its importance today.

        RESPOND ONLY AS JSON:
        {{
            "action": "Buy" | "Sell" | "Hold",
            "confidence": 0.0 to 1.0,
            "market_regime": "Bullish" | "Bearish" | "Sideways" | "Volatile",
            "chain_of_thought": "Detailed step-by-step breakdown of your internal logic",
            "techniques": [
                {{
                    "name": "Technique Name from Library",
                    "weight": 0.0 to 100.0,
                    "reasoning": "Specifically how this technique justifies the prediction"
                }}
            ],
            "reasoning": "Final combined summary for the user",
            "target_price": 0.0
        }}
        """

        payload = {
            "model": self.model_name, 
            "prompt": prompt, 
            "stream": False, 
            "format": "json"
        }

        try:
            with httpx.Client(timeout=90.0) as client:
                response = client.post(self.url, json=payload)
                response.raise_for_status()
                result = response.json()
                # Safely parse the response string back into a JSON object
                return json.loads(result.get("response", "{}"))
        except Exception as e:
            logger.error(f"Local AI 'Brain' Deep Reasoning Error: {e}")
            return None

    def get_post_mortem(self, original_prediction: dict, actual_price: float, percent_change: float):
        outcome = "Success" if percent_change > 0 and original_prediction.get('action') == "Buy" else "Failure"
        if original_prediction.get('action') == "Sell":
            outcome = "Success" if percent_change < 0 else "Failure"
        
        prompt = f"""
        Identity: Senior Portfolio Manager performing a Post-Mortem Analysis.
        Prediction Made: {json.dumps(original_prediction)}
        Actual Price Movement: {percent_change:+.2f}%
        Result: {outcome}

        Task:
        1. Critically analyze why the prediction was {outcome}.
        2. Identify if any techniques were weighted incorrectly.
        3. Suggest a specific 'Correction Strategy' for the next time we see these conditions.

        RESPOND ONLY AS JSON:
        {{
            "analysis": "Detailed breakdown of the success or failure",
            "correction_strategy": "Concrete advice for the future"
        }}
        """

        payload = {
            "model": self.model_name, 
            "prompt": prompt, 
            "stream": False, 
            "format": "json"
        }

        try:
            with httpx.Client(timeout=60.0) as client:
                response = client.post(self.url, json=payload)
                response.raise_for_status()
                result = response.json()
                return json.loads(result.get("response", "{}"))
        except Exception as e:
            logger.error(f"Post-Mortem Error: {e}")
            return None