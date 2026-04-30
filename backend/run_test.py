import sys
import json
from core.data_processor import process_csv

if __name__ == '__main__':
    try:
        results = process_csv('test_data.csv')
        print(json.dumps(results, indent=2))
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
