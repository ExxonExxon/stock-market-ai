import yfinance as yf
import logging
import json

logger = logging.getLogger(__name__)

class StockDataService:
    """
    Service class responsible for communicating with Yahoo Finance
    to fetch stock market data and news.
    """
    
    def get_quote(self, symbol: str):
        """
        Fetches the most recent stock quote using yfinance.
        """
        try:
            ticker = yf.Ticker(symbol)
            # Fetch basic info. info can sometimes fail, so we'll be careful
            info = ticker.fast_info
            
            # fast_info provides last_price, change, etc.
            data = {
                "symbol": symbol,
                "price": info.get("last_price"),
                "prev_close": info.get("previous_close"),
                "day_high": info.get("day_high"),
                "day_low": info.get("day_low"),
                "volume": info.get("last_volume")
            }
            
            if data["price"] is None:
                # Fallback to currentPrice from regular info
                data["price"] = ticker.info.get("currentPrice")
                
            return data
        except Exception as e:
            logger.error(f"Error fetching yfinance quote for {symbol}: {e}")
            return None

    def get_news_sentiment(self, symbol: str):
        """
        Fetches latest news using yfinance.
        """
        try:
            ticker = yf.Ticker(symbol)
            news = ticker.news
            
            formatted_news = []
            # yfinance news is a list of dicts with 'title', 'publisher', 'link', etc.
            for item in news[:5]: # Take top 5
                formatted_news.append({
                    "title": item.get("title"),
                    "publisher": item.get("publisher"),
                    # yfinance doesn't provide a direct sentiment score,
                    # but we'll feed the title to Local AI for analysis.
                    "overall_sentiment_label": "Unknown", 
                    "overall_sentiment_score": 0.0
                })
            return formatted_news
        except Exception as e:
            logger.error(f"Error fetching yfinance news for {symbol}: {e}")
            return []
