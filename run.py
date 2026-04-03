import sys
import time
import json
import logging
import os
from colorama import init, Fore, Style
from src.config import get_settings
from src.services.stock_data import StockDataService
from src.services.ai_service import LocalAIService
from src.services.evaluator import DeepLearningEvaluator
from src.services.trading import TradingService
from src.database import engine, Base, SessionLocal
from src.models import Prediction, Experience, Wallet, Position

# Initialize colorama
init(autoreset=True)

SCAN_LIST = ["TSLA", "NVDA", "AAPL", "MSFT", "AMZN", "GOOGL", "META", "BRK-B", "LLY", "AVGO"]

def init_db():
    Base.metadata.create_all(bind=engine)

def clear_screen():
    print("\033c", end="")

def print_header(text):
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.YELLOW}{text.center(60)}")
    print(f"{Fore.CYAN}{'='*60}")

def reset_system():
    db_path = "./stock_ai.db"
    print(f"\n{Fore.RED}!!! WARNING: THIS WILL DELETE ALL TRADES, MEMORY, AND YOUR WALLET !!!")
    confirm = input(f"{Fore.WHITE}Type 'RESET' to confirm: ").strip()
    if confirm == "RESET":
        if os.path.exists(db_path): os.remove(db_path)
        init_db()
        print(f"{Fore.GREEN}System restarted successfully.")
    else: print(f"{Fore.YELLOW}Reset cancelled.")

def run_predict(db, symbol, automated=False):
    stock_service = StockDataService()
    ai_service = LocalAIService()
    
    stock_data = stock_service.get_quote(symbol)
    if not stock_data or stock_data.get("price") is None: return None

    news_data = stock_service.get_news_sentiment(symbol)
    current_price = stock_data["price"]

    # Advanced brain with multi-step reasoning
    res = ai_service.get_prediction_with_learning(db, symbol, stock_data, news_data)
    if not res: return None

    action = res.get("action")
    conf = res.get("confidence", 0)
    techs = res.get("techniques", [])
    
    # Ensure chain_of_thought is a string
    cot = res.get("chain_of_thought")
    if isinstance(cot, (dict, list)):
        cot = json.dumps(cot)

    new_prediction = Prediction(
        symbol=symbol, predicted_action=action, confidence=conf,
        market_regime=res.get("market_regime", "Unknown"),
        chain_of_thought=cot,
        techniques=json.dumps(techs),
        reasoning=res.get("reasoning"),
        price_at_prediction=current_price, status="pending"
    )
    db.add(new_prediction)
    db.commit()

    if not automated:
        color = Fore.GREEN if action == "Buy" else Fore.RED if action == "Sell" else Fore.YELLOW
        print(f"\n{Fore.WHITE}SYMBOL: {symbol:6} | ACTION: {color}{action:5} | {Fore.MAGENTA}REGIME: {res.get('market_regime', 'Unknown')}")
        
        print(f"\n{Fore.YELLOW}--- AI INTERNAL LOGIC (CHAIN OF THOUGHT) ---")
        # Pretty print CoT if it's JSON
        try:
            cot_data = json.loads(cot)
            for step, logic in cot_data.items():
                print(f"{Fore.CYAN}{step}: {Fore.WHITE}{logic}")
        except:
            print(f"{Fore.WHITE}{cot}")
        
        print(f"\n{Fore.CYAN}--- STRATEGY WEIGHTS ---")
        for t in techs:
            w = t.get('weight', 0)
            print(f"{Fore.WHITE}  - {t.get('name'):25} | {Fore.YELLOW}Weight: {w:>3}% | {Fore.LIGHTBLACK_EX}{t.get('reasoning')}")
        
        print(f"\n{Fore.GREEN}--- FINAL VERDICT ---")
        print(f"{Fore.WHITE}{res.get('reasoning')}")
        print(f"{Fore.CYAN}{'='*60}")

    return {"symbol": symbol, "action": action, "confidence": conf, "price": current_price, "regime": res.get("market_regime")}

def run_automated_scan(db):
    print_header("DEEP LEARNING MARKET SCAN")
    results = []
    total = len(SCAN_LIST)
    for i, symbol in enumerate(SCAN_LIST, 1):
        print(f"{Fore.WHITE}[{i}/{total}] {Fore.CYAN}Analyzing {symbol:6}...", end="\r")
        sys.stdout.flush()
        res = run_predict(db, symbol, automated=True)
        if res:
            results.append(res)
            color = Fore.GREEN if res['action'] == "Buy" else Fore.RED if res['action'] == "Sell" else Fore.YELLOW
            print(f"{Fore.WHITE}[{i}/{total}] {Fore.CYAN}{res['symbol']:6} | {color}{res['action']:5} | {Fore.MAGENTA}{res['regime']:8} | Conf: {res['confidence']*100:4.1f}%")
        else: print(f"{Fore.WHITE}[{i}/{total}] {Fore.RED}{symbol:6} | FAILED")

    print(f"\n{Fore.CYAN}Analysis Complete. Executing Strategy...")
    trading_service = TradingService()
    results.sort(key=lambda x: x["confidence"], reverse=True)
    for res in results:
        if res["confidence"] >= 0.6:
            trade_result = trading_service.execute_trade(db, res["symbol"], res["action"], res["price"], res["confidence"])
            if "SUCCESS" in trade_result: print(f"{Fore.GREEN}{res['symbol']:6} | {Fore.YELLOW}TRADE: {trade_result}")

def evaluate_and_learn_loop(db):
    stock_service = StockDataService()
    ai_service = LocalAIService()
    evaluator = DeepLearningEvaluator(stock_service, ai_service)
    
    print_header("REWARD CYCLE & POST-MORTEM ANALYSIS")
    results = evaluator.evaluate_and_learn(db)
    for res in results:
        color = Fore.GREEN if res['status'] == 'correct' else Fore.RED
        print(f"  {color}{res['symbol']:6}: {res['action']:5} | Reward: {res['reward']:+.2f}%")
        
        if res['status'] == 'incorrect':
            print(f"    {Fore.YELLOW}AI SELF-CRITIQUE (POST-MORTEM):")
            print(f"    {Fore.LIGHTBLACK_EX}{res['correction']}")
            print(f"    {'-'*40}")
        else:
            print(f"    {Fore.CYAN}AI ANALYSIS: {Fore.LIGHTBLACK_EX}Strategy confirmed effective. Lesson archived.")
            print(f"    {'-'*40}")

def show_experience(db):
    print_header("AI BRAIN: LONG-TERM MEMORY")
    exps = db.query(Experience).order_by(Experience.created_at.desc()).limit(15).all()
    if not exps: print(f"   {Fore.LIGHTBLACK_EX}(Memory empty. Run cycles to train!)")
    for e in exps:
        color = Fore.GREEN if e.outcome == "Success" else Fore.RED
        print(f"  {color}[{e.outcome.upper()}] {Fore.WHITE}{e.technique:25} | {Fore.MAGENTA}{e.symbol:6}")
        print(f"    {Fore.CYAN}Market context: {Fore.WHITE}{e.market_context}")
        print(f"    {Fore.YELLOW}Lesson: {Fore.LIGHTBLACK_EX}{e.lesson}")
        if e.correction_strategy: 
            print(f"    {Fore.RED}CORRECTION: {Fore.WHITE}{e.correction_strategy}")
        print(f"    {'-'*50}")

def main():
    init_db()
    db = SessionLocal()
    clear_screen()
    while True:
        print_header("QUANTITATIVE AI TRADER (OLLAMA)")
        print(f"{Fore.YELLOW} [1] {Fore.WHITE}Run Deep Learning Scan & Trade")
        print(f"{Fore.YELLOW} [2] {Fore.WHITE}Analyze Specific Stock Symbol")
        print(f"{Fore.YELLOW} [3] {Fore.WHITE}Run Reward Cycle (Evaluation & Learning)")
        print(f"{Fore.YELLOW} [4] {Fore.WHITE}View Portfolio Holdings")
        print(f"{Fore.YELLOW} [5] {Fore.WHITE}View AI Memory Bank")
        print(f"{Fore.YELLOW} [6] {Fore.GREEN}EXPORT BRAIN")
        print(f"{Fore.YELLOW} [7] {Fore.GREEN}IMPORT BRAIN")
        print(f"{Fore.RED} [8] RESET SYSTEM")
        print(f"{Fore.YELLOW} [0] {Fore.WHITE}Exit")
        choice = input(f"\n{Fore.CYAN}Selection: {Style.RESET_ALL}").strip()
        if choice == "1": run_automated_scan(db)
        elif choice == "2":
            symbol = input(f"{Fore.CYAN}Enter Symbol: {Style.RESET_ALL}").strip().upper()
            if symbol: run_predict(db, symbol)
        elif choice == "3": evaluate_and_learn_loop(db)
        elif choice == "4": 
            summary = TradingService().get_portfolio_summary(db)
            print(f"\n{Fore.GREEN}CASH: ${summary['cash']:.2f}")
            for p in summary['positions']: print(f" - {p['symbol']}: {p['shares']} shares")
        elif choice == "5": show_experience(db)
        elif choice == "6": 
            experiences = db.query(Experience).all()
            brain_data = [ {"symbol": e.symbol, "technique": e.technique, "outcome": e.outcome, "correction": e.correction_strategy, "lesson": e.lesson} for e in experiences ]
            with open("ai_brain_export.json", "w") as f: json.dump(brain_data, f, indent=4)
            print(f"{Fore.GREEN}Brain Exported!")
        elif choice == "7":
            if os.path.exists("ai_brain_export.json"):
                with open("ai_brain_export.json", "r") as f: data = json.load(f)
                for i in data: db.add(Experience(symbol=i['symbol'], technique=i['technique'], outcome=i['outcome'], correction_strategy=i['correction'], lesson=i['lesson']))
                db.commit()
                print(f"{Fore.GREEN}Brain Imported!")
        elif choice == "8": reset_system()
        elif choice == "0": break
    db.close()

if __name__ == "__main__": main()
