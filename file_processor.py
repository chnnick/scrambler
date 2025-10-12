#!/usr/bin/env python3
"""
File processing functions for CSV and Excel files
"""

import pandas as pd
from datetime import datetime
from typing import Dict, Optional
from scrambler import Scrambler
from colorama import Fore, Back, Style, init

# Initialize colorama for cross-platform color support
init(autoreset=True)


def process_file(input_file: str, output_file: str, column_rules: Optional[Dict[str, str]] = None, 
                seed: Optional[int] = None, interactive: bool = False):
    """Process a CSV or Excel file and anonymize it"""
    
    # Detect file type and read
    if input_file.endswith(('.xlsx', '.xls')):
        df = pd.read_excel(input_file)
    elif input_file.endswith('.csv'):
        df = pd.read_csv(input_file)
        # Check if we have unnamed columns (indicating headers might be in data)
        if any(col.startswith('Unnamed:') for col in df.columns):
            # Use first row as column names
            df.columns = df.iloc[0]
            df = df.drop(df.index[0]).reset_index(drop=True)
            print("Detected headers in first data row, using them as column names")
    else:
        raise ValueError("Unsupported file type. Use CSV or Excel files.")
    
    print(f"{Fore.GREEN}✓{Style.RESET_ALL} Loaded file with {Fore.CYAN}{len(df)}{Style.RESET_ALL} rows and {Fore.CYAN}{len(df.columns)}{Style.RESET_ALL} columns")
    print(f"{Fore.BLUE}Columns:{Style.RESET_ALL} {', '.join(df.columns)}")
    
    # Anonymize data
    anonymizer = Scrambler(seed=seed)

    # if interactive mode, get column rules from user input
    if interactive:
        from interactive import interactive_mode
        column_rules = interactive_mode(df)

    df_anonymized = anonymizer.anonymize_dataframe(df, column_rules)

    
    # Save output
    if output_file.endswith(('.xlsx', '.xls')):
        df_anonymized.to_excel(output_file, index=False)
    else:
        df_anonymized.to_csv(output_file, index=False)
    
    print(f"\n{Fore.GREEN}✓{Style.RESET_ALL} Anonymized data saved to: {Fore.YELLOW}{output_file}{Style.RESET_ALL}")


def process_clipboard(column_rules: Optional[Dict[str, str]] = None, interactive: bool = False):
    """Process data from clipboard (copy-paste from Excel/Sheets)"""
    try:
        df = pd.read_clipboard()
        print(f"{Fore.GREEN}✓{Style.RESET_ALL} Loaded clipboard data with {Fore.CYAN}{len(df)}{Style.RESET_ALL} rows and {Fore.CYAN}{len(df.columns)}{Style.RESET_ALL} columns")
        
        anonymizer = Scrambler()

        # if interactive mode, get column rules from user input
        if interactive:
            from interactive import interactive_mode
            column_rules = interactive_mode(df)
      
        df_anonymized = anonymizer.anonymize_dataframe(df, column_rules)
        
        # Copy back to clipboard
        df_anonymized.to_clipboard(index=False)
        print(f"\n{Fore.GREEN}✓{Style.RESET_ALL} Anonymized data copied back to clipboard!")
        
        # Also save to file
        output_file = f"anonymized_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df_anonymized.to_csv(output_file, index=False)
        print(f"{Fore.BLUE}Also saved to:{Style.RESET_ALL} {Fore.YELLOW}{output_file}{Style.RESET_ALL}")
        
    except Exception as e:
        print(f"{Fore.RED}✗{Style.RESET_ALL} Error reading clipboard: {Fore.RED}{e}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Make sure you've copied data from Excel/Sheets first{Style.RESET_ALL}")
