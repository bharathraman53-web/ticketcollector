"""Offline checks for the local Python tool. This does not call Gemini."""
from main import lookup_order_status

def run_tests():
    known = lookup_order_status("a123")
    assert known["found"] is True
    assert known["status"] == "Shipped"
    unknown = lookup_order_status("Z999")
    assert unknown["found"] is False
    assert unknown["message"] == "Order not found"
    print("PASS: known order returns the correct status")
    print("PASS: unknown order returns 'Order not found'")
    print("PASS: order IDs are normalized to uppercase")
    print("\nOffline function tests: 3 passed, 0 failed")

if __name__ == "__main__":
    run_tests()
