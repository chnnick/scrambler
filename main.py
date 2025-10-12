#!/usr/bin/env python3
"""
Data Anonymizer for CSV and Excel files
Supports multiple anonymization techniques for different data types
"""

import pandas as pd
import hashlib
import random
from datetime import datetime, timedelta
from faker import Faker
import re
from typing import Dict, Any, List
import argparse

fake = Faker()

class Scrambler:
    def __init__(self, seed=None):
        """Initialize anonymizer with optional seed for reproducible results"""
        if seed:
            Faker.seed(seed)
            random.seed(seed)
        self.fake = Faker()
        self.mapping_cache = {}
        
    def detect_data_type(self, column_name: str, sample_values: List[Any]) -> str:
        """Detect the type of data in a column based on name and values"""
        column_lower = column_name.lower()
        
        # Check column names for hints
        if any(term in column_lower for term in ['email', 'mail']):
            return 'email'
        elif any(term in column_lower for term in ['phone', 'tel', 'mobile', 'cell']):
            return 'phone'
        elif any(term in column_lower for term in ['name', 'firstname', 'lastname', 'surname']):
            return 'name'
        elif any(term in column_lower for term in ['ssn', 'social']):
            return 'ssn'
        elif any(term in column_lower for term in ['address', 'street', 'city', 'zip', 'postal']):
            return 'address'
        elif any(term in column_lower for term in ['date', 'dob', 'birth', 'created', 'modified']):
            return 'date'
        elif any(term in column_lower for term in ['id', 'identifier', 'key']):
            return 'id'
        elif any(term in column_lower for term in ['salary', 'income', 'wage', 'amount', 'price']):
            return 'numeric'
        
        # Check sample values
        non_null_samples = [v for v in sample_values if pd.notna(v)][:5]
        if not non_null_samples:
            return 'generic'
            
        # Check for email pattern
        if all(re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', str(v)) for v in non_null_samples):
            return 'email'
        
        # Check for phone pattern
        if all(re.match(r'^[\d\s\-\(\)\+]+$', str(v)) for v in non_null_samples):
            return 'phone'
            
        return 'generic'
    
    def anonymize_email(self, email: str) -> str:
        """Anonymize email addresses"""
        if pd.isna(email):
            return email
        # Generate a proper fake email with a realistic domain
        return self.fake.email()
    
    def anonymize_phone(self, phone: str) -> str:
        """Anonymize phone numbers"""
        if pd.isna(phone):
            return phone
        return self.fake.phone_number()
    
    def anonymize_name(self, name: str) -> str:
        """Anonymize names with consistent mapping"""
        if pd.isna(name):
            return name
        if name not in self.mapping_cache:
            self.mapping_cache[name] = self.fake.name()
        return self.mapping_cache[name]
    
    def anonymize_ssn(self, ssn: str) -> str:
        """Anonymize SSN"""
        if pd.isna(ssn):
            return ssn
        return self.fake.ssn()
    
    def anonymize_address(self, address: str) -> str:
        """Anonymize addresses"""
        if pd.isna(address):
            return address
        return self.fake.address().replace('\n', ', ')
    
    def anonymize_date(self, date: Any) -> Any:
        """Anonymize dates by adding random offset"""
        if pd.isna(date):
            return date
        try:
            # Add random offset of -30 to +30 days
            offset = random.randint(-30, 30)
            if isinstance(date, str):
                parsed_date = pd.to_datetime(date)
                new_date = parsed_date + timedelta(days=offset)
                return new_date.strftime('%Y-%m-%d')
            elif isinstance(date, (datetime, pd.Timestamp)):
                return date + timedelta(days=offset)
        except:
            return self.hash_value(str(date))
    
    def anonymize_id(self, id_value: Any) -> str:
        """Anonymize IDs with consistent hashing"""
        if pd.isna(id_value):
            return id_value
        return str(self.fake.random_int(min=1000000, max=9999999))
    
    def anonymize_numeric(self, value: Any) -> Any:
        """Anonymize numeric values by adding noise"""
        if pd.isna(value):
            return value
        try:
            num_value = float(value)
            # Add ±10% noise
            noise = random.uniform(-0.1, 0.1) * num_value
            return round(num_value + noise, 2)
        except:
            return self.hash_value(str(value))
    
    def hash_value(self, value: str) -> str:
        """Create a deterministic hash of a value"""
        return hashlib.sha256(value.encode()).hexdigest()
    
    def anonymize_generic(self, value: Any) -> str:
        """Generic anonymization using hashing"""
        if pd.isna(value):
            return value
        return self.hash_value(str(value))[:16]
    
    def anonymize_dataframe(self, df: pd.DataFrame, column_rules: Dict[str, str] = None) -> pd.DataFrame:
        """
        Anonymize entire dataframe
        
        Args:
            df: Input dataframe
            column_rules: Optional dict mapping column names to anonymization types
        """
        df_copy = df.copy()
        
        for column in df_copy.columns:
            # Determine anonymization method
            if column_rules and column in column_rules:
                data_type = column_rules[column]
            else:
                data_type = self.detect_data_type(column, df_copy[column].head(10).tolist())
            
            print(f"Anonymizing column '{column}' as type: {data_type}")
            
            # Apply appropriate anonymization
            if data_type == 'email':
                df_copy[column] = df_copy[column].apply(self.anonymize_email)
            elif data_type == 'phone':
                df_copy[column] = df_copy[column].apply(self.anonymize_phone)
            elif data_type == 'name':
                df_copy[column] = df_copy[column].apply(self.anonymize_name)
            elif data_type == 'ssn':
                df_copy[column] = df_copy[column].apply(self.anonymize_ssn)
            elif data_type == 'address':
                df_copy[column] = df_copy[column].apply(self.anonymize_address)
            elif data_type == 'date':
                df_copy[column] = df_copy[column].apply(self.anonymize_date)
            elif data_type == 'id':
                df_copy[column] = df_copy[column].apply(self.anonymize_id)
            elif data_type == 'numeric':
                df_copy[column] = df_copy[column].apply(self.anonymize_numeric)
            elif data_type == 'skip':
                pass  # Don't anonymize this column
            else:
                df_copy[column] = df_copy[column].apply(self.anonymize_generic)
        
        return df_copy

def process_file(input_file: str, output_file: str, column_rules: Dict[str, str] = None, seed: int = None, interactive: bool = False):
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
    
    print(f"Loaded file with {len(df)} rows and {len(df.columns)} columns")
    print(f"Columns: {', '.join(df.columns)}")
    
    # Anonymize data
    anonymizer = Scrambler(seed=seed)

    # if interactive mode, get column rules from user input
    if interactive:
        column_rules = interactive_mode(df)

    df_anonymized = anonymizer.anonymize_dataframe(df, column_rules)
    
    # Save output
    if output_file.endswith(('.xlsx', '.xls')):
        df_anonymized.to_excel(output_file, index=False)
    else:
        df_anonymized.to_csv(output_file, index=False)
    
    print(f"\nAnonymized data saved to: {output_file}")

def process_clipboard(column_rules: Dict[str, str] = None, interactive: bool = False):
    """Process data from clipboard (copy-paste from Excel/Sheets)"""
    try:
        df = pd.read_clipboard()
        print(f"Loaded clipboard data with {len(df)} rows and {len(df.columns)} columns")
        
        anonymizer = Scrambler()

        # if interactive mode, get column rules from user input
        if interactive:
            column_rules = interactive_mode(df)
      
        df_anonymized = anonymizer.anonymize_dataframe(df, column_rules)
        
        # Copy back to clipboard
        df_anonymized.to_clipboard(index=False)
        print("\nAnonymized data copied back to clipboard!")
        
        # Also save to file
        output_file = f"anonymized_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df_anonymized.to_csv(output_file, index=False)
        print(f"Also saved to: {output_file}")
        
    except Exception as e:
        print(f"Error reading clipboard: {e}")
        print("Make sure you've copied data from Excel/Sheets first")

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
        print("\nColumn rule types: email, phone, name, ssn, address, date, id, numeric, skip, generic")

if __name__ == "__main__":
    main()