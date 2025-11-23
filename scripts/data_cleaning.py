import pandas as pd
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
    
    def map_column_names(self):
        """Map actual column names to standardized names"""
        column_mapping = {
            'DATE': 'Date of Shipment',
            'HS CODE': 'HSN Code', 
            'GOODS DESCRIPTION': 'Goods Description',
            'QUANTITY': 'Quantity',
            'UNIT': 'Unit',
            'UNIT PRICE_INR': 'Unit Price (INR)',
            'TOTAL VALUE_INR': 'Total Value (INR)',
            'DUTY PAID_INR': 'Duty Paid (INR)',
            'UNIT PRICE_USD': 'Unit Price (USD)',
            'TOTAL VALUE_USD': 'Total Value (USD)',
            'IEC': 'IEC Code',
            'PORT CODE': 'Port Code',
            'Master category': 'Master Category',
            'Qty': 'Quantity_Alt',
            'Price': 'Price_Alt'
        }
        
        
        for old_name, new_name in column_mapping.items():
            if old_name in self.df.columns:
                self.df.rename(columns={old_name: new_name}, inplace=True)
        
        print("✅ Column names mapped successfully")
        return self.df
    
    def enhance_existing_columns(self):
        """Use existing parsed columns and enhance them"""
        print("🔍 Enhancing existing parsed columns...")
        
       
        if 'Model Name' in self.df.columns:
            self.df['model_name'] = self.df['Model Name']
        if 'Model Number' in self.df.columns:
            self.df['model_number'] = self.df['Model Number']
        if 'Capacity' in self.df.columns:
            self.df['capacity'] = self.df['Capacity']
        
       
        if 'Goods Description' in self.df.columns and 'material_type' not in self.df.columns:
            self.df['material_type'] = None
            material_pattern = r'(Glass|Steel|Stainless Steel|Plastic|Wood|Metal|Aluminum|Copper|Polymer|Ceramic|Borosilicate|Rubber)'
            
            for idx, desc in enumerate(self.df['Goods Description']):
                if pd.isna(desc):
                    continue
                desc_str = str(desc)
                material_match = re.search(material_pattern, desc_str, re.IGNORECASE)
                if material_match:
                    self.df.at[idx, 'material_type'] = material_match.group(1).strip()
        
        
        if 'Unit Price (USD)' in self.df.columns:
            self.df['unit_price_usd'] = self.df['Unit Price (USD)']
        
        return self.df
    
    def standardize_units(self):
        """Normalize unit column"""
        print("🔄 Standardizing units...")
        
        unit_mapping = {
            'pcs': 'pieces', 'pc': 'pieces', 'nos': 'pieces', 'no': 'pieces', 'number': 'pieces',
            'kgs': 'kg', 'kg.': 'kg', 'kilogram': 'kg', 'kilograms': 'kg',
            'mt': 'ton', 'mts': 'ton', 'tonne': 'ton', 'tons': 'ton',
            'litre': 'liter', 'litres': 'liter', 'ltr': 'liter', 'l': 'liter'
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
        
        if 'Date of Shipment' in self.df.columns:
            self.df['shipment_date'] = pd.to_datetime(self.df['Date of Shipment'], 
                                                    errors='coerce',
                                                    dayfirst=True)
            
            self.df['year'] = self.df['shipment_date'].dt.year
            self.df['month'] = self.df['shipment_date'].dt.month
            self.df['quarter'] = self.df['shipment_date'].dt.quarter
        
        return self.df
    
    def clean_numeric_columns(self):
        """Clean numeric columns"""
        print("🔢 Cleaning numeric columns...")
        
        numeric_columns = ['Quantity', 'Unit Price (INR)', 'Total Value (INR)', 'Duty Paid (INR)', 'Unit Price (USD)', 'Total Value (USD)']
        
        for col in numeric_columns:
            if col in self.df.columns:
                self.df[col] = (pd.to_numeric(self.df[col], errors='coerce')
                              .fillna(0))
        
        return self.df
    
    def clean_supplier_data(self):
        """Extract supplier information"""
        print("🏢 Cleaning supplier data...")
        
        
        if 'IEC Code' in self.df.columns:
            self.df['supplier_name'] = 'IEC_' + self.df['IEC Code'].astype(str)
        
        return self.df
    
    def run_full_cleaning(self):
        """Execute all cleaning steps"""
        print("🚀 Starting full data cleaning pipeline...")
        
        self.map_column_names()
        self.clean_numeric_columns()
        self.enhance_existing_columns()
        self.standardize_units()
        self.clean_dates()
        self.clean_supplier_data()
        
        print("✅ Data cleaning completed!")
        print(f"📊 Final dataset: {self.df.shape[0]} rows, {self.df.shape[1]} columns")
        
        
        parsed_columns = ['model_name', 'model_number', 'capacity', 'material_type', 'unit_price_usd']
        available_parsed = [col for col in parsed_columns if col in self.df.columns]
        
        if available_parsed:
            print(f"📋 Parsed columns available: {available_parsed}")
            sample_data = self.df[available_parsed].head(3)
            print("\nSample parsed data:")
            print(sample_data)
        
        return self.df
    
    def save_cleaned_data(self, output_path):
        """Save cleaned data to CSV"""
        self.df.to_csv(output_path, index=False)
        print(f"💾 Cleaned data saved to: {output_path}")