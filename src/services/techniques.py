# A comprehensive library of trading techniques for the AI to utilize and log
TRADING_TECHNIQUES = {
    "Technical Analysis": [
        "RSI (Relative Strength Index) - Overbought/Oversold detection",
        "MACD (Moving Average Convergence Divergence) - Trend momentum",
        "Bollinger Bands - Volatility and price breakout detection",
        "Fibonacci Retracement - Identifying support and resistance levels",
        "Exponential Moving Average (EMA) Crossover - Short-term trend shifts",
        "Volume Spread Analysis - Confirming price moves with trading volume",
        "Stochastic Oscillator - Identifying potential trend reversals",
        "Ichimoku Cloud - Comprehensive trend, support, and momentum analysis",
        "Average True Range (ATR) - Volatility-based stop-loss positioning"
    ],
    "Price Action": [
        "Support and Resistance Mapping - Identifying historical price floors/ceilings",
        "Candlestick Pattern Recognition - Engulfing, Hammers, Dojis",
        "Trendline Analysis - Identifying ascending or descending channels",
        "Head and Shoulders - Pattern-based reversal detection",
        "Double Top/Bottom - Testing historical resistance/support levels"
    ],
    "Fundamental & Sentiment": [
        "News Sentiment Analysis - Scoring headlines for bullish/bearish bias",
        "Earnings Momentum - Predicting price movement based on earnings reports",
        "Sector Correlation - Analyzing how related stocks are performing",
        "Macro-Economic Indicators - Interest rates, inflation, and market cycles",
        "Institutional Flow - Tracking 'Smart Money' buying or selling patterns"
    ]
}

def get_technique_prompt():
    """Returns a formatted string of all techniques for the AI prompt."""
    prompt = "AVAILABLE TECHNIQUE LIBRARY (Choose from these):\n"
    for category, techs in TRADING_TECHNIQUES.items():
        prompt += f"\n### {category}\n"
        for t in techs:
            prompt += f"- {t}\n"
    return prompt
