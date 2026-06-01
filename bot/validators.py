"""Validation logic for inputs and trading parameters."""
from typing import Union, Optional

def validate_symbol(symbol: str) -> str:
    """
    Validate and format the trading symbol.
    """
    if not isinstance(symbol, str):
        raise ValueError("Symbol must be a string.")
    
    clean_symbol = symbol.strip().upper()
    if not clean_symbol:
        raise ValueError("Symbol cannot be empty.")
    
    return clean_symbol

def validate_side(side: str) -> str:
    """
    Validate and format the side (BUY or SELL).
    """
    if not isinstance(side, str):
        raise ValueError("Side must be a string.")
        
    clean_side = side.strip().upper()
    if clean_side not in ("BUY", "SELL"):
        raise ValueError(f"Invalid side '{side}'. Must be 'BUY' or 'SELL'.")
        
    return clean_side

def validate_order_type(order_type: str) -> str:
    """
    Validate and format the order type (MARKET, LIMIT, or STOP_MARKET).
    """
    if not isinstance(order_type, str):
        raise ValueError("Order type must be a string.")
        
    clean_type = order_type.strip().upper()
    if clean_type not in ("MARKET", "LIMIT", "STOP_MARKET"):
        raise ValueError(
            f"Invalid order type '{order_type}'. Must be 'MARKET', 'LIMIT', or 'STOP_MARKET'."
        )
        
    return clean_type

def validate_quantity(quantity: Union[str, float]) -> float:
    """
    Validate the order quantity. Must be a float greater than 0.
    """
    try:
        float_qty = float(quantity)
    except (ValueError, TypeError):
        raise ValueError(f"Invalid quantity '{quantity}'. Must be a number.")
        
    if float_qty <= 0:
        raise ValueError(f"Quantity must be greater than 0, got {float_qty}.")
        
    return float_qty

def validate_price(order_type: str, price: Optional[Union[str, float]]) -> Optional[float]:
    """
    Validate the order price based on the order type.
    LIMIT orders require a price > 0.
    MARKET orders ignore the price and return None.
    """
    if order_type in ("MARKET", "STOP_MARKET"):
        return None
        
    if order_type == "LIMIT":
        if price is None:
            raise ValueError("LIMIT order requires a price.")
        try:
            float_price = float(price)
        except (ValueError, TypeError):
            raise ValueError(f"Invalid price '{price}'. Must be a number.")
            
        if float_price <= 0:
            raise ValueError(f"Price must be greater than 0, got {float_price}.")
            
        return float_price
        
    return None

def validate_stop_price(order_type: str, stop_price: Optional[Union[str, float]]) -> Optional[float]:
    """
    Validate the stop price based on the order type.
    STOP_MARKET orders require a stop_price > 0.
    Other order types ignore stop_price and return None.
    """
    if order_type != "STOP_MARKET":
        return None

    if stop_price is None:
        raise ValueError("STOP_MARKET order requires a stop_price.")
    try:
        float_stop = float(stop_price)
    except (ValueError, TypeError):
        raise ValueError(f"Invalid stop_price '{stop_price}'. Must be a number.")

    if float_stop <= 0:
        raise ValueError(f"Stop price must be greater than 0, got {float_stop}.")

    return float_stop

