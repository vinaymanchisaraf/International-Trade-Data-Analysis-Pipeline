import os


os.makedirs('scripts', exist_ok=True)


data_cleaning_content = '''import pandas as pd
import numpy as np
import re
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class TradeDataParser:
    def __init__(self, file_path):
        self.file_path = file_path
        self.df = None
        self.load_data()
    
    def load_data(self):
        """Load the Excel file"""
        try:
            self.df = pd.read_excel(self.file_path)
            print(f"✅ Data loaded successfully: {self.df.shape[0]} rows, {self.df.shape[1]} columns")
            print(f"📋 Columns: {list(self.df.columns)}")
        except Exception as e:
            print(f"❌ Error loading file: {e}")
            raise
    
    def parse_goods_description(self):
        """Parse unstructured Goods Description column"""
        print("🔍 Parsing Goods Description column...")
        
        # Initialize new columns
        self.df['model_name'] = None
        self.df['model_number'] = None
        self.df['capacity'] = None
        self.df['material_type'] = None
        self.df['embedded_quantity'] = None
        self.df['unit_price_usd'] = None
        
        for idx, desc in enumerate(self.df['Goods Description']):
            if pd.isna(desc):
                continue
                
            desc_str = str(desc)
            
            # Extract Model Name & Number
            model_pattern = r'([A-Z][a-zA-Z0-9\s&]+?)\s*(?:Model|Mod\.?|No\.?|Number|Ref\.?|Type)\s*[:#]?\s*([A-Z0-9\-\.]+)'
            model_match = re.search(model_pattern, desc_str, re.IGNORECASE)
            if model_match:
                self.df.at[idx, 'model_name'] = model_match.group(1).strip()
                self.df.at[idx, 'model_number'] = model_match.group(2).strip()
            
            # Extract Capacity
            capacity_pattern = r'(\\d+(?:\\.\\d+)?\\s*(?:kg|kgs|MT|L|ml|cc|kW|HP|W))'
            cap_match = re.search(capacity_pattern, desc_str, re.IGNORECASE)
            if cap_match:
                self.df.at[idx, 'capacity'] = cap_match.group(1).strip()
            
            # Extract Material Type
            material_pattern = r'(Glass|Steel|Plastic|Wood|Metal|Aluminum|Copper|Polymer|Ceramic)'
            material_match = re.search(material_pattern, desc_str, re.IGNORECASE)
            if material_match:
                self.df.at[idx, 'material_type'] = material_match.group(1).strip()
            
            # Extract USD Price
            usd_pattern = r'USD\\s*(\\d+(?:\\.\\d+)?)'
            usd_match = re.search(usd_pattern, desc_str)
            if usd_match:
                self.df.at[idx, 'unit_price_usd'] = float(usd_match.group(1))
        
        return self.df
    
    def standardize_units(self):
        """Normalize unit column"""
        print("🔄 Standardizing units...")
        
        unit_mapping = {
            'pcs': 'pieces', 'pc': 'pieces', 'nos': 'pieces', 'no': 'pieces',
            'kgs': 'kg', 'kg.': 'kg', 'kilogram': 'kg',
            'mt': 'ton', 'mts': 'ton', 'tonne': 'ton'
        }
        
        if 'Unit' in self.df.columns:
            self.df['unit_standardized'] = (self.df['Unit']
                                          .astype(str)
                                          .str.lower()
                                          .str.strip()
                                          .replace(unit_mapping))
        return self.df
    
    def clean_dates(self):
        """Convert Date of Shipment to datetime"""
        print("📅 Cleaning date formats...")
        
        date_column = 'Date of Shipment'
        if date_column in self.df.columns:
            self.df['shipment_date'] = pd.to_datetime(self.df[date_column], 
                                                    errors='coerce',
                                                    dayfirst=True)
            
            self.df['year'] = self.df['shipment_date'].dt.year
            self.df['month'] = self.df['shipment_date'].dt.month
        
        return self.df
    
    def clean_numeric_columns(self):
        """Clean numeric columns"""
        numeric_columns = ['Quantity', 'Unit Price (INR)', 'Total Value (INR)', 'Duty Paid (INR)']
        
        for col in numeric_columns:
            if col in self.df.columns:
                self.df[col] = (pd.to_numeric(self.df[col], errors='coerce')
                              .fillna(0))
        
        return self.df
    
    def clean_supplier_data(self):
        """Extract supplier name from address field"""
        print("🏢 Cleaning supplier data...")
        
        if 'Supplier Name and Address' in self.df.columns:
            self.df['supplier_name'] = self.df['Supplier Name and Address'].str.split('\\\\n').str[0]
        
        return self.df
    
    def run_full_cleaning(self):
        """Execute all cleaning steps"""
        print("🚀 Starting full data cleaning pipeline...")
        
        self.clean_numeric_columns()
        self.parse_goods_description()
        self.standardize_units()
        self.clean_dates()
        self.clean_supplier_data()
        
        print("✅ Data cleaning completed!")
        print(f"📊 Final dataset: {self.df.shape[0]} rows, {self.df.shape[1]} columns")
        
        return self.df
    
    def save_cleaned_data(self, output_path):
        """Save cleaned data to CSV"""
        self.df.to_csv(output_path, index=False)
        print(f"💾 Cleaned data saved to: {output_path}")
'''


feature_engineering_content = '''import pandas as pd
import numpy as np

class FeatureEngineer:
    def __init__(self, df):
        self.df = df
        self.hsn_mapping = self.create_hsn_mapping()
    
    def create_hsn_mapping(self):
        """Create HSN code to category mapping"""
        return {
            '70': 'Glass',
            '39': 'Plastic',
            '73': 'Steel',
            '85': 'Electronics',
            '84': 'Machinery',
            '44': 'Wood',
            '94': 'Furniture',
            '38': 'Chemicals',
            '48': 'Paper',
            '72': 'Iron & Steel'
        }
    
    def calculate_landed_cost(self):
        """Calculate Grand Total = Total Value + Duty Paid"""
        if 'Total Value (INR)' in self.df.columns and 'Duty Paid (INR)' in self.df.columns:
            self.df['grand_total_inr'] = self.df['Total Value (INR)'] + self.df['Duty Paid (INR)']
            print(f"💰 Landed cost calculated: ₹{self.df['grand_total_inr'].sum():,.2f}")
        return self.df
    
    def categorize_hsn(self):
        """Categorize based on HSN Code"""
        def get_category(hsn_code):
            if pd.isna(hsn_code):
                return 'Unknown'
            hsn_prefix = str(hsn_code)[:2]
            return self.hsn_mapping.get(hsn_prefix, 'Other')
        
        self.df['category'] = self.df['HSN Code'].apply(get_category)
        print(f"🏷️  Categories created: {self.df['category'].nunique()} categories")
        return self.df
    
    def create_subcategories(self):
        """Create sub-categories"""
        def get_subcategory(row):
            category = row['category']
            desc = str(row['Goods Description']).lower()
            
            if category == 'Glass':
                if 'borosilicate' in desc:
                    return 'Borosilicate'
                elif 'opal' in desc:
                    return 'Opalware'
                else:
                    return 'Other Glass'
            
            elif category == 'Plastic':
                if 'polymer' in desc:
                    return 'Polymer'
                elif 'polycarbonate' in desc:
                    return 'Polycarbonate'
                else:
                    return 'Other Plastic'
            
            elif category == 'Steel':
                if 'stainless' in desc:
                    return 'Stainless Steel'
                else:
                    return 'Other Steel'
            
            else:
                return 'General'
        
        self.df['sub_category'] = self.df.apply(get_subcategory, axis=1)
        print(f"🔍 Sub-categories created: {self.df['sub_category'].nunique()} sub-categories")
        return self.df
    
    def calculate_unit_economics(self):
        """Calculate unit economics"""
        if 'Quantity' in self.df.columns and 'grand_total_inr' in self.df.columns:
            self.df['landed_cost_per_unit'] = self.df['grand_total_inr'] / self.df['Quantity']
            self.df['landed_cost_per_unit'] = self.df['landed_cost_per_unit'].replace([np.inf, -np.inf], 0)
        
        return self.df
    
    def run_feature_engineering(self):
        """Execute all feature engineering steps"""
        print("🔧 Running feature engineering...")
        
        self.calculate_landed_cost()
        self.categorize_hsn()
        self.create_subcategories()
        self.calculate_unit_economics()
        
        print("✅ Feature engineering completed!")
        return self.df
'''


database_content = '''import sqlite3
import pandas as pd

class DatabaseManager:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = None
    
    def create_connection(self):
        """Create database connection"""
        self.conn = sqlite3.connect(self.db_path)
        return self.conn
    
    def create_tables(self):
        """Create necessary tables"""
        self.create_connection()
        
        create_table_query = """
        CREATE TABLE IF NOT EXISTS trade_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            shipment_date DATE,
            hsn_code TEXT,
            goods_description TEXT,
            quantity REAL,
            unit_standardized TEXT,
            unit_price_inr REAL,
            total_value_inr REAL,
            duty_paid_inr REAL,
            grand_total_inr REAL,
            model_name TEXT,
            model_number TEXT,
            capacity TEXT,
            material_type TEXT,
            category TEXT,
            sub_category TEXT,
            landed_cost_per_unit REAL,
            year INTEGER,
            month INTEGER,
            supplier_name TEXT,
            hsn_description TEXT
        )
        """
        
        self.conn.execute(create_table_query)
        self.conn.commit()
        print("✅ Database tables created successfully!")
    
    def insert_data(self, df):
        """Insert DataFrame into database"""
        # Map DataFrame columns to database columns
        column_mapping = {
            'shipment_date': 'shipment_date',
            'HSN Code': 'hsn_code',
            'Goods Description': 'goods_description',
            'Quantity': 'quantity',
            'unit_standardized': 'unit_standardized',
            'Unit Price (INR)': 'unit_price_inr',
            'Total Value (INR)': 'total_value_inr',
            'Duty Paid (INR)': 'duty_paid_inr',
            'grand_total_inr': 'grand_total_inr',
            'model_name': 'model_name',
            'model_number': 'model_number',
            'capacity': 'capacity',
            'material_type': 'material_type',
            'category': 'category',
            'sub_category': 'sub_category',
            'landed_cost_per_unit': 'landed_cost_per_unit',
            'year': 'year',
            'month': 'month',
            'supplier_name': 'supplier_name',
            'HSN Description': 'hsn_description'
        }
        
        # Select and rename columns
        available_columns = [col for col in column_mapping.keys() if col in df.columns]
        db_df = df[available_columns].rename(columns=column_mapping)
        
        # Insert into database
        db_df.to_sql('trade_data', self.conn, if_exists='replace', index=False)
        print(f"✅ Data inserted into database successfully! {len(db_df)} records")
        
        self.conn.close()
'''

# sql_analysis.py content
sql_analysis_content = '''import sqlite3
import pandas as pd

class TradeDataAnalyzer:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
    
    def macro_growth_trends(self):
        """Calculate YoY growth percentages"""
        print("\\\\n📈 MACRO GROWTH TRENDS")
        
        query = """
        SELECT 
            year,
            SUM(total_value_inr) as total_value,
            SUM(duty_paid_inr) as total_duty,
            SUM(grand_total_inr) as grand_total
        FROM trade_data
        WHERE year IS NOT NULL
        GROUP BY year
        ORDER BY year
        """
        
        df = pd.read_sql_query(query, self.conn)
        print(df)
        return df
    
    def pareto_analysis(self):
        """Pareto analysis of HSN codes"""
        print("\\\\n📊 PARETO ANALYSIS - Top HSN Codes")
        
        query = """
        SELECT 
            hsn_code,
            hsn_description,
            SUM(total_value_inr) as total_value
        FROM trade_data
        WHERE hsn_code IS NOT NULL
        GROUP BY hsn_code, hsn_description
        ORDER BY total_value DESC
        LIMIT 10
        """
        
        df = pd.read_sql_query(query, self.conn)
        print(df)
        return df
    
    def supplier_analysis(self):
        """Analyze supplier activity"""
        print("\\\\n🏢 SUPPLIER ANALYSIS")
        
        query = """
        SELECT 
            supplier_name,
            COUNT(*) as transaction_count,
            SUM(total_value_inr) as total_value
        FROM trade_data
        WHERE supplier_name IS NOT NULL
        GROUP BY supplier_name
        ORDER BY total_value DESC
        LIMIT 10
        """
        
        df = pd.read_sql_query(query, self.conn)
        print(df)
        return df
    
    def run_all_analyses(self):
        """Execute all analyses"""
        print("🔍 Running SQL Analysis...")
        
        self.macro_growth_trends()
        self.pareto_analysis()
        self.supplier_analysis()
        
        print("\\\\n✅ All analyses completed!")
        
        self.conn.close()
'''

# Write all files
files = {
    'data_cleaning.py': data_cleaning_content,
    'feature_engineering.py': feature_engineering_content,
    'database.py': database_content,
    'sql_analysis.py': sql_analysis_content
}

for filename, content in files.items():
    filepath = os.path.join('scripts', filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Created {filepath}")

print("\\\\n🎉 All script files created successfully!")
print("You can now run: python main.py")