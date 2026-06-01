"""Order execution and management."""
import time
from binance.client import Client
from binance.exceptions import BinanceAPIException
from bot.logger import logger

def _poll_order(client: Client, symbol: str, response: dict) -> dict:
    """Poll the order status to wait for execution to complete."""
    if response.get('status') == 'FILLED':
        return response
        
    order_id = response.get('orderId')
    if not order_id:
        return response
        
    for _ in range(5):
        time.sleep(0.2)
        try:
            updated_order = client.futures_get_order(symbol=symbol, orderId=order_id)
            if updated_order.get('status') in ('FILLED', 'CANCELED', 'EXPIRED'):
                return updated_order
            response = updated_order
        except Exception as e:
            logger.error(f"Error polling order {order_id}: {e}")
            break
            
    return response

def _normalize_algo_response(response: dict) -> dict:
    """Map algo order fields to the shape expected by the CLI summary table."""
    try:
        executed_qty = float(response.get("actualQty") or response.get("quantity") or 0.0)
    except (ValueError, TypeError):
        executed_qty = 0.0

    try:
        avg_price = float(response.get("actualPrice") or response.get("triggerPrice") or 0.0)
    except (ValueError, TypeError):
        avg_price = 0.0

    return {
        **response,
        "orderId": response.get("actualOrderId") or response.get("algoId"),
        "type": response.get("orderType", response.get("type", "STOP_MARKET")),
        "status": response.get("algoStatus", "N/A"),
        "executedQty": executed_qty,
        "avgPrice": avg_price,
    }

def _poll_algo_order(client: Client, response: dict) -> dict:
    """Poll algo order status until it reaches a terminal state."""
    terminal = ("TRIGGERED", "FINISHED", "CANCELED", "EXPIRED")
    if response.get("algoStatus") in terminal:
        return _normalize_algo_response(response)

    algo_id = response.get("algoId")
    if not algo_id:
        return _normalize_algo_response(response)

    for _ in range(5):
        time.sleep(0.2)
        try:
            updated_order = client._request_futures_api(
                "get", "algoOrder", True, data={"algoId": algo_id}
            )
            if updated_order.get("algoStatus") in terminal:
                return _normalize_algo_response(updated_order)
            response = updated_order
        except Exception as e:
            logger.error(f"Error polling algo order {algo_id}: {e}")
            break

    return _normalize_algo_response(response)

def place_market_order(client: Client, symbol: str, side: str, quantity: float) -> dict:
    """
    Execute a MARKET order on Binance Futures.
    """
    logger.info(f"Placing MARKET {side} order for {quantity} of {symbol}")
    try:
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type='MARKET',
            quantity=quantity
        )
        response = _poll_order(client, symbol, response)
        logger.info(f"Market order successful. Final Response: {response}")
        return response
    except BinanceAPIException as e:
        logger.error(f"Binance API Exception occurred. Status Code: {e.status_code}, Message: {e.message}")
        raise
    except Exception as e:
        logger.error(f"An unexpected error occurred while placing market order: {e}")
        raise

def place_limit_order(client: Client, symbol: str, side: str, quantity: float, price: float) -> dict:
    """
    Execute a LIMIT order on Binance Futures.
    """
    logger.info(f"Placing LIMIT {side} order for {quantity} of {symbol} at price {price}")
    try:
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type='LIMIT',
            timeInForce='GTC',
            quantity=quantity,
            price=price
        )
        response = _poll_order(client, symbol, response)
        logger.info(f"Limit order successful. Final Response: {response}")
        return response
    except BinanceAPIException as e:
        logger.error(f"Binance API Exception occurred. Status Code: {e.status_code}, Message: {e.message}")
        raise
    except Exception as e:
        logger.error(f"An unexpected error occurred while placing limit order: {e}")
        raise

def place_stop_market_order(
    client: Client, symbol: str, side: str, quantity: float, stop_price: float
) -> dict:
    """
    Execute a STOP_MARKET order on Binance Futures.
    """
    logger.info(
        f"Placing STOP_MARKET {side} order for {quantity} of {symbol} at stop price {stop_price}"
    )
    try:
        response = client._request_futures_api(
            "post",
            "algoOrder",
            True,
            data={
                "algoType": "CONDITIONAL",
                "symbol": symbol,
                "side": side,
                "type": "STOP_MARKET",
                "quantity": quantity,
                "triggerPrice": stop_price,
            },
        )
        response = _poll_algo_order(client, response)
        logger.info(f"Stop market order successful. Final Response: {response}")
        return response
    except BinanceAPIException as e:
        logger.error(f"Binance API Exception occurred. Status Code: {e.status_code}, Message: {e.message}")
        raise
    except Exception as e:
        logger.error(f"An unexpected error occurred while placing stop market order: {e}")
        raise

