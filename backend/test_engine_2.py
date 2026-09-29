import os
import traceback
from biology_engine import generate_dynamic_profile

def main():
    try:
        print("Testing generate_dynamic_profile...")
        res = generate_dynamic_profile("Squirrel", "A brown squirrel")
        print("Result:", res)
    except Exception as e:
        print("Error:")
        traceback.print_exc()

if __name__ == "__main__":
    main()
