from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func
from src.database import Base

class StockPrice(Base):
    """
    Model for storing historical stock price records.
    Each record represents a stock's market performance at a specific time.
    """
    __tablename__ = "stock_prices"

    # Unique identifier for the stock price record
    id = Column(Integer, primary_key=True, index=True)
    
    # Stock symbol (e.g., TSLA, AAPL, MSFT)
    symbol = Column(String, index=True)
    
    # Date and time of the market data entry
    date = Column(DateTime, index=True)
    
    # Prices at open, high, low, and close for the period
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    
    # Trading volume during the period
    volume = Column(Integer)
    
    # Auto-populated timestamp of when the record was created in the database
    created_at = Column(DateTime, server_default=func.now())

class Prediction(Base):
    """
    Model for storing AI-generated stock market predictions.
    Tracks Buy/Sell/Hold signals and their performance over time.
    """
    __tablename__ = "predictions"

    # Unique identifier for the prediction
    id = Column(Integer, primary_key=True, index=True)
    
    # Stock symbol that the AI analyzed
    symbol = Column(String, index=True)
    
    # When the prediction was generated
    prediction_date = Column(DateTime, server_default=func.now(), index=True)
    
    # AI's suggested action: "Buy", "Sell", or "Hold"
    predicted_action = Column(String)
    
    # AI's confidence level (e.g., 0.0 to 1.0)
    confidence = Column(Float)
    
    # The AI's internal "scratchpad" reasoning (Step-by-step logic)
    chain_of_thought = Column(Text)
    
    # Assessment of current market state (Bullish, Bearish, Sideways, Volatile)
    market_regime = Column(String)
    
    # JSON string of techniques used (e.g., "RSI", "Moving Average")
    techniques = Column(Text)
    
    # JSON string of weights for each technique used
    technique_weights = Column(Text)
    
    # Explanatory text provided by Local AI to justify its prediction
    reasoning = Column(Text)
    
    # Stock price at the moment the prediction was made
    price_at_prediction = Column(Float)
    
    # Price targeted by the AI for success
    target_price = Column(Float, nullable=True)
    
    # Final price checked during the evaluation process
    actual_price_at_target = Column(Float, nullable=True)
    
    # Status of the prediction: "pending", "correct", or "incorrect"
    status = Column(String, default="pending")
    
    # Numerical reward based on % gain/loss
    reward = Column(Float, default=0.0)
    
    # Auto-populated timestamp of when the prediction record was created
    created_at = Column(DateTime, server_default=func.now())

class Experience(Base):
    """
    The AI's 'Memory' bank. Stores lessons learned from past successes and failures.
    """
    __tablename__ = "experiences"
    id = Column(Integer, primary_key=True)
    symbol = Column(String)
    technique = Column(String)
    outcome = Column(String) # "Success" or "Failure"
    impact_score = Column(Float) # How much money/percent was gained or lost
    
    # Snapshot of the market state when this experience was recorded
    market_context = Column(Text)
    
    # Suggested adjustment to strategy for future similar scenarios
    correction_strategy = Column(Text)
    
    lesson = Column(Text)
    created_at = Column(DateTime, server_default=func.now())

class Wallet(Base):
    """
    Model for tracking the user's available cash for trading.
    """
    __tablename__ = "wallet"
    id = Column(Integer, primary_key=True)
    balance = Column(Float, default=10000.0)  # Start with $10,000 virtual cash
    updated_at = Column(DateTime, onupdate=func.now())

class Position(Base):
    """
    Model for tracking currently owned stock positions.
    """
    __tablename__ = "positions"
    id = Column(Integer, primary_key=True)
    symbol = Column(String, index=True, unique=True)
    shares = Column(Float, default=0.0)
    average_buy_price = Column(Float)
    last_updated = Column(DateTime, server_default=func.now(), onupdate=func.now())
