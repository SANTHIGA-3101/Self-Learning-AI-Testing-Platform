def divide(a, b):
    # BUG: does not handle division by zero
    return a / b

def is_even(number):
    # BUG: incorrect logic for odd/even
    return number % 2 == 1

def calculate_discount(price, percentage):
    # TODO: validate percentage and calculate discount
    pass

def normalize_username(name):
    return name.strip().lower()
