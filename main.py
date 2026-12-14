
import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


# ==================================================
# 1. CONFIGURATION
# ==================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

if not API_KEY:
    raise SystemExit("ERROR: GEMINI_API_KEY is missing in .env")

client = genai.Client(api_key=API_KEY)


# ==================================================
# 2. SAMPLE ORDER DATABASE
# ==================================================

ORDERS = {
    "A123": {
        "status": "Shipped",
        "location": "Chennai Distribution Center",
        "delivery": "December 16, 2026"
    },
    "B456": {
        "status": "Processing",
        "location": "Warehouse",
        "delivery": "December 18, 2026"
    },
    "C789": {
        "status": "Out for delivery",
        "location": "Chennai",
        "delivery": "December 14, 2026"
    },
    "D234": {
        "status": "Delivered",
        "location": "Customer Address",
        "delivery": "December 12, 2026"
    },
    "E567": {
        "status": "Cancelled",
        "location": "Order System",
        "delivery": "Not applicable"
    },
    "F890": {
        "status": "Delayed",
        "location": "Regional Warehouse",
        "delivery": "December 19, 2026"
    }
}


# ==================================================
# 3. PYTHON TOOL FUNCTION
# ==================================================

def lookup_order_status(order_id: str) -> dict:
    """Look up the shipping status of an order."""

    order_id = order_id.strip().upper()

    print(f"\n[PYTHON TOOL] Looking up order: {order_id}")

    order = ORDERS.get(order_id)

    if order is None:
        return {
            "found": False,
            "order_id": order_id,
            "message": "Order not found"
        }

    return {
        "found": True,
        "order_id": order_id,
        "status": order["status"],
        "location": order["location"],
        "delivery": order["delivery"]
    }


# ==================================================
# 4. TOOL-CALLING AGENT
# ==================================================

def ask_agent(question: str):

    print("\n" + "=" * 55)
    print(f"[USER] {question}")
    print("=" * 55)

    # Define the function schema
    function_declaration = types.FunctionDeclaration(
        name="lookup_order_status",
        description=(
            "Look up the shipping status, location, "
            "and estimated delivery of an order using its ID."
        ),
        parameters_json_schema={
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "The order ID, for example A123"
                }
            },
            "required": ["order_id"]
        }
    )

    tool = types.Tool(
        function_declarations=[function_declaration]
    )

    # Send question to Gemini
    response = client.models.generate_content(
        model=MODEL,
        contents=question,
        config=types.GenerateContentConfig(
            tools=[tool],
            tool_config=types.ToolConfig(
                function_calling_config=types.FunctionCallingConfig(
                    mode="ANY"
                )
            )
        )
    )

    # Check whether Gemini selected a function
    function_calls = response.function_calls or []

    if not function_calls:
        print("\n[MODEL DECISION]")
        print("Gemini did not select a Python function.")
        print("\n[FINAL ANSWER]")
        print(response.text)
        return

    print("\n[MODEL DECISION]")
    print("Gemini selected a Python function!")

    # Execute each requested function
    function_response_parts = []

    for call in function_calls:

        if call.name != "lookup_order_status":
            raise RuntimeError(
                f"Unexpected function: {call.name}"
            )

        arguments = dict(call.args)

        print("\n[TOOL CALL]")
        print(f"Function: {call.name}")
        print(f"Arguments: {arguments}")

        # Execute Python function
        result = lookup_order_status(**arguments)

        print("\n[TOOL RESULT]")
        print(json.dumps(result, indent=4))

        # Prepare result for Gemini
        function_response_parts.append(
            types.Part.from_function_response(
                name=call.name,
                response={
                    "result": result
                }
            )
        )

    # Send original model response and tool result to Gemini
    print("\n[SENDING TOOL RESULT BACK TO GEMINI]")

    final_response = client.models.generate_content(
        model=MODEL,
        contents=[
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=question)
                ]
            ),

            # Preserve Gemini's original function-call response
            response.candidates[0].content,

            # Function response uses the supported user role
            types.Content(
                role="user",
                parts=function_response_parts
            )
        ],
        config=types.GenerateContentConfig(
            tools=[tool]
        )
    )

    print("\n[FINAL ANSWER]")
    print(final_response.text)

    print("\n" + "=" * 55)


# ==================================================
# 5. MAIN PROGRAM
# ==================================================

if __name__ == "__main__":

    print("\n" + "=" * 55)
    print("       WEEK 1 - TOOL-CALLING ORDER ASSISTANT")
    print("=" * 55)

    print("\nTry: What's the status of order A123?")
    print("Try: What's the status of order Z999?")

    print("\nType 'exit' to stop the application.")

    while True:

        question = input("\nYou: ").strip()

        if question.lower() == "exit":
            print("\nThank you for using the Order Assistant!")
            break

        if not question:
            print("Please enter a question.")
            continue

        try:
            ask_agent(question)

        except Exception as error:
            print("\n[ERROR]")
            print(f"{type(error).__name__}: {error}")
            print("Please check your API key, model and internet connection.")
