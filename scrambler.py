#!/usr/bin/env python3
"""
Core anonymization logic for the Scrambler tool
"""

import pandas as pd
import hashlib
import random
from datetime import datetime, timedelta
from faker import Faker
import re
from typing import Dict, Any, List
from colorama import Fore, Back, Style, init

# Initialize colorama for cross-platform color support
init(autoreset=True)


class Scrambler:
    def __init__(self, seed=None):
        """Initialize anonymizer with optional seed for reproducible results"""
        if seed:
            Faker.seed(seed)
            random.seed(seed)
        self.fake = Faker()
        self.mapping_cache = {}
        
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
            # Check if it's a single word (firstname or lastname field)
            name_parts = str(name).strip().split()
            if len(name_parts) == 1:
                # Single word - generate appropriate fake name component
                # Use first_name() for single words
                self.mapping_cache[name] = self.fake.first_name()
            else:
                # Multiple words - generate full name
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
    
    def anonymize_float(self, value: float) -> float:
        """Anonymize float values by adding noise"""
        if pd.isna(value):
            return value
        try:
            num_value = float(value)
            # Add ±10% noise
            noise = random.uniform(-0.1, 0.1) * num_value
            return round(num_value + noise, 2)
        except:
            return self.hash_value(str(value))
    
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
        
        return int(''.join(result_digits))
    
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
