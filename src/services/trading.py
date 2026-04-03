import logging
from sqlalchemy.orm import Session
from src.models import Wallet, Position, Prediction
from datetime import datetime

logger = logging.getLogger(__name__)

class TradingService:
    """
    Handles the execution of simulated stock trades based on AI predictions.
    Manages the user's virtual balance and portfolio holdings.
    """
    
    def get_wallet(self, db: Session):
        """
        Retrieves the single wallet record, creating it if it doesn't exist.
        """
        wallet = db.query(Wallet).first()
        if not wallet:
            wallet = Wallet(balance=10000.0)  # Default starting cash
            db.add(wallet)
            db.commit()
            db.refresh(wallet)
        return wallet

    def execute_trade(self, db: Session, symbol: str, action: str, current_price: float, confidence: float):
        """
        Logic for deciding whether to actually buy or sell based on the AI's recommendation.
        """
        wallet = self.get_wallet(db)
        position = db.query(Position).filter(Position.symbol == symbol).first()
        
        # Only trade if confidence is high (e.g. > 0.6)
        if confidence < 0.6:
            return f"Trade skipped: Confidence too low ({confidence*100:.1f}%)"

        if action == "Buy":
            # Determine how much to buy (e.g. 20% of current balance)
            investment_amount = wallet.balance * 0.20
            if investment_amount < current_price:
                # If 20% isn't enough for one share, try to buy at least one if we can afford it
                if wallet.balance >= current_price:
                    investment_amount = current_price
                else:
                    return "Insufficient funds to buy even one share"

            shares_to_buy = investment_amount // current_price
            cost = shares_to_buy * current_price
            
            if shares_to_buy > 0 and wallet.balance >= cost:
                wallet.balance -= cost
                if position:
                    # Update average buy price and total shares
                    total_cost = (position.shares * position.average_buy_price) + cost
                    position.shares += shares_to_buy
                    position.average_buy_price = total_cost / position.shares
                else:
                    # Create new position
                    position = Position(symbol=symbol, shares=shares_to_buy, average_buy_price=current_price)
                    db.add(position)
                
                db.commit()
                return f"SUCCESS: Bought {shares_to_buy} shares of {symbol} at ${current_price:.2f}"
            
        elif action == "Sell":
            if not position or position.shares <= 0:
                return f"Trade skipped: No {symbol} shares owned to sell"

            # Sell ALL shares for this simplified version
            shares_to_sell = position.shares
            sale_revenue = shares_to_sell * current_price
            
            wallet.balance += sale_revenue
            db.delete(position)  # Remove the position as it's now empty
            
            db.commit()
            return f"SUCCESS: Sold {shares_to_sell} shares of {symbol} at ${current_price:.2f}"

        return "No action taken"

    def get_portfolio_summary(self, db: Session):
        """
        Calculates the total value of the current portfolio.
        """
        wallet = self.get_wallet(db)
        positions = db.query(Position).all()
        return {
            "cash": wallet.balance,
            "positions": [
                {"symbol": p.symbol, "shares": p.shares, "avg_price": p.average_buy_price} 
                for p in positions
            ]
        }
