import json
from datetime import timedelta
import pandas as pd
from colorama import Fore, Back, Style, init
from typing import Dict, Any, List, Optional

# Initialize colorama for cross-platform color support
init(autoreset=True)

# Unscrambler class
class Unscrambler:
    """Class to reverse scrambling operations using stored mappings"""
    
    def __init__(self, mappings_file: str = None, mappings: Dict[str, Any] = None):
        """
        Initialize unscrambler with mappings
        
        Args:
            mappings_file: Path to JSON file containing mappings
            mappings: Dict containing mappings (alternative to file)
        """
        if mappings_file:
            with open(mappings_file, 'r') as f:
                self.mappings = json.load(f)
        elif mappings:
            self.mappings = mappings
        else:
            raise ValueError("Either mappings_file or mappings must be provided")
        
        self.reverse_mappings = self.mappings.get('reverse_mappings', {})
        self.date_offsets = self.mappings.get('date_offsets', {})
        self.float_noise = self.mappings.get('float_noise', {})
        self.column_types = self.reverse_mappings.get('_column_types', {})
    
    def unscramble_value(self, value: Any, column: str, data_type: str = None) -> Any:
        """Unscramble a single value"""
        if pd.isna(value):
            return value
        
        if not data_type:
            data_type = self.column_types.get(column, 'generic')
        
        value_str = str(value)
        
        # Try direct reverse mapping first
        if value_str in self.reverse_mappings:
            return self.reverse_mappings[value_str]
        
        # Handle date reversal
        if data_type == 'date' and value_str in self.date_offsets:
            offset_info = self.date_offsets[value_str]
            try:
                parsed_date = pd.to_datetime(value)
                original_date = parsed_date + timedelta(days=offset_info['offset'])
                # Return in same format as input
                if isinstance(value, str):
                    return original_date.strftime('%Y-%m-%d')
                else:
                    return original_date
            except Exception as e:
                # If date parsing fails, return original from mapping
                return offset_info.get('original', value)
        
        # Handle float reversal
        if data_type == 'float' and value_str in self.float_noise:
            noise_info = self.float_noise[value_str]
            try:
                scrambled_value = float(value)
                original_value = scrambled_value + noise_info['noise']
                return round(original_value, 2)
            except:
                return noise_info.get('original', value)
        
        # For integer, try reverse digit mapping
        if data_type == 'integer':
            # Try to reverse using digit mappings
            if value_str in self.reverse_mappings:
                return int(self.reverse_mappings[value_str])
        
        # Default: return as-is if no mapping found
        return value
    
    def unscramble_dataframe(self, df: pd.DataFrame, column_rules: Dict[str, str] = None) -> pd.DataFrame:
        """
        Unscramble entire dataframe
        
        Args:
            df: Scrambled dataframe
            column_rules: Optional dict mapping column names to data types (if not in mappings)
        """
        df_copy = df.copy()
        
        # loop through each column in the dataframe
        for column in df_copy.columns:
            data_type = None
            if column_rules and column in column_rules:
                data_type = column_rules[column]
            elif column in self.column_types:
                data_type = self.column_types[column]
            
            if data_type == 'skip':
                continue
            
            print(f"{Fore.CYAN}→{Style.RESET_ALL} Unscrambling column {Fore.YELLOW}'{column}'{Style.RESET_ALL} (type: {Fore.GREEN}{data_type or 'auto'}{Style.RESET_ALL})")
            
            df_copy[column] = df_copy[column].apply(
                lambda x: self.unscramble_value(x, column, data_type)
            )
        
        return df_copy
