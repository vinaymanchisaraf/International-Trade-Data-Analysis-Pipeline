import sqlite3
import pandas as pd

class TradeDataAnalyzer:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
    
    def macro_growth_trends(self):
        """Calculate YoY growth percentages"""
        print("\n📈 MACRO GROWTH TRENDS")
        
        query = """
        SELECT 
            year,
            SUM(total_value_inr) as total_value,
            SUM(duty_paid_inr) as total_duty,
            SUM(grand_total_inr) as grand_total,
            LAG(SUM(total_value_inr)) OVER (ORDER BY year) as prev_year_value,
            LAG(SUM(duty_paid_inr)) OVER (ORDER BY year) as prev_year_duty,
            LAG(SUM(grand_total_inr)) OVER (ORDER BY year) as prev_year_grand
        FROM trade_data
        WHERE year IS NOT NULL
        GROUP BY year
        ORDER BY year
        """
        
        df = pd.read_sql_query(query, self.conn)
        
        # Calculate YoY growth
        df['value_yoy_growth'] = ((df['total_value'] - df['prev_year_value']) / df['prev_year_value']) * 100
        df['duty_yoy_growth'] = ((df['total_duty'] - df['prev_year_duty']) / df['prev_year_duty']) * 100
        df['grand_yoy_growth'] = ((df['grand_total'] - df['prev_year_grand']) / df['prev_year_grand']) * 100
        
        print(df[['year', 'total_value', 'value_yoy_growth', 'total_duty', 'duty_yoy_growth']].round(2))
        
        return df
    
    def pareto_analysis(self):
        """Pareto analysis of HSN codes"""
        print("\n📊 PARETO ANALYSIS - Top HSN Codes")
        
        # Check if hsn_description column exists
        check_query = "PRAGMA table_info(trade_data)"
        table_info = pd.read_sql_query(check_query, self.conn)
        has_hsn_description = 'hsn_description' in table_info['name'].values
        
        if has_hsn_description:
            query = """
            SELECT 
                hsn_code,
                hsn_description,
                SUM(total_value_inr) as total_value,
                COUNT(*) as transaction_count
            FROM trade_data
            WHERE hsn_code IS NOT NULL
            GROUP BY hsn_code, hsn_description
            ORDER BY total_value DESC
            """
        else:
            query = """
            SELECT 
                hsn_code,
                SUM(total_value_inr) as total_value,
                COUNT(*) as transaction_count
            FROM trade_data
            WHERE hsn_code IS NOT NULL
            GROUP BY hsn_code
            ORDER BY total_value DESC
            """
        
        df = pd.read_sql_query(query, self.conn)
        
        # Calculate percentages
        total_value = df['total_value'].sum()
        df['percentage'] = (df['total_value'] / total_value) * 100
        df['cumulative_percentage'] = df['percentage'].cumsum()
        
        # Get top 25 and group others
        top_25 = df.head(25)
        others_value = df.iloc[25:]['total_value'].sum() if len(df) > 25 else 0
        others_percentage = (others_value / total_value) * 100
        
        print(f"Total Trade Value: ₹{total_value:,.2f}")
        print(f"\nTop 25 HSN Codes contribute: {top_25['percentage'].sum():.2f}%")
        print(f"Others contribute: {others_percentage:.2f}%")
        
        print("\nTop 10 HSN Codes:")
        for idx, row in top_25.head(10).iterrows():
            if has_hsn_description:
                print(f"  {row['hsn_code']} ({row['hsn_description']}): ₹{row['total_value']:,.2f} ({row['percentage']:.2f}%)")
            else:
                print(f"  {row['hsn_code']}: ₹{row['total_value']:,.2f} ({row['percentage']:.2f}%)")
        
        return top_25, others_percentage
    
    def supplier_analysis(self):
        """Analyze supplier longevity and activity"""
        print("\n🏢 SUPPLIER ANALYSIS")
        
        # Get current year (assuming 2025 is current)
        query = """
        WITH supplier_years AS (
            SELECT 
                supplier_name,
                GROUP_CONCAT(DISTINCT year) as active_years,
                COUNT(DISTINCT year) as years_active,
                MIN(year) as first_year,
                MAX(year) as last_year,
                SUM(total_value_inr) as total_value
            FROM trade_data
            WHERE supplier_name IS NOT NULL AND supplier_name != 'None'
            GROUP BY supplier_name
        ),
        current_year_suppliers AS (
            SELECT DISTINCT supplier_name
            FROM trade_data
            WHERE year = 2025 AND supplier_name IS NOT NULL
        )
        SELECT 
            sy.*,
            CASE WHEN cy.supplier_name IS NOT NULL THEN 'Active' ELSE 'Churned' END as status_2025
        FROM supplier_years sy
        LEFT JOIN current_year_suppliers cy ON sy.supplier_name = cy.supplier_name
        ORDER BY sy.total_value DESC
        """
        
        df = pd.read_sql_query(query, self.conn)
        
        print(f"Total Suppliers: {len(df)}")
        print(f"Active in 2025: {len(df[df['status_2025'] == 'Active'])}")
        print(f"Churned: {len(df[df['status_2025'] == 'Churned'])}")
        
        print("\nTop 10 Suppliers by Value:")
        for idx, row in df.head(10).iterrows():
            print(f"  {row['supplier_name']}: ₹{row['total_value']:,.2f} ({row['status_2025']})")
        
        return df
    
    def category_analysis(self):
        """Analyze categories and sub-categories"""
        print("\n🏷️ CATEGORY ANALYSIS")
        
        query = """
        SELECT 
            category,
            sub_category,
            COUNT(*) as transaction_count,
            SUM(quantity) as total_quantity,
            SUM(total_value_inr) as total_value,
            AVG(landed_cost_per_unit) as avg_unit_cost
        FROM trade_data
        WHERE category IS NOT NULL
        GROUP BY category, sub_category
        ORDER BY total_value DESC
        """
        
        df = pd.read_sql_query(query, self.conn)
        
        print("Top Categories by Value:")
        for idx, row in df.head(10).iterrows():
            print(f"  {row['category']} - {row['sub_category']}: ₹{row['total_value']:,.2f}")
        
        return df
    
    def unit_economics_analysis(self):
        """Analyze unit economics and capacity trends"""
        print("\n📦 UNIT ECONOMICS ANALYSIS")
        
        # Model-level analysis
        query = """
        SELECT 
            model_name,
            model_number,
            capacity,
            year,
            COUNT(*) as purchase_count,
            SUM(quantity) as total_quantity,
            AVG(unit_price_inr) as avg_unit_price,
            AVG(landed_cost_per_unit) as avg_landed_cost,
            COUNT(DISTINCT supplier_name) as supplier_count
        FROM trade_data
        WHERE model_name IS NOT NULL AND model_name != 'None'
        GROUP BY model_name, model_number, capacity, year
        HAVING total_quantity > 0
        ORDER BY total_quantity DESC
        """
        
        df = pd.read_sql_query(query, self.conn)
        
        print("Top Models by Quantity:")
        for idx, row in df.head(5).iterrows():
            print(f"  {row['model_name']} {row['model_number']}: {row['total_quantity']} units")
        
        # Capacity analysis
        capacity_query = """
        SELECT 
            capacity,
            COUNT(*) as transaction_count,
            SUM(quantity) as total_quantity,
            SUM(total_value_inr) as total_value
        FROM trade_data
        WHERE capacity IS NOT NULL AND capacity != 'None'
        GROUP BY capacity
        ORDER BY total_quantity DESC
        LIMIT 10
        """
        
        capacity_df = pd.read_sql_query(capacity_query, self.conn)
        print("\nTop Capacities by Volume:")
        for idx, row in capacity_df.head(5).iterrows():
            print(f"  {row['capacity']}: {row['total_quantity']} units")
        
        return df, capacity_df
    
    def run_all_analyses(self):
        """Execute all analyses"""
        print("🔍 Running SQL Analysis...")
        
        try:
            self.macro_growth_trends()
            self.pareto_analysis()
            self.supplier_analysis()
            self.category_analysis()
            self.unit_economics_analysis()
            
            print("\n✅ All analyses completed!")
            
        except Exception as e:
            print(f"❌ Error in analysis: {e}")
            
        self.conn.close()