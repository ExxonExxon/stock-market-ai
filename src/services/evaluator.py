import logging
import json
from sqlalchemy.orm import Session
from src.models import Prediction, Experience
from src.services.stock_data import StockDataService
from src.services.ai_service import LocalAIService

logger = logging.getLogger(__name__)

class DeepLearningEvaluator:
    """
    Evaluates predictions and converts them into 'Experience' lessons for the AI.
    Includes automated Post-Mortem analysis for incorrect trades.
    """
    
    def __init__(self, stock_service: StockDataService, ai_service: LocalAIService):
        self.stock_service = stock_service
        self.ai_service = ai_service

    def evaluate_and_learn(self, db: Session):
        """
        Processes pending predictions, calculates rewards, and triggers AI learning.
        """
        pending = db.query(Prediction).filter(Prediction.status == "pending").all()
        results = []

        for pred in pending:
            quote = self.stock_service.get_quote(pred.symbol)
            if not quote or quote.get("price") is None:
                continue

            current_price = quote["price"]
            pred.actual_price_at_target = current_price
            
            # Calculate % change since prediction
            percent_change = ((current_price - pred.price_at_prediction) / pred.price_at_prediction) * 100
            
            # 1. Determine Success/Failure
            is_correct = False
            if pred.predicted_action == "Buy" and percent_change > 0: is_correct = True
            elif pred.predicted_action == "Sell" and percent_change < 0: is_correct = True
            elif pred.predicted_action == "Hold" and abs(percent_change) < 0.5: is_correct = True

            pred.status = "correct" if is_correct else "incorrect"
            pred.reward = percent_change if pred.predicted_action == "Buy" else -percent_change if pred.predicted_action == "Sell" else (1.0 if is_correct else -1.0)

            # 2. Trigger AI Post-Mortem for failures (or successes to see why they worked)
            original_data = {
                "symbol": pred.symbol,
                "action": pred.predicted_action,
                "reasoning": pred.reasoning,
                "techniques": pred.techniques,
                "market_regime": pred.market_regime
            }
            
            post_mortem = self.ai_service.get_post_mortem(original_data, current_price, percent_change)
            correction = post_mortem.get("correction_strategy") if post_mortem else "No specific correction suggested."
            
            # Ensure correction is a string
            if isinstance(correction, (dict, list)):
                correction = json.dumps(correction)

            # 3. Create 'Experience' records for each technique used
            techniques = []
            try:
                techniques = json.loads(pred.techniques)
            except:
                pass

            for tech_entry in techniques:
                tech_name = tech_entry.get("name") if isinstance(tech_entry, dict) else str(tech_entry)
                exp = Experience(
                    symbol=pred.symbol,
                    technique=tech_name,
                    outcome="Success" if is_correct else "Failure",
                    impact_score=pred.reward,
                    market_context=pred.market_regime,
                    correction_strategy=correction,
                    lesson=f"Action: {pred.predicted_action} | Price: ${pred.price_at_prediction:.2f} -> ${current_price:.2f} ({percent_change:+.2f}%) | Logic: {pred.reasoning}"
                )
                db.add(exp)

            results.append({
                "id": pred.id,
                "symbol": pred.symbol,
                "action": pred.predicted_action,
                "status": pred.status,
                "reward": pred.reward,
                "correction": correction
            })

        db.commit()
        return results
