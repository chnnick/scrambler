#!/usr/bin/env python3
"""
Interactive mode for manual column anonymization selection
"""

import pandas as pd
from typing import Dict
from scrambler import Scrambler
from colorama import Fore, Back, Style, init

# Initialize colorama for cross-platform color support
init(autoreset=True)


def interactive_mode(df: pd.DataFrame) -> Dict[str, str]:
    """Interactive mode to let user choose anonymization type for each column"""
    anonymizer = Scrambler()
    column_rules = {}
    
    # Available anonymization types
    available_types = ['email', 'phone', 'name', 'ssn', 'address', 'date', 'id', 'integer', 'float', 'skip', 'generic']
    
    print(f"\n{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}🔧 INTERACTIVE MODE{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
    print(f"{Fore.WHITE}For each column, you can choose how to anonymize it.{Style.RESET_ALL}")
    print(f"{Fore.BLUE}Available types:{Style.RESET_ALL} {Fore.GREEN}{', '.join(available_types)}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}Type 'skip' to leave a column unchanged.{Style.RESET_ALL}\n")
    
    for i, column in enumerate(df.columns, 1):
        print(f"\n{Fore.MAGENTA}{'─'*60}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}Column {i}/{len(df.columns)}:{Style.RESET_ALL} {Fore.YELLOW}'{column}'{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'─'*60}{Style.RESET_ALL}")
        
        # Show sample data
        sample_data = df[column].head(5).tolist()
        print(f"{Fore.BLUE}Sample data:{Style.RESET_ALL} {Fore.WHITE}{sample_data}{Style.RESET_ALL}")
        
        # Detect current type
        detected_type = anonymizer.detect_data_type(column, df[column].head(10).tolist())
        print(f"{Fore.GREEN}Detected type:{Style.RESET_ALL} {Fore.CYAN}{detected_type}{Style.RESET_ALL}")
        
        # Ask if user wants to change
        while True:
            response = input(f"{Fore.YELLOW}Keep '{detected_type}' or choose different type? (y/n) (h for help):{Style.RESET_ALL} ").lower().strip()
            if response in ['y', 'yes']:
                column_rules[column] = detected_type
                print(f"{Fore.GREEN}✓{Style.RESET_ALL} Using {Fore.CYAN}'{detected_type}'{Style.RESET_ALL} for column {Fore.YELLOW}'{column}'{Style.RESET_ALL}")
                break
            elif response in ['h', 'help']:
                # Show available types
                print(f"\n{Fore.BLUE}Available anonymization types:{Style.RESET_ALL}")
                for j, type_name in enumerate(available_types, 1):
                    print(f"  {Fore.CYAN}{j}.{Style.RESET_ALL} {Fore.GREEN}{type_name}{Style.RESET_ALL}")
                break
            elif response in ['n', 'no']:
                # Get user choice
                while True:
                    try:
                        choice = input(f"{Fore.YELLOW}Enter number (1-{len(available_types)}) or type name:{Style.RESET_ALL} ").strip()
                        
                        # Check if it's a number
                        if choice.isdigit():
                            choice_num = int(choice)
                            if 1 <= choice_num <= len(available_types):
                                selected_type = available_types[choice_num - 1]
                                break
                            else:
                                print(f"{Fore.RED}Please enter a number between 1 and {len(available_types)}{Style.RESET_ALL}")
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
                            print(f"{Fore.RED}Invalid choice. Please enter a number (1-{len(available_types)}) or a valid type name.{Style.RESET_ALL}")
                    except ValueError:
                        print(f"{Fore.RED}Please enter a valid number or type name.{Style.RESET_ALL}")
                
                column_rules[column] = selected_type
                print(f"{Fore.GREEN}✓{Style.RESET_ALL} Using {Fore.CYAN}'{selected_type}'{Style.RESET_ALL} for column {Fore.YELLOW}'{column}'{Style.RESET_ALL}")
                break
            else:
                print(f"{Fore.RED}Please enter 'y' for yes or 'n' for no.{Style.RESET_ALL}")
    
    print(f"\n{Fore.GREEN}{'='*30}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}✓ Created column rules{Style.RESET_ALL}")
    print(f"{Fore.GREEN}{'='*30}{Style.RESET_ALL}")
    for column, rule in column_rules.items():
        print(f"  {Fore.YELLOW}{column}:{Style.RESET_ALL} {Fore.CYAN}{rule}{Style.RESET_ALL}")
    
    return column_rules
