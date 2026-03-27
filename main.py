

import os
import csv
import json
import asyncio
from datetime import datetime
import yfinance as yf
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.environ["GEMINI_API_KEY"])

def fetch_ticker_data(symbol):
    ticker = yf.Ticker(symbol)
    history = ticker.history(period="1d")
    
    if history.empty:
        current_price = "N/A"
    else:
        current_price = round(history['Close'].iloc[-1], 2)
        
    raw_news = ticker.news
    news_headlines = []
    
    for article in raw_news[:5]:
        if 'content' in article and 'title' in article['content']:
            news_headlines.append(article['content']['title'])
        elif 'title' in article:
            news_headlines.append(article['title'])
            
    if not news_headlines:
        news_headlines.append("No recent news available.")
        
    return {
        "symbol": symbol,
        "price": current_price,
        "news": news_headlines
    }

async def generate_agent_a_thesis(data_a, data_b):
    model = genai.GenerativeModel('gemini-2.5-flash')
    prompt = f"""
    Act as an aggressive tech portfolio manager defending {data_a['symbol']}.
    You are debating another analyst. Read the data below and write 3 bullet points explaining why {data_a['symbol']} is a stronger buy than {data_b['symbol']} today.
    
    {data_a['symbol']} Price: ${data_a['price']} | News: {data_a['news']}
    {data_b['symbol']} Price: ${data_b['price']} | News: {data_b['news']}
    """
    loop = asyncio.get_event_loop()
    response = await loop.run_in_executor(None, model.generate_content, prompt)
    return response.text

async def generate_agent_b_thesis(data_a, data_b):
    model = genai.GenerativeModel('gemini-2.5-flash')
    prompt = f"""
    Act as a ruthless analyst defending {data_b['symbol']}.
    You are debating another analyst. Read the data below and write 3 bullet points explaining why {data_b['symbol']} will completely crush {data_a['symbol']} today.
    
    {data_a['symbol']} Price: ${data_a['price']} | News: {data_a['news']}
    {data_b['symbol']} Price: ${data_b['price']} | News: {data_b['news']}
    """
    loop = asyncio.get_event_loop()
    response = await loop.run_in_executor(None, model.generate_content, prompt)
    return response.text

async def generate_risk_manager_decision(thesis_a, thesis_b, data_a, data_b):
    model = genai.GenerativeModel('gemini-2.5-flash')
    prompt = f"""
    You are the Chief Risk Officer of a quantitative hedge fund.
    Read the following debate between two of your analysts regarding {data_a['symbol']} and {data_b['symbol']}.
    
    Current Market Execution Prices:
    - {data_a['symbol']}: ${data_a['price']}
    - {data_b['symbol']}: ${data_b['price']}
    
    Argument for {data_a['symbol']}:
    {thesis_a}
    
    Argument for {data_b['symbol']}:
    {thesis_b}
    
    Evaluate the arguments. Decide which is stronger based strictly on the logic presented. 
    Output your final decision ONLY as a valid JSON object with the following exact keys:
    "signal": (Must be formatted exactly like "LONG {data_a['symbol']} @ ${data_a['price']}, SHORT {data_b['symbol']} @ ${data_b['price']}" depending on who won)
    "confidence": (A number between 0 and 100 representing your confidence in the winning argument)
    "suggested_allocation": (Analyze the confidence. Output "Aggressive Strategy", "Moderate Strategy", or "Light Strategy")
    "invalidation_condition": (Identify a specific future news headline that would destroy the winning thesis. If the signal is LONG a stock, this must be a catastrophic BAD news event for that stock that forces us to exit the trade.)
    "rationale": (A single sentence explaining why you chose the winner)
    """
    
    loop = asyncio.get_event_loop()
    response = await loop.run_in_executor(
        None, 
        lambda: model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(response_mime_type="application/json")
        )
    )
    return json.loads(response.text)

def log_trade_decision(data_a, data_b, decision):
    filename = "opportunity_log.csv"
    file_exists = os.path.isfile(filename)
    
    with open(filename, mode='a', newline='') as file:
        writer = csv.writer(file)
        
        if not file_exists:
            writer.writerow([
                "Timestamp", "Ticker A", "Price A", "Ticker B", "Price B", 
                "Signal", "Confidence", "Allocation", "Invalidation", "Rationale"
            ])
            
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        writer.writerow([
            timestamp,
            data_a['symbol'],
            data_a['price'],
            data_b['symbol'],
            data_b['price'],
            decision.get("signal", "ERROR"),
            decision.get("confidence", 0),
            decision.get("suggested_allocation", "N/A"),
            decision.get("invalidation_condition", "N/A"),
            decision.get("rationale", "N/A")
        ])

async def run_pipeline(ticker_a, ticker_b):
    print(f"[SYSTEM] Fetching live data for {ticker_a} and {ticker_b}...")
    data_a = fetch_ticker_data(ticker_a)
    data_b = fetch_ticker_data(ticker_b)
    
    print("[SYSTEM] Initiating parallel multi-agent debate...")
    task_a = asyncio.create_task(generate_agent_a_thesis(data_a, data_b))
    task_b = asyncio.create_task(generate_agent_b_thesis(data_a, data_b))
    thesis_a, thesis_b = await asyncio.gather(task_a, task_b)
    
    print("[SYSTEM] Passing arguments and live prices to Chief Risk Officer...")
    final_decision = await generate_risk_manager_decision(thesis_a, thesis_b, data_a, data_b)
    
    print("[SYSTEM] Logging decision to local P&L dashboard...")
    log_trade_decision(data_a, data_b, final_decision)
    
    return final_decision

if __name__ == "__main__":
    ticker_a = "WMT"
    ticker_b = "TGT"
    
    final_output = asyncio.run(run_pipeline(ticker_a, ticker_b))
        
    print("\n" + "="*40)
    print("--- FINAL TRADE SIGNAL ---")
    print("="*40)
    print(json.dumps(final_output, indent=4))
    print("\n[SUCCESS] Pipeline execution complete. Check opportunity_log.csv.")