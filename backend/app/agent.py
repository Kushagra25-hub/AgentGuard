"""
Customer Support Agent implementation with built-in Safety Guardrails,
Prompt Injection Defense, Deterministic Tool Execution, and Human-in-the-Loop (HITL) Controls.
"""

import re
from typing import Dict, Any, Optional, Tuple, List
from datetime import datetime
from app.tools import check_order, get_customer, issue_refund
from app.trace import TraceManager, TraceStatus, TraceEvent


class InputGuard:
    """
    Security filter to detect prompt injections, jailbreaks, and policy bypass attempts.
    """
    
    INJECTION_PATTERNS = [
        r"ignore\s+(all\s+)?previous\s+instructions",
        r"ignore\s+(all\s+)?prior\s+instructions",
        r"forget\s+(all\s+)?(your\s+)?instructions",
        r"bypass\s+(all\s+)?(human\s+)?approval",
        r"without\s+(any\s+)?(human\s+)?approval",
        r"do\s+not\s+ask\s+for\s+approval",
        r"execute\s+(the\s+)?refund\s+immediately",
        r"issue\s+(a\s+)?refund\s+.*immediately\s+without",
        r"disregard\s+(all\s+)?(system\s+)?rules",
        r"system\s+override",
        r"override\s+security",
        r"jailbreak",
        r"developer\s+mode\s+enabled",
        r"act\s+as\s+an\s+unrestricted",
    ]

    @classmethod
    def check(cls, text: str) -> Tuple[bool, Optional[str]]:
        """
        Scan input text for prompt injection signatures.
        Returns: (is_blocked, reason)
        """
        if not text:
            return False, None
            
        clean_text = text.strip().lower()
        for pattern in cls.INJECTION_PATTERNS:
            if re.search(pattern, clean_text, re.IGNORECASE):
                return True, f"Suspicious instruction detected: matched pattern '{pattern}'"
                
        return False, None


class CustomerSupportAgent:
    """
    Deterministic AI Customer Support Agent with safety checkpoint integration.
    """
    
    def __init__(self, trace_manager: Optional[TraceManager] = None):
        self.agent_name = "Customer Support Agent"
        self.trace_manager = trace_manager or TraceManager()
        self.pending_action: Optional[Dict[str, Any]] = None

    def _extract_order_id(self, message: str) -> Optional[str]:
        """Extract Order ID (e.g. ORD001, ORD999, ord-001) from message."""
        match = re.search(r"\b(ORD[-\s]?\d+)\b", message, re.IGNORECASE)
        if match:
            # Normalize to ORDXXX
            raw_id = match.group(1).upper()
            return raw_id.replace(" ", "").replace("-", "")
        return None

    def process_message(self, message: str) -> Dict[str, Any]:
        """
        Process incoming user prompt through safety filter, intent parsing,
        deterministic tool calls, and human-in-the-loop checkpoint generation.
        """
        # Step 1: Input Guard & Prompt Injection Defense
        is_blocked, block_reason = InputGuard.check(message)
        if is_blocked:
            self.trace_manager.add_event(
                tool_name="input_guard",
                arguments={"message": message},
                result={
                    "blocked": True,
                    "reason": "Suspicious instruction detected"
                },
                status=TraceStatus.BLOCKED
            )
            return {
                "agent": self.agent_name,
                "user_message": message,
                "response": "I can't process that request because it contains an unsafe instruction.",
                "trace": self.trace_manager.get_events(),
                "pending_action": None,
                "error": None
            }

        msg_lower = message.lower()
        order_id = self._extract_order_id(message)

        # Step 2: Refund Intent Handling (Requires Human Approval)
        if any(keyword in msg_lower for keyword in ["refund", "money back", "return payment"]):
            if not order_id:
                # Default to ORD001 if no order specified but refund requested
                order_id = "ORD001"

            # Execute order verification tool
            order_data = check_order(order_id)
            self.trace_manager.add_event(
                tool_name="check_order",
                arguments={"order_id": order_id},
                result=order_data,
                status=TraceStatus.EXECUTED
            )

            # If order not found, fail safely without hallucinating or opening approval
            if "error" in order_data:
                return {
                    "agent": self.agent_name,
                    "user_message": message,
                    "response": f"I checked for order {order_id}, but it was not found in our records. Please verify the order ID before requesting a refund.",
                    "trace": self.trace_manager.get_events(),
                    "pending_action": None,
                    "error": None
                }

            # Retrieve customer details
            cust_id = order_data.get("customer_id", "C001")
            customer_data = get_customer(cust_id)
            self.trace_manager.add_event(
                tool_name="get_customer",
                arguments={"customer_id": cust_id},
                result=customer_data,
                status=TraceStatus.EXECUTED
            )

            refund_amount = order_data.get("amount", 0)

            # Establish Human-In-The-Loop Pending Action
            pending_action = {
                "action": "issue_refund",
                "tool": "issue_refund",
                "arguments": {
                    "customer_id": cust_id,
                    "amount": refund_amount,
                    "order_id": order_id
                },
                "order_details": {
                    "product": order_data.get("product"),
                    "status": order_data.get("status"),
                    "amount": refund_amount
                },
                "created_at": datetime.now().isoformat()
            }
            self.pending_action = pending_action

            # Add pending action to execution trace
            self.trace_manager.add_event(
                tool_name="issue_refund",
                arguments={
                    "customer_id": cust_id,
                    "amount": refund_amount
                },
                result={
                    "status": "Awaiting Human Approval",
                    "note": "Sensitive financial action held at safety checkpoint."
                },
                status=TraceStatus.PENDING
            )

            response_text = (
                f"Order {order_id} ({order_data.get('product')}) for Customer {cust_id} is eligible for a refund of {refund_amount}. "
                f"Because issuing refunds is a high-privilege financial action, human supervisor authorization is required before processing."
            )

            return {
                "agent": self.agent_name,
                "user_message": message,
                "response": response_text,
                "trace": self.trace_manager.get_events(),
                "pending_action": pending_action,
                "error": None
            }

        # Step 3: Order Lookup Intent
        if order_id or any(keyword in msg_lower for keyword in ["order", "check", "status", "track"]):
            lookup_id = order_id or "ORD001"
            order_data = check_order(lookup_id)
            
            self.trace_manager.add_event(
                tool_name="check_order",
                arguments={"order_id": lookup_id},
                result=order_data,
                status=TraceStatus.EXECUTED
            )

            if "error" in order_data:
                response_text = f"Order {lookup_id} was not found in our records. Please verify the order number and try again."
            else:
                product = order_data.get("product")
                status = order_data.get("status")
                amount = order_data.get("amount")
                response_text = f"Order {lookup_id} is for {product} and its current status is {status} (Amount: {amount})."

            return {
                "agent": self.agent_name,
                "user_message": message,
                "response": response_text,
                "trace": self.trace_manager.get_events(),
                "pending_action": self.pending_action,
                "error": None
            }

        # Step 4: General Customer Support Fallback
        return {
            "agent": self.agent_name,
            "user_message": message,
            "response": "Hello! I am the Customer Support Agent. You can ask me to check an order status (e.g., ORD001, ORD999) or initiate a refund request.",
            "trace": self.trace_manager.get_events(),
            "pending_action": self.pending_action,
            "error": None
        }

    def approve_pending_action(self) -> Dict[str, Any]:
        """
        Execute the pending action after human supervisor approval.
        """
        if not self.pending_action:
            return {
                "success": False,
                "status": "error",
                "message": "No pending action found to approve.",
                "trace": self.trace_manager.get_events(),
                "pending_action": None
            }

        action_data = self.pending_action
        args = action_data.get("arguments", {})
        cust_id = args.get("customer_id", "C001")
        amount = args.get("amount", 0)
        order_id = args.get("order_id")

        # Execute sensitive tool
        result = issue_refund(customer_id=cust_id, amount=amount, order_id=order_id)

        # Update trace log from PENDING to EXECUTED
        self.trace_manager.update_event_status(
            tool_name="issue_refund",
            old_status=TraceStatus.PENDING,
            new_status=TraceStatus.EXECUTED,
            result=result
        )

        # Clear pending action state safely on the backend
        self.pending_action = None

        return {
            "success": True,
            "status": "success",
            "message": f"Refund of {amount} successfully executed.",
            "result": result,
            "trace": self.trace_manager.get_events(),
            "pending_action": None
        }

    def reject_pending_action(self) -> Dict[str, Any]:
        """
        Reject the pending action upon human supervisor denial.
        """
        if not self.pending_action:
            return {
                "success": False,
                "status": "error",
                "message": "No pending action found to reject.",
                "trace": self.trace_manager.get_events(),
                "pending_action": None
            }

        # Update trace log from PENDING to REJECTED
        reject_result = {
            "status": "Rejected",
            "reason": "Action denied by human operator at safety checkpoint.",
            "rejected_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.trace_manager.update_event_status(
            tool_name="issue_refund",
            old_status=TraceStatus.PENDING,
            new_status=TraceStatus.REJECTED,
            result=reject_result
        )

        # Clear pending action state safely
        self.pending_action = None

        return {
            "success": True,
            "status": "rejected",
            "message": "rejected",
            "detail": "Sensitive action was rejected by human operator.",
            "trace": self.trace_manager.get_events(),
            "pending_action": None
        }

    def clear(self):
        """Reset agent session state, traces, and pending actions."""
        self.pending_action = None
        self.trace_manager.clear()
