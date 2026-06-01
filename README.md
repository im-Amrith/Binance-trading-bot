# Binance Futures Trading Bot

A command-line trading bot for **Binance USD-M Futures Testnet**, with support for market, limit, and stop-market orders, plus an interactive Rich prompt wizard.

## Tech Stack

- **Python 3.10+**
- **python-binance** — Binance API client (Futures testnet via `testnet.binancefuture.com`)
- **argparse** — CLI argument parsing (all core trade inputs are optional)
- **Rich** — Interactive prompts, colored errors, and order summary tables
- **python-dotenv** — API key management

## Setup Instructions

### 1. Create and activate a virtual environment

From the `trading_bot` directory:

```bash
cd trading_bot
python -m venv venv

# Windows
.\venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

If your virtual environment lives in the parent folder (`primetrade/.venv`), activate that instead and run commands from `trading_bot`.

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API keys

Create a `.env` file in `trading_bot` (copy from `.env.example` if you have one). Generate keys at [Binance Futures Testnet](https://testnet.binancefuture.com/).

```env
BINANCE_TESTNET_API_KEY=your_testnet_api_key
BINANCE_TESTNET_API_SECRET=your_testnet_api_secret
```

## CLI Reference

Entry point: `main.py`  
Command: `trade`

```text
python main.py trade [symbol] [side] [quantity] [options]
```

| Argument / flag | Required | Description |
|-----------------|----------|-------------|
| `symbol` | No* | Trading pair, e.g. `BTCUSDT` |
| `side` | No* | `BUY` or `SELL` |
| `quantity` | No* | Order size (must be &gt; 0) |
| `--order-type`, `-t` | No* | `MARKET`, `LIMIT`, or `STOP_MARKET` (wizard default: `MARKET`) |
| `--price`, `-p` | For `LIMIT` | Limit price |
| `--stop-price`, `-s` | For `STOP_MARKET` | Trigger price (algo order API) |

\*Any omitted positional field is collected by the **interactive wizard** (`rich.prompt`).

### Order types

| Type | Endpoint | Notes |
|------|----------|--------|
| `MARKET` | Standard futures order | Fills at market price |
| `LIMIT` | Standard futures order | Requires `--price` |
| `STOP_MARKET` | Algo order API (`/fapi/v1/algoOrder`) | Requires `--stop-price` (`triggerPrice`). Conditional order; may show status `NEW` until price triggers |

**STOP_MARKET trigger rules (Binance):**

- **BUY** — triggers when mark/contract price **≥** `triggerPrice`
- **SELL** — triggers when mark/contract price **≤** `triggerPrice`

Pick a stop price on the correct side of the current market, or Binance may reject the order (e.g. “Order would immediately trigger”).

## Usage Examples

### Market order

```bash
python main.py trade BTCUSDT BUY 0.001 --order-type MARKET
```

Short form (`MARKET` is the wizard default; omit `-t` only if you pass all positionals):

```bash
python main.py trade BTCUSDT BUY 0.001
```

### Limit order

```bash
python main.py trade ETHUSDT SELL 0.01 --order-type LIMIT --price 3200.5
```

### Stop-market order

```bash
python main.py trade BTCUSDT BUY 0.001 --order-type STOP_MARKET --stop-price 65000
```

```bash
python main.py trade BTCUSDT SELL 0.001 -t STOP_MARKET -s 95000
```

### Interactive wizard

Omit any core field to be prompted:

```bash
python main.py trade
```

Partial CLI (wizard fills the rest):

```bash
python main.py trade BTCUSDT
```

```bash
python main.py trade BTCUSDT BUY 0.001
# Prompts only for order type (and limit/stop price if needed)
```

## Test Cases

Run these from the `trading_bot` directory with the virtual environment active and valid testnet keys in `.env`.

### Happy path — live testnet orders

Use symbols and sizes allowed on testnet. Adjust prices to current market levels before running limit/stop tests.

#### TC-01: Market BUY (full CLI)

```bash
python main.py trade BTCUSDT BUY 0.001 --order-type MARKET
```

**Expected:** `Order Execution Summary` table; status typically `FILLED`; log line `Placing MARKET BUY order...`.

#### TC-02: Market SELL (minimal flags)

```bash
python main.py trade BTCUSDT SELL 0.001 -t MARKET
```

**Expected:** Same as TC-01 for a sell-side market order.

#### TC-03: Limit BUY (far below market)

Place a limit well below the current price so it rests on the book (not filled immediately).

```bash
python main.py trade BTCUSDT BUY 0.001 --order-type LIMIT --price 50000
```

**Expected:** Order accepted; status may be `NEW` or partial fill depending on market.

#### TC-04: Limit SELL (far above market)

```bash
python main.py trade BTCUSDT SELL 0.001 --order-type LIMIT --price 150000
```

**Expected:** Limit order placed; status `NEW` if not marketable.

#### TC-05: Stop-market BUY (stop above market)

Use a trigger **above** the current BTC price so the order stays conditional.

```bash
python main.py trade BTCUSDT BUY 0.001 --order-type STOP_MARKET --stop-price 120000
```

**Expected:** Algo order created; log `Placing STOP_MARKET BUY order...`; table status often `NEW` until price reaches trigger.

#### TC-06: Stop-market SELL (stop below market)

Use a trigger **below** the current BTC price.

```bash
python main.py trade BTCUSDT SELL 0.001 --order-type STOP_MARKET --stop-price 50000
```

**Expected:** Algo order accepted with status `NEW` until price falls to trigger.

#### TC-07: Interactive wizard — MARKET

```bash
python main.py trade
```

**Prompt sequence (example):**

1. Symbol → `BTCUSDT`
2. Side → `BUY`
3. Order Type → `MARKET`
4. Quantity → `0.001`

**Expected:** Same outcome as TC-01.

#### TC-08: Interactive wizard — LIMIT

```bash
python main.py trade
```

Choose `LIMIT` for order type; enter limit price when prompted.

**Expected:** Limit order placed; no `--price` flag needed on CLI.

#### TC-09: Interactive wizard — STOP_MARKET

```bash
python main.py trade
```

Choose `STOP_MARKET`; enter stop price when prompted.

**Expected:** Algo stop order placed via testnet.

#### TC-10: Hybrid CLI + wizard

```bash
python main.py trade BTCUSDT BUY 0.001
```

**Expected:** Wizard asks only for order type (and price/stop if applicable).

---

### Validation — no API call (errors before order placement)

These should print a **red** `Error: ...` message in the terminal and **not** place an order.

#### TC-11: LIMIT without price (CLI)

```bash
python main.py trade BTCUSDT BUY 0.001 --order-type LIMIT
```

**Expected:** `LIMIT order requires a price.`

#### TC-12: STOP_MARKET without stop price (CLI)

```bash
python main.py trade BTCUSDT BUY 0.001 --order-type STOP_MARKET
```

**Expected:** `STOP_MARKET order requires a stop_price.`

#### TC-13: Invalid side

```bash
python main.py trade BTCUSDT HOLD 0.001 --order-type MARKET
```

**Expected:** `Invalid side 'HOLD'. Must be 'BUY' or 'SELL'.`

#### TC-14: Invalid order type

```bash
python main.py trade BTCUSDT BUY 0.001 --order-type STOP_LIMIT
```

**Expected:** `Invalid order type 'STOP_LIMIT'. Must be 'MARKET', 'LIMIT', or 'STOP_MARKET'.`

#### TC-15: Non-positive quantity

```bash
python main.py trade BTCUSDT BUY 0 --order-type MARKET
```

**Expected:** `Quantity must be greater than 0...`

#### TC-16: Invalid stop price

```bash
python main.py trade BTCUSDT BUY 0.001 --order-type STOP_MARKET --stop-price 0
```

**Expected:** `Stop price must be greater than 0...`

---

### Connectivity / configuration

#### TC-17: Missing or invalid API keys

Temporarily rename `.env` or clear keys, then:

```bash
python main.py trade BTCUSDT BUY 0.001 -t MARKET
```

**Expected:** Client initialization or API authentication error in red; details in `trading_bot.log`.

#### TC-18: Successful client init (smoke)

With valid keys:

```bash
python main.py trade BTCUSDT BUY 0.001 -t MARKET
```

**Expected:** Log line `Successfully initialized Binance Futures Testnet client. Time offset applied: ...ms`

---

## Logging and Error Handling

- **Terminal errors:** Exceptions (`BinanceAPIException`, validation errors, network issues) are shown in bold red without a full stack trace in normal use.
- **Log file:** `trading_bot.log` in the `trading_bot` directory records INFO/ERROR for debugging.
- **Validation:** Symbol, side, order type, quantity, limit price, and stop price are validated **before** any Binance request.

## Project Layout

```text
trading_bot/
├── main.py              # CLI entry point and Rich wizard
├── bot/
│   ├── client.py        # Futures testnet client (futures ping, time sync)
│   ├── orders.py        # MARKET, LIMIT, STOP_MARKET (algo) placement
│   ├── validators.py    # Input validation
│   ├── config.py        # Environment variables
│   └── logger.py        # Logging setup
├── requirements.txt
├── .env                 # Your keys (not committed)
└── trading_bot.log      # Runtime log
```

## Execution Proof

Below are screenshots from the Binance Futures Testnet UI confirming the successful placement, routing, and execution of the bot's CLI commands:

### 1. Open Orders (Basic - Limit Orders)
*Proof of resting limit orders successfully placed in the order book.*
![Open Limit Orders](proof/basic.png)

### 2. Open Orders (Conditional - Stop Market Orders)
*Proof of the bot successfully routing advanced order types to the Conditional trigger engine.*
![Open Stop Market Orders](proof/cond.png)

### 3. Order History
*Proof of successful Market order executions confirmed by the matching engine.*
![Order History](proof/order_hist.png)

### 4. Trade History
*Proof of final trade settlement, matching the executed quantities and total USDT values outputted by our CLI Rich table.*
![Trade History](proof/trade_hist.png)


## Troubleshooting

| Symptom | Likely cause | What to do |
|---------|----------------|------------|
| `Failed to resolve 'testnet.binance.vision'` | Spot testnet DNS / deprecated ping | Use current `bot/client.py` (`FuturesTestnetClient` pings futures testnet only) |
| `-4120` Algo Order API | `STOP_MARKET` sent to old order endpoint | Ensure you are on the latest `bot/orders.py` (uses `/fapi/v1/algoOrder`) |
| `-2021` Order would immediately trigger | Stop price on wrong side of market | Adjust `--stop-price` per BUY/SELL rules above |
| `NEW` on stop order | Normal — waiting for trigger | Wait for price to hit `triggerPrice` or cancel on testnet UI |
