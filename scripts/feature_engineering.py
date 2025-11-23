import pandas as pd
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
            '72': 'Iron & Steel',
            '40': 'Rubber',
            '76': 'Aluminum',
            '83': 'Metal Products',
            '90': 'Instruments',
            '29': 'Organic Chemicals'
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
            hsn_str = str(hsn_code)
            hsn_prefix = hsn_str[:2]
            return self.hsn_mapping.get(hsn_prefix, 'Other')
        
        self.df['category'] = self.df['HSN Code'].apply(get_category)
        print(f"🏷️  Categories created: {self.df['category'].nunique()} categories")
        return self.df
    
    def create_subcategories(self):
        """Create sub-categories based on HSN Description and Goods Description"""
        
        def get_subcategory(row):
            category = row['category']
            desc = str(row['Goods Description']).lower()
            hsn_desc = str(row.get('HSN Description', '')).lower()
            
            if category == 'Glass':
                if 'borosilicate' in desc or 'borosilicate' in hsn_desc:
                    return 'Borosilicate'
                elif 'opal' in desc or 'opalware' in desc:
                    return 'Opalware'
                elif 'sheet' in desc or 'plate' in desc:
                    return 'Sheet Glass'
                elif 'tube' in desc or 'tubular' in desc:
                    return 'Tubular Glass'
                else:
                    return 'Other Glass'
            
            elif category == 'Plastic':
                if 'polymer' in desc or 'polymer' in hsn_desc:
                    return 'Polymer'
                elif 'polycarbonate' in desc:
                    return 'Polycarbonate'
                elif 'polyethylene' in desc or 'pe' in desc:
                    return 'Polyethylene'
                elif 'polypropylene' in desc or 'pp' in desc:
                    return 'Polypropylene'
                else:
                    return 'Other Plastic'
            
            elif category == 'Steel':
                if 'stainless' in desc:
                    return 'Stainless Steel'
                elif 'alloy' in desc:
                    return 'Alloy Steel'
                elif 'carbon' in desc:
                    return 'Carbon Steel'
                else:
                    return 'Other Steel'
            
            elif category == 'Electronics':
                if 'circuit' in desc or 'pcb' in desc:
                    return 'Circuit Boards'
                elif 'transformer' in desc:
                    return 'Transformers'
                elif 'motor' in desc or 'generator' in desc:
                    return 'Motors & Generators'
                else:
                    return 'Other Electronics'
            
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
            
           
            self.df['duty_percentage'] = (self.df['Duty Paid (INR)'] / self.df['Total Value (INR)']) * 100
            self.df['duty_percentage'] = self.df['duty_percentage'].replace([np.inf, -np.inf], 0).fillna(0)
            
            print("📈 Unit economics calculated")
        
        return self.df
    
    def flag_anomalies(self):
        """Flag transactions with exceptional duty structures"""
        
        duty_threshold = self.df['duty_percentage'].quantile(0.95)
        self.df['high_duty_anomaly'] = self.df['duty_percentage'] > duty_threshold
        
       
        unit_price_threshold = self.df['Unit Price (INR)'].quantile(0.99)
        self.df['unit_price_anomaly'] = self.df['Unit Price (INR)'] > unit_price_threshold
        
        print(f"🚨 Anomalies flagged: {self.df['high_duty_anomaly'].sum()} high duty, {self.df['unit_price_anomaly'].sum()} unit price")
        
        return self.df
    
    def run_feature_engineering(self):
        """Execute all feature engineering steps"""
        print("🔧 Running feature engineering...")
        
        self.calculate_landed_cost()
        self.categorize_hsn()
        self.create_subcategories()
        self.calculate_unit_economics()
        self.flag_anomalies()
        
        print("✅ Feature engineering completed!")
        return self.df