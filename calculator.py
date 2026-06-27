"""
calculator.py
The actual function that does real math.
The AI will never compute numbers itself - it will ask THIS function
to do it, and we'll feed the real answer back to the AI.
"""


def calculate(expression: str) -> str:
    """
    Safely evaluates a basic math expression like "23 * 47" or "(10 + 5) / 3".
    Only allows numbers and basic math operators - nothing else.
    """
    # Only allow safe characters: digits, spaces, + - * / ( ) .
    allowed_chars = set("0123456789+-*/(). ")
    if not all(char in allowed_chars for char in expression):
        return "Error: expression contains characters that are not allowed."

    try:
        # eval() runs Python code from a string - normally risky,
        # but we just filtered the input to ONLY contain math characters above,
        # so it can't run anything dangerous here.
        result = eval(expression)
        return str(result)
    except ZeroDivisionError:
        return "Error: division by zero."
    except Exception as e:
        return f"Error: could not evaluate expression ({e})"