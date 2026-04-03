from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
import logging

# Internal modules for configuration, services, and database management
from src.config import get_settings
from src.services.stock_data import StockDataService
from src.services.ai_service import LocalAIService
from src.services.evaluator import EvaluationService
from src.services.trading import TradingService
from src.database import engine, Base, get_db
from src.models import Prediction, Wallet, Position

# Initialize database tables on application startup
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app instance
app = FastAPI(
    title="AI Stock Predictor & Trader",
    description="An autonomous system for stock monitoring, local AI-driven prediction, and simulated trading."
)

# Initialize and cache application settings
settings = get_settings()

# Configure logging
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)

# Initialize application services
stock_service = StockDataService()
ai_service = LocalAIService()
eval_service = EvaluationService(stock_service)
trading_service = TradingService()

@app.get("/")
async def root():
    """
    Root endpoint to confirm the application is running and check the environment.
    """
    return {
        "message": "AI Stock Predictor API is operational",
        "environment": settings.app_env,
        "version": "1.0.0"
    }

@app.get("/stock/{symbol}")
async def get_stock_data(symbol: str):
    """
    Directly fetches the latest market quote for a given stock symbol from Yahoo Finance.
    Useful for manual verification of stock prices.
    """
    data = stock_service.get_quote(symbol)
    if not data or data.get("price") is None:
        raise HTTPException(status_code=404, detail=f"Market data not found for symbol: {symbol}")
    return data

@app.get("/predict/{symbol}")
async def predict_stock(symbol: str, db: Session = Depends(get_db)):
    """
    Executes the full prediction workflow for a given stock:
    1. Fetches current market data.
    2. Sends data to Local AI for analysis.
    3. Saves the AI's prediction and reasoning to the database.
    4. Executes an automated simulated trade.
    """
    print(f"\n{'='*50}")
    print(f"🚀 STARTING ANALYSIS FOR: {symbol}")
    print(f"{'='*50}")

    # 1. Fetch current market data from Yahoo Finance
    print(f"🔍 [1/3] Fetching market data for {symbol}...")
    stock_data = stock_service.get_quote(symbol)
    
    if not stock_data or stock_data.get("price") is None:
        print(f"❌ ERROR: Failed to fetch market data for {symbol}")
        raise HTTPException(status_code=404, detail="Could not fetch real-time market data")
    
    # 1.5 Fetch news sentiment data
    print(f"📰 [1.5/3] Gathering latest news & sentiment for {symbol}...")
    news_data = stock_service.get_news_sentiment(symbol)
    print(f"✅ Found {len(news_data)} news items.")

    current_price = stock_data["price"]
    print(f"💰 Current Price: ${current_price:.2f}")

    # 2. Get AI analysis and prediction from Local AI
    print(f"🧠 [2/3] Sending data to Local AI for deep analysis...")
    prediction_result = ai_service.get_prediction(symbol, stock_data, news_data)
    if not prediction_result:
        print(f"❌ ERROR: Local AI failed to respond.")
        logger.error(f"Local AI failed to provide a prediction for {symbol}")
        raise HTTPException(status_code=500, detail="AI prediction engine failed")

    print(f"✨ AI Signal Received: {prediction_result.get('action')} (Confidence: {prediction_result.get('confidence', 0)*100:.1f}%)")

    # 3. Persist the prediction to the database for future evaluation
    print(f"💾 [3/3] Archiving prediction to database for future learning...")
    new_prediction = Prediction(
        symbol=symbol,
        predicted_action=prediction_result.get("action"),
        confidence=prediction_result.get("confidence"),
        reasoning=prediction_result.get("reasoning"),
        price_at_prediction=current_price,
        target_price=prediction_result.get("target_price"),
        status="pending"
    )
    
    try:
        db.add(new_prediction)
        db.commit()
        db.refresh(new_prediction)
        print(f"✅ Prediction saved! (ID: {new_prediction.id})")
    except Exception as e:
        print(f"❌ DATABASE ERROR: {e}")
        logger.error(f"Database error while saving prediction: {e}")
        raise HTTPException(status_code=500, detail="Failed to save prediction to database")

    # 4. Execute automated simulated trade
    print(f"💸 [4/4] Evaluating trade execution...")
    trade_result = trading_service.execute_trade(
        db, 
        symbol, 
        new_prediction.predicted_action, 
        current_price, 
        new_prediction.confidence
    )
    print(f"📈 TRADE RESULT: {trade_result}")

    print(f"{'='*50}")
    print(f"🏁 ANALYSIS & TRADING COMPLETE FOR {symbol}")
    print(f"{'='*50}\n")

    # Return the prediction result to the user
    return {
        "prediction_id": new_prediction.id,
        "symbol": symbol,
        "action": new_prediction.predicted_action,
        "confidence": new_prediction.confidence,
        "reasoning": new_prediction.reasoning,
        "price_at_prediction": new_prediction.price_at_prediction,
        "target_price": new_prediction.target_price,
        "status": new_prediction.status,
        "trade_result": trade_result
    }

@app.get("/portfolio")
async def get_portfolio(db: Session = Depends(get_db)):
    """
    Returns the current virtual wallet balance and stock positions.
    """
    return trading_service.get_portfolio_summary(db)

@app.get("/evaluate")
async def evaluate_predictions(db: Session = Depends(get_db)):
    """
    Triggers the evaluation loop for all predictions currently in 'pending' status.
    Updates each prediction with a 'correct' or 'incorrect' status based on new price data.
    """
    print(f"\n{'*'*50}")
    print(f"🔄 INITIATING PERFORMANCE EVALUATION LOOP")
    print(f"{'*'*50}")

    try:
        evaluation_results = await eval_service.evaluate_pending_predictions(db)
        print(f"📊 Processed {len(evaluation_results)} pending predictions.")
        
        for res in evaluation_results:
            status_icon = "✅" if res['status'] == 'correct' else "❌"
            print(f"  {status_icon} {res['symbol']}: {res['action']} prediction was {res['status'].upper()} (Diff: {res['difference']:.2f})")

        print(f"{'*'*50}")
        print(f"🏁 EVALUATION CYCLE COMPLETE")
        print(f"{'*'*50}\n")

        return {
            "message": "Evaluation process completed successfully",
            "evaluated_count": len(evaluation_results),
            "results": evaluation_results
        }
    except Exception as e:
        logger.error(f"Error during prediction evaluation: {e}")
        raise HTTPException(status_code=500, detail="Evaluation process failed")

@app.get("/health")
async def health_check():
    """
    Standard health check endpoint for monitoring systems.
    """
    return {"status": "healthy", "service": "stock-ai-predictor"}
