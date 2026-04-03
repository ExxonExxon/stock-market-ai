# AI Stock Checker & Predictor

This project aims to build an autonomous system that monitors stock market data, utilizes a Local AI (via Ollama) to make informed "buy/sell/hold" predictions, and iteratively learns from its past performance.

## Project Vision
- **Autonomous Monitoring:** Regularly checks stock prices via Yahoo Finance.
- **AI Intelligence:** Uses Local Llama 3 models to analyze trends and generate guesses.
- **Performance Feedback:** Compares guesses with actual outcomes to track accuracy.
- **Robust Logging:** Maintains a detailed history of all data, guesses, and outcomes.

## Chunks of Work

### 1. Project Foundation & Configuration
- Initialize the project environment (Python).
- Set up the directory structure (`src/`, `data/`, `logs/`).
- Configure environment variables and database.

### 2. Market Data Ingestion Engine
- Implement a service to fetch stock data from Yahoo Finance.
- Handle data normalization and storage.

### 3. Persistence Layer & Guess Logging
- Set up a database (SQLite) to store historical stock prices.
- Design schemas for storing AI guesses, confidence levels, and timestamps.

### 4. Local AI Intelligence Layer
- Develop prompt engineering to feed historical data and technical indicators to the Local AI.
- Implement logic to interpret the AI's response into actionable "Buy", "Sell", or "Hold" signals.

### 5. Performance Feedback & Learning Loop
- Build a mechanism to evaluate past predictions against actual market movements.
- Log accuracy metrics (Success/Failure) to help refine the system.

### 6. Automated Execution & Scheduler
- Implement a command center to trigger the data fetch and AI prediction cycle.
- Ensure the system can recover from network or API failures.

### 7. Comprehensive Logging & Audit System
- Implement structured logging for all system events.
- Log the AI's "reasoning" behind each guess for later analysis.

### 8. Interactive CLI/Dashboard for Monitoring
- Create a colorful CLI tool to visualize the AI's performance over time.
- Display current holdings, pending guesses, and historical accuracy.
