"""Main entry point for the trading bot application."""
import argparse
from typing import Optional
from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table

from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
)
from bot.client import get_testnet_client
from bot.orders import place_market_order, place_limit_order, place_stop_market_order

console = Console()

def trade(
    symbol: str,
    side: str,
    quantity: float,
    order_type: str,
    price: Optional[float],
    stop_price: Optional[float] = None,
):
    """Execute a trade on Binance Futures Testnet."""
    try:
        # Validate inputs
        valid_symbol = validate_symbol(symbol)
        valid_side = validate_side(side)
        valid_order_type = validate_order_type(order_type)
        valid_quantity = validate_quantity(quantity)
        valid_price = validate_price(valid_order_type, price)
        valid_stop_price = validate_stop_price(valid_order_type, stop_price)

        # Initialize testnet client
        client = get_testnet_client()

        # Place the order
        if valid_order_type == "MARKET":
            response = place_market_order(
                client=client,
                symbol=valid_symbol,
                side=valid_side,
                quantity=valid_quantity
            )
        elif valid_order_type == "LIMIT":
            response = place_limit_order(
                client=client,
                symbol=valid_symbol,
                side=valid_side,
                quantity=valid_quantity,
                price=valid_price
            )
        else:  # STOP_MARKET
            response = place_stop_market_order(
                client=client,
                symbol=valid_symbol,
                side=valid_side,
                quantity=valid_quantity,
                stop_price=valid_stop_price
            )

        # Extract variables for the table
        status = response.get("status", "N/A")
        try:
            executed_qty = float(response.get("executedQty", 0.0))
        except (ValueError, TypeError):
            executed_qty = 0.0
            
        try:
            avg_price = float(response.get("avgPrice", 0.0))
        except (ValueError, TypeError):
            avg_price = 0.0
            
        if avg_price == 0.0:
            try:
                avg_price = float(response.get("price", 0.0))
            except (ValueError, TypeError):
                avg_price = 0.0
                
        try:
            total_value = float(response.get("cumQuote", 0.0))
        except (ValueError, TypeError):
            total_value = 0.0
            
        if total_value == 0.0 and avg_price > 0 and executed_qty > 0:
            total_value = executed_qty * avg_price

        # Print successful order summary
        table = Table(title="Order Execution Summary")
        table.add_column("Order ID", style="cyan")
        table.add_column("Symbol", style="magenta")
        table.add_column("Side", style="green")
        table.add_column("Type", style="yellow")
        table.add_column("Status", style="blue")
        table.add_column("Executed Qty", style="white")
        table.add_column("Avg Price", style="white")
        table.add_column("Total Value (USDT)", style="white")

        table.add_row(
            str(response.get("orderId", "N/A")),
            str(response.get("symbol", "N/A")),
            str(response.get("side", "N/A")),
            str(response.get("type", "N/A")),
            status,
            f"{executed_qty}",
            f"{avg_price:.2f}",
            f"{total_value:.2f}"
        )

        console.print(table)

    except Exception as e:
        console.print(f"[bold red]Error: {e}[/bold red]")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Binance Futures Trading Bot CLI")
    
    # Optional setup for subcommands if we want more than just 'trade' later
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    subparsers.required = True
    
    trade_parser = subparsers.add_parser("trade", help="Execute a trade")
    trade_parser.add_argument(
        "symbol", nargs="?", default=None, type=str,
        help="Trading pair symbol (e.g., BTCUSDT)",
    )
    trade_parser.add_argument(
        "side", nargs="?", default=None, type=str,
        help="BUY or SELL",
    )
    trade_parser.add_argument(
        "quantity", nargs="?", default=None, type=float,
        help="Quantity to trade",
    )
    trade_parser.add_argument(
        "--order-type", "-t", type=str, default=None,
        help="MARKET, LIMIT, or STOP_MARKET",
    )
    trade_parser.add_argument(
        "--price", "-p", type=float, default=None,
        help="Price for LIMIT orders",
    )
    trade_parser.add_argument(
        "--stop-price", "-s", type=float, default=None,
        help="Stop price for STOP_MARKET orders",
    )
    
    args = parser.parse_args()
    
    if args.command == "trade":
        if args.symbol is None:
            args.symbol = Prompt.ask("Which symbol do you want to trade? (e.g., BTCUSDT)")
        if args.side is None:
            args.side = Prompt.ask("Side", choices=["BUY", "SELL"])
        if args.order_type is None:
            args.order_type = Prompt.ask(
                "Order Type",
                choices=["MARKET", "LIMIT", "STOP_MARKET"],
                default="MARKET",
            )
        if args.quantity is None:
            args.quantity = Prompt.ask("Quantity")

        if args.order_type == "LIMIT" and args.price is None:
            args.price = Prompt.ask("Enter the Limit Price")
        if args.order_type == "STOP_MARKET" and args.stop_price is None:
            args.stop_price = Prompt.ask("Enter the Stop Price")

        trade(
            args.symbol,
            args.side,
            args.quantity,
            args.order_type,
            args.price,
            args.stop_price,
        )
