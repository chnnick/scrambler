# Scrambler - CSV/Excel Anonymization Tool

A Python tool for anonymizing sensitive data in CSV and Excel files while preserving data structure and relationships. Perfect for creating test datasets, protecting privacy, and preparing data for sharing.

## Features

- 🔒 **Smart Data Detection**: Automatically identifies email, phone, name, SSN, address, date, ID, and numeric data
- 🎯 **Consistent Mapping**: Same input always produces same output (with seed)
- 📊 **Multiple Formats**: Supports CSV and Excel files
- 📋 **Clipboard Support**: Process data directly from Excel/Google Sheets
- ⚙️ **Custom Rules**: Override automatic detection with JSON configuration
- 🔄 **Reproducible**: Use seeds for consistent anonymization results
- 🔓 **Unscrambling**: Reverse scrambling operations using stored mappings (perfect for AI analysis workflows)

## Installation

### Requirements
- Python 3.6+

### Install Dependencies
Will install the `pandas`, `faker`, `openpyxl`, `colorama` python libraries
```bash
pip install -r requirements.txt
```

### Docker (optional)
No Python needed on your machine. Install [Docker](https://docs.docker.com/get-docker/), then from the project root:

```bash
# Build the image once
make docker-build

# Run the CLI (any args you’d pass to python main.py)
make docker-cli ARGS="test_data/test_data.csv -s 42 -m -o out.csv"
make docker-cli ARGS="--help"
```

Or with `docker` directly: `docker build -t scrambler .` then `docker run --rm -v "$PWD":/app scrambler <your-args>`. The `-v "$PWD":/app` mounts your current directory so the container can read/write files in the project.

## Quick Start

### Basic Usage
```bash
# Anonymize a CSV file
python main.py data.csv

# Anonymize an Excel file  
python main.py data.xlsx

# Specify output file
python main.py data.csv -o anonymized_output.csv
```

**Important:** Your input files should have column headers in row 1 (no empty rows above the headers). The program expects the first row to contain the column names.

### Clipboard Processing
```bash
# Copy data from Excel/Sheets, then run:
python main.py --clipboard
```

### Interactive Processing
```bash
# Interactive mode - manually choose anonymization for each column
python main.py data.csv -i
python main.py data.xlsx -i
python main.py --clipboard -i
```

## Advanced Usage

### Reproducible Results & Unscrambling
```bash
# Use seed for consistent anonymization
python main.py data.csv -s 12345

# Store mappings for unscrambling (requires seed)
python main.py data.csv -s 12345 -m
# This creates: anonymized_data.csv and anonymized_data_mappings.json

# Unscramble a file using stored mappings
python main.py scrambled_data.csv -u mappings.json -o original_data.csv
```

**Unscrambling Workflow for AI Analysis:**
1. Scramble your data with a seed and save mappings:
   ```bash
   python main.py sensitive_data.csv -s 42 -m -o scrambled_data.csv
   ```
2. Send the scrambled data to an AI for analysis
3. Unscramble the AI's analysis results:
   ```bash
   python main.py ai_analysis_results.csv -u scrambled_data_mappings.json -o final_analysis.csv
   ```

### Custom Anonymization Rules
Create a JSON file (`rules.json`) to specify how each column should be anonymized:

```json
{
  "email_address": "email",
  "phone_number": "phone",
  "customer_name": "name", 
  "ssn": "ssn",
  "address": "address",
  "birth_date": "date",
  "user_id": "id",
  "salary": "float",
  "internal_notes": "skip"
}
```

Then use it:
```bash
python main.py data.csv -r rules.json
```

## Supported Data Types

| Type | Description | Example Output |
|------|-------------|----------------|
| `email` | Email addresses | `john.doe@example.com` → `sarah.wilson@fake.com` |
| `phone` | Phone numbers | `(555) 123-4567` → `(555) 987-6543` |
| `name` | Names (consistent mapping) | `John Smith` → `Sarah Wilson` |
| `ssn` | Social Security Numbers | `123-45-6789` → `987-65-4321` |
| `address` | Addresses | `123 Main St` → `456 Oak Ave` |
| `date` | Dates (±30 day offset) | `2023-01-15` → `2023-02-10` |
| `id` | IDs (randomized) | `user123` → `random7digit` |
| `integer` | Integers (digit randomization) | `1234` → `5678` |
| `decimal` | Floats (±10% noise) | `1000.50` → `1050.25` |
| `skip` | Don't anonymize | Original value preserved |
| `generic` | Hash the data | `any text` → `a1b2c3d4e5f6` |

## Command Line Options

```bash
python main.py [input_file] [options]

Options:
  -o, --output FILE     Output file (default: anonymized_<input>)
  -c, --clipboard       Process clipboard data
  -s, --seed INT        Random seed for reproducible results
  -r, --rules FILE      JSON file with column anonymization rules
  -i, --interactive     Manually process each column for anonymization
  -m, --mappings        Store mappings for unscrambling (use with -s/--seed)
  -u, --unscramble FILE Unscramble a file using mappings JSON file
  -h, --help            Show help message
```

## Usage Examples

### Example 1: Basic File Anonymization
```bash
# Input: customer_data.csv
# Output: anonymized_customer_data.csv
python main.py customer_data.csv
```

### Example 2: Excel with Custom Output
```bash
python main.py sales_data.xlsx -o anonymized_sales.xlsx
```

### Example 3: Clipboard Processing
1. Copy data from Excel/Google Sheets
2. Run: `python main.py --clipboard`
3. Anonymized data is copied back to clipboard
4. File is also saved as `anonymized_data_YYYYMMDD_HHMMSS.csv`

### Example 4: Interactive Usage
Interactive mode lets you manually choose how to anonymize each column:

```bash
# Using clipboard input:
python main.py --clipboard -i

# Using file input:
python main.py customer_data.csv -i
python main.py customer_data.xlsx -i
```

In interactive mode, the program will:
1. Show you each column and its detected data type
2. Ask if you want to change the anonymization method
3. Let you choose from available anonymization types
4. Apply your choices and process the file

### Example 5: Custom Rules
Create `custom_rules.json`:
```json
{
  "customer_email": "email",
  "phone": "phone",
  "full_name": "name",
  "salary": "numeric",
  "employee_id": "skip"
}
```

Run with custom rules:
```bash
python main.py employee_data.csv -r custom_rules.json -o safe_employee_data.csv
```

### Example 6: Scrambling with Mappings for Unscrambling
```bash
# Scramble data and save mappings
python main.py sensitive_data.csv -s 42 -m -o scrambled.csv
# Creates: scrambled.csv and scrambled_mappings.json

# Later, unscramble analysis results
python main.py ai_analysis.csv -u scrambled_mappings.json -o final_results.csv
```

## How It Works

1. **Data Type Detection**: The script analyzes column names and sample data to automatically detect data types
2. **Anonymization**: Applies appropriate anonymization based on detected or specified type
3. **Consistency**: Uses mapping cache to ensure same input always produces same output
4. **Preservation**: Maintains data structure and statistical properties where possible

## Privacy Features

- **Deterministic Hashing**: IDs and generic data use SHA-256 hashing
- **Realistic Fake Data**: Uses Faker library for believable replacements
- **Consistent Mapping**: Same real name always maps to same fake name
- **Statistical Preservation**: Numeric data gets noise instead of complete replacement
- **Date Relationships**: Preserves relative timing with random offsets

## Troubleshooting

### Common Issues

**"Unsupported file type"**
- Ensure file has `.csv`, `.xlsx`, or `.xls` extension
- Check file is not corrupted

**"Error reading clipboard"**
- Make sure you've copied data from Excel/Sheets first
- Try copying a smaller dataset

**Missing dependencies**
```bash
pip install pandas faker openpyxl
```

### Performance Tips

- For large files (>100k rows), consider processing in chunks
- Use `skip` type for columns that don't need anonymization
- Set a seed for reproducible results during testing

## Try it out

```bash
python main.py test_data/test_data.csv -i
```

