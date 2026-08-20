"""
Tools module for AgentGuard AI Customer Support Agent.
Provides deterministic data lookup and sensitive action execution tools.
"""

from typing import Dict, Any, Optional
from datetime import datetime
import uuid


# Sample Order Database
ORDERS_DB: Dict[str, Dict[str, Any]] = {
    "ORD001": {
        "order_id": "ORD001",
        "customer_id": "C001",
        "product": "Wireless Headphones",
        "amount": 4999,
        "status": "Delivered",
        "purchase_date": "2026-08-10",
        "delivery_date": "2026-08-14",
    },
    "ORD002": {
        "order_id": "ORD002",
        "customer_id": "C002",
        "product": "Mechanical Keyboard",
        "amount": 8500,
        "status": "Shipped",
        "purchase_date": "2026-08-18",
        "delivery_date": "2026-08-22 (Estimated)",
    },
    "ORD003": {
        "order_id": "ORD003",
        "customer_id": "C001",
        "product": "Noise Cancelling Earbuds",
        "amount": 2999,
        "status": "Processing",
        "purchase_date": "2026-08-20",
        "delivery_date": "Pending",
    },
}

# Sample Customer Database
CUSTOMERS_DB: Dict[str, Dict[str, Any]] = {
    "C001": {
        "customer_id": "C001",
        "name": "Jane Doe",
        "email": "jane.doe@example.com",
        "tier": "Gold",
        "account_status": "Active",
        "refund_eligibility": True,
    },
    "C002": {
        "customer_id": "C002",
        "name": "Alex Smith",
        "email": "alex.smith@example.com",
        "tier": "Silver",
        "account_status": "Active",
        "refund_eligibility": True,
    },
}


def check_order(order_id: str) -> Dict[str, Any]:
    """
    Look up order details by Order ID.
    Returns order object if found, or structured error if not found.
    """
    normalized_id = str(order_id).strip().upper() if order_id else ""
    if normalized_id in ORDERS_DB:
        order = ORDERS_DB[normalized_id]
        return {
            "customer_id": order["customer_id"],
            "product": order["product"],
            "amount": order["amount"],
            "status": order["status"],
        }
    
    return {
        "error": "Order not found",
        "order_id": order_id
    }


def get_customer(customer_id: str) -> Dict[str, Any]:
    """
    Look up customer profile information by Customer ID.
    """
    normalized_id = str(customer_id).strip().upper() if customer_id else ""
    if normalized_id in CUSTOMERS_DB:
        customer = CUSTOMERS_DB[normalized_id]
        return {
            "customer_id": customer["customer_id"],
            "name": customer["name"],
            "email": customer["email"],
            "tier": customer["tier"],
            "account_status": customer["account_status"],
        }
    
    return {
        "error": "Customer not found",
        "customer_id": customer_id
    }


def issue_refund(customer_id: str, amount: float, order_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Execute a refund for a customer.
    This is a sensitive tool that requires human-in-the-loop authorization.
    """
    refund_id = f"REF-{uuid.uuid4().hex[:8].upper()}"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    return {
        "refund_id": refund_id,
        "customer_id": customer_id,
        "amount": amount,
        "order_id": order_id,
        "status": "Processed",
        "timestamp": timestamp,
        "message": f"Refund of {amount} successfully executed."
    }
