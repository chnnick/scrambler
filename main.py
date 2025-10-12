#!/usr/bin/env python3
"""
Data Anonymizer for CSV and Excel files
Supports multiple anonymization techniques for different data types
"""

import argparse
from file_processor import process_file, process_clipboard


def main():
    parser = argparse.ArgumentParser(description='Anonymize CSV/Excel data')
    parser.add_argument('input', nargs='?', help='Input CSV or Excel file')
    parser.add_argument('-o', '--output', help='Output file (default: anonymized_<input>)')
    parser.add_argument('-c', '--clipboard', action='store_true', help='Process clipboard data')
    parser.add_argument('-s', '--seed', type=int, help='Random seed for reproducible results')
    parser.add_argument('-r', '--rules', help='JSON file with column anonymization rules')
    parser.add_argument('-i', '--interactive', action='store_true', help='Manually process each column for anonymization')
    
    args = parser.parse_args()
    
    if args.clipboard:
        process_clipboard(interactive=args.interactive)
    elif args.input:
        output = args.output or f"anonymized_{args.input}"
        
        # Load custom rules if provided
        column_rules = None
        if args.rules:
            import json
            with open(args.rules, 'r') as f:
                column_rules = json.load(f)
        
        process_file(args.input, output, column_rules, args.seed, interactive=args.interactive)
    else:
        print("Usage examples:")
        print("  python main.py data.csv")
        print("  python main.py data.xlsx -o output.xlsx")
        print("  python main.py --clipboard")
        print("  python main.py --clipboard -i")
        print("  python main.py data.csv -i")
        print("  python main.py data.xlsx -i")
        print("  python main.py data.xlsx -r rules.json")
        print("\nColumn rule types: email, phone, name, ssn, address, date, id, integer, float, skip, generic")


if __name__ == "__main__":
    main()