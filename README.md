# Autonomous Market-Neutral Pair Trading Pipeline

**Applicant:** Atharva Dalvi  
**Degree:** B.Tech in IEOR and dual minor in CS and  AI&DS  
**Year:** Second year (2028 batch)

## Why this role excites me
I have a strong technical foundation in building machine learning pipelines and a deep, growing interest in financial markets. What excites me most about this role is the opportunity to operate exactly at the intersection of both fields. Building autonomous agents to evaluate live market mispricings allows me to apply my backend engineering and AI skills to complex, real-world financial problems.

## Architecture Overview
To keep overhead at absolute zero while demonstrating production-ready agentic workflows, I built an Async Multi-Agent Debate Pipeline using pure Python, `yfinance`, and the Gemini API. 

Instead of a basic directional bet, this script pulls live data for two correlated stocks. Two LLM agents debate the bullish and bearish cases concurrently, and a third "Chief Risk Officer" agent evaluates the debate to output a structured JSON Market-Neutral Pair Trade signal, complete with confidence scores and invalidation parameters.

## Technical Highlights & Features
* **Concurrent Agent Execution:** Utilizes `asyncio.gather` to run the bullish and bearish LLM models in parallel, significantly reducing network latency and total execution time.
* **Adversarial Reasoning:** Pits two distinct agent personas against each other using live news sentiment to actively prevent LLM confirmation bias.
* **Strict JSON Enforcement:** Configures the Gemini API backend (`response_mime_type="application/json"`) to return a deterministic, programmatic JSON schema rather than conversational text, bridging the gap between LLM output and traditional algorithmic execution.
* **Dynamic Risk Parameters:** The CRO agent goes beyond binary buy/sell signals by assigning position sizing (allocation) and a fundamental "invalidation condition"—a specific, future news event that acts as a logical stop-loss.
* **Zero-Overhead Audit Trail:** Leverages Python's native `csv` module to automatically append every trade decision, pricing data, and rationale to a local log, ensuring all system decisions can be tracked and reviewed.

## Execution Flow
1. **Data Ingestion:** Fetches real-time pricing and latest news headlines via Yahoo Finance.
2. **Parallel Agent Debate:** Two distinct LLM personas concurrently build cases for their assigned tickers based on the scraped data.
3. **Risk Synthesis:** The CRO agent parses the debate, formats a JSON execution signal, and defines strict invalidation conditions.
4. **Local Dashboard:** Trade decisions and rationales are automatically appended to `opportunity_log.csv`.