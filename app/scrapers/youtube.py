from datetime import datetime, timedelta, timezone
from typing import List, Optional

def square(numbers : List[int])-> List[int]:
    return [x**2 for x in numbers]
result = square([1, 2, 3, 4, 5])

print(result)

def find_user(user_id : int)-> Optional[str]:
    users = {1: "Alice", 2: "Bob", 3: "Charlie"}
    return users.get(user_id)

print(find_user(4))