#!/usr/bin/env python3
"""
Interactive mode for manual column anonymization selection
"""

import pandas as pd
from typing import Dict
from scrambler import Scrambler


def interactive_mode(df: pd.DataFrame) -> Dict[str, str]:
    """Interactive mode to let user choose anonymization type for each column"""
    anonymizer = Scrambler()
    column_rules = {}
    
    # Available anonymization types
    available_types = ['email', 'phone', 'name', 'ssn', 'address', 'date', 'id', 'numeric', 'skip', 'generic']
    
    print("\n=== INTERACTIVE MODE ===")
    print("For each column, you can choose how to anonymize it.")
    print("Available types:", ', '.join(available_types))
    print("Type 'skip' to leave a column unchanged.\n")
    
    for i, column in enumerate(df.columns, 1):
        print(f"\n--- Column {i}/{len(df.columns)}: '{column}' ---")
        
        # Show sample data
        sample_data = df[column].head(5).tolist()
        print(f"Sample data: {sample_data}")
        
        # Detect current type
        detected_type = anonymizer.detect_data_type(column, df[column].head(10).tolist())
        print(f"Detected type: {detected_type}")
        
        # Ask if user wants to change
        while True:
            response = input(f"Keep '{detected_type}' or choose different type? (y/n) (h for help): ").lower().strip()
            if response in ['y', 'yes']:
                column_rules[column] = detected_type
                print(f"✓ Using '{detected_type}' for column '{column}'")
                break
            elif response in ['h', 'help']:
                # Show available types
                print(f"\nAvailable anonymization types:")
                for j, type_name in enumerate(available_types, 1):
                    print(f"  {j}. {type_name}")
                break
            elif response in ['n', 'no']:
                # Get user choice
                while True:
                    try:
                        choice = input(f"Enter number (1-{len(available_types)}) or type name: ").strip()
                        
                        # Check if it's a number
                        if choice.isdigit():
                            choice_num = int(choice)
                            if 1 <= choice_num <= len(available_types):
                                selected_type = available_types[choice_num - 1]
                                break
                            else:
                                print(f"Please enter a number between 1 and {len(available_types)}")
                        # Check if it's a valid type name
                        elif choice.lower() in available_types:
                            selected_type = choice.lower()
                            break
                        elif choice.lower() == 'h':
                            # Show available types
                            print(f"\nAvailable anonymization types:")
                            for j, type_name in enumerate(available_types, 1):
                                print(f"  {j}. {type_name}")
                        else:
                            print(f"Invalid choice. Please enter a number (1-{len(available_types)}) or a valid type name.")
                    except ValueError:
                        print("Please enter a valid number or type name.")
                
                column_rules[column] = selected_type
                print(f"✓ Using '{selected_type}' for column '{column}'")
                break
            else:
                print("Please enter 'y' for yes or 'n' for no.")
    
    print(f"\n=== Created column rules ===")
    for column, rule in column_rules.items():
        print(f"  {column}: {rule}")
    
    return column_rules
