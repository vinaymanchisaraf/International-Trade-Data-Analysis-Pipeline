import sqlite3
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
            duty_percentage REAL,
            high_duty_anomaly BOOLEAN,
            unit_price_anomaly BOOLEAN,
            year INTEGER,
            month INTEGER,
            supplier_name TEXT
        )
        """
        
        self.conn.execute(create_table_query)
        self.conn.commit()
        print("✅ Database tables created successfully!")
    
    def insert_data(self, df):
        """Insert DataFrame into database"""
        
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
            'duty_percentage': 'duty_percentage',
            'high_duty_anomaly': 'high_duty_anomaly',
            'unit_price_anomaly': 'unit_price_anomaly',
            'year': 'year',
            'month': 'month',
            'supplier_name': 'supplier_name'
        }
        
        
        available_columns = [col for col in column_mapping.keys() if col in df.columns]
        db_df = df[available_columns].rename(columns=column_mapping)
        
        
        db_df.to_sql('trade_data', self.conn, if_exists='replace', index=False)
        print(f"✅ Data inserted into database successfully! {len(db_df)} records")
        
        self.conn.close()