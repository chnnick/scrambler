"""
Core anonymization logic for the Scrambler tool
"""

import os
import pandas as pd
import hashlib
import random
from datetime import datetime, timedelta
from faker import Faker
import re
from typing import Dict, Any, List, Optional
from colorama import Fore, Back, Style, init
import json

# Initialize colorama for cross-platform color support
init(autoreset=True)

class Scrambler:
    def __init__(self, seed=None, store_mappings=False):
        """
        Initialize anonymizer with optional seed for reproducible results
        
        Args:
            seed: Random seed for reproducible scrambling
            store_mappings: If True, store reverse mappings for unscrambling
        """
        if seed:
            Faker.seed(seed)
            random.seed(seed)
        self.fake = Faker()
        self.mapping_cache = {}
        self.store_mappings = store_mappings
        self.reverse_mappings = {}  # Stores scrambled -> original mappings
        self.date_offsets = {}  # Stores date offsets for reversal
        self.float_noise = {}  # Stores float noise for reversal
        
    def detect_data_type(self, column_name: str, sample_values: List[Any]) -> str:
        """Attempt to detect the type of data in a column based on name and values"""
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
        elif any(term in column_lower for term in ['id', 'identifier', 'key', 'nuid']):
            return 'id'
        elif any(term in column_lower for term in ['age', 'integer', 'int']):
            return 'integer'
        elif any(term in column_lower for term in ['salary', 'income', 'wage', 'amount', 'price']):
            return 'float'
        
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
        scrambled = self.fake.email()
        if self.store_mappings:
            self.reverse_mappings[scrambled] = email
        return scrambled
    
    def anonymize_phone(self, phone: str) -> str:
        """Anonymize phone numbers"""
        if pd.isna(phone):
            return phone
        scrambled = self.fake.phone_number()
        if self.store_mappings:
            self.reverse_mappings[scrambled] = phone
        return scrambled
    
    def anonymize_name(self, name: str) -> str:
        """Anonymize names with consistent mapping"""
        if pd.isna(name):
            return name
        if name not in self.mapping_cache:
            # Check if it's a single word (firstname or lastname field)
            name_parts = str(name).strip().split()
            if len(name_parts) == 1:
                # Single word - generate appropriate fake name component
                # Use first_name() for single words
                self.mapping_cache[name] = self.fake.first_name()
            else:
                # Multiple words - generate full name
                self.mapping_cache[name] = self.fake.name()
        scrambled = self.mapping_cache[name]
        if self.store_mappings:
            self.reverse_mappings[scrambled] = name
        return scrambled
    
    def anonymize_ssn(self, ssn: str) -> str:
        """Anonymize SSN"""
        if pd.isna(ssn):
            return ssn
        scrambled = self.fake.ssn()
        if self.store_mappings:
            self.reverse_mappings[scrambled] = ssn
        return scrambled
    
    def anonymize_address(self, address: str) -> str:
        """Anonymize addresses"""
        if pd.isna(address):
            return address
        scrambled = self.fake.address().replace('\n', ', ')
        if self.store_mappings:
            self.reverse_mappings[scrambled] = address
        return scrambled
    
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
                scrambled = new_date.strftime('%Y-%m-%d')
            elif isinstance(date, (datetime, pd.Timestamp)):
                scrambled_date = date + timedelta(days=offset)
                scrambled = scrambled_date.strftime('%Y-%m-%d') if hasattr(scrambled_date, 'strftime') else str(scrambled_date)
            else:
                scrambled_date = date + timedelta(days=offset)
                scrambled = str(scrambled_date)
            
            if self.store_mappings:
                # Store offset for reversal - use scrambled date as key
                scrambled_key = str(scrambled)
                original_key = str(date) if isinstance(date, str) else date.isoformat() if hasattr(date, 'isoformat') else str(date)
                self.date_offsets[scrambled_key] = {'original': original_key, 'offset': -offset}
            
            return scrambled
        except:
            hashed = self.hash_value(str(date))
            if self.store_mappings:
                self.reverse_mappings[hashed] = str(date)
            return hashed
    
    def anonymize_id(self, id_value: Any) -> str:
        """Anonymize IDs with consistent hashing"""
        if pd.isna(id_value):
            return id_value
        scrambled = str(self.fake.random_int(min=1000000, max=9999999))
        if self.store_mappings:
            self.reverse_mappings[scrambled] = str(id_value)
        return scrambled
    
    def anonymize_float(self, value: float) -> float:
        """Anonymize float values by adding noise"""
        if pd.isna(value):
            return value
        try:
            num_value = float(value)
            # Add ±10% noise
            noise = random.uniform(-0.1, 0.1) * num_value
            scrambled = round(num_value + noise, 2)
            if self.store_mappings:
                # Store using scrambled value as string key
                scrambled_key = str(scrambled)
                self.float_noise[scrambled_key] = {'original': num_value, 'noise': -noise}
            return scrambled
        except:
            hashed = self.hash_value(str(value))
            if self.store_mappings:
                self.reverse_mappings[hashed] = str(value)
            return hashed
    
    def anonymize_integer(self, value: int) -> int:
        """Anonymize integer values by randomizing each digit consistently"""
        if pd.isna(value):
            return value
        
        # Convert to string to work with individual digits
        value_str = str(value)
        result_digits = []
        
        for digit in value_str:
            if digit.isdigit():
                # Use consistent mapping for each digit
                if digit not in self.mapping_cache:
                    # Generate a random digit (0-9) for this input digit
                    self.mapping_cache[digit] = str(self.fake.random_int(min=0, max=9))
                result_digits.append(self.mapping_cache[digit])
            else:
                # Keep non-digit characters as-is (like decimal points, signs)
                result_digits.append(digit)
        
        scrambled = int(''.join(result_digits))
        if self.store_mappings:
            # Store digit mapping for reversal
            self.reverse_mappings[str(scrambled)] = str(value)
        return scrambled
    
    def hash_value(self, value: str) -> str:
        """Create a deterministic hash of a value"""
        return hashlib.sha256(value.encode()).hexdigest()
    
    def anonymize_generic(self, value: Any) -> str:
        """Generic anonymization using hashing"""
        if pd.isna(value):
            return value
        hashed = self.hash_value(str(value))[:16]
        if self.store_mappings:
            self.reverse_mappings[hashed] = str(value)
        return hashed
    
    def anonymize_dataframe(self, df: pd.DataFrame, column_rules: Dict[str, str] = None) -> pd.DataFrame:
        """
        Anonymize entire dataframe
        
        Args:
            df: Input dataframe
            column_rules: Optional dict mapping column names to anonymization types
        """
        df_copy = df.copy()
        
        # Store column types for unscrambling
        if self.store_mappings:
            self.reverse_mappings['_column_types'] = {}
        
        for column in df_copy.columns:
            # Determine anonymization method
            if column_rules and column in column_rules:
                data_type = column_rules[column]
            else:
                data_type = self.detect_data_type(column, df_copy[column].head(10).tolist())
            
            if self.store_mappings:
                self.reverse_mappings['_column_types'][column] = data_type
            
            print(f"{Fore.CYAN}→{Style.RESET_ALL} Anonymizing column {Fore.YELLOW}'{column}'{Style.RESET_ALL} as type: {Fore.GREEN}{data_type}{Style.RESET_ALL}")
            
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
            elif data_type == 'integer':
                df_copy[column] = df_copy[column].apply(self.anonymize_integer)
            elif data_type == 'float':
                df_copy[column] = df_copy[column].apply(self.anonymize_float)
            elif data_type == 'skip':
                pass  # Don't anonymize this column
            else:
                df_copy[column] = df_copy[column].apply(self.anonymize_generic)
        
        return df_copy
    
    def get_mappings(self) -> Dict[str, Any]:
        """Get all mappings for saving"""
        return {
            'reverse_mappings': self.reverse_mappings,
            'date_offsets': self.date_offsets,
            'float_noise': self.float_noise,
            'digit_mappings': {k: v for k, v in self.mapping_cache.items() if k.isdigit()}
        }
    
    def get_serializable_mappings(self) -> Dict[str, Any]:
        """Return mappings as JSON-serializable dict (for saving or in-memory use)."""
        mappings = self.get_mappings()
        out = {}
        for key, value in mappings.items():
            if key == 'date_offsets':
                out[key] = {str(k): v for k, v in value.items()}
            elif key == 'float_noise':
                out[key] = {str(k): v for k, v in value.items()}
            else:
                out[key] = {str(k): str(v) for k, v in value.items()} if isinstance(value, dict) else value
        return out

    def save_mappings(self, filepath: str):
        """Save mappings to JSON file"""
        dirpath = os.path.dirname(filepath)
        if dirpath:
            os.makedirs(dirpath, exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(self.get_serializable_mappings(), f, indent=2)
        print(f"{Fore.GREEN}✓{Style.RESET_ALL} Mappings saved to: {Fore.YELLOW}{filepath}{Style.RESET_ALL}")