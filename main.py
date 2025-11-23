        print("\n✅ Pipeline completed successfully!")
        print(f"📊 Total records processed: {len(engineered_df)}")
        
        
        print(f"📅 Date range: {engineered_df['shipment_date'].min()} to {engineered_df['shipment_date'].max()}")
        print(f"🏷️  Categories: {engineered_df['category'].nunique()} unique categories")
        print(f"💰 Total Trade Value: ₹{engineered_df['Total Value (INR)'].sum():,.2f}")
        
        
        if 'supplier_name' in engineered_df.columns:
            print(f"🏢 Total Suppliers: {engineered_df['supplier_name'].nunique()}")
        elif 'Supplier Name and Address' in engineered_df.columns:
            print(f"🏢 Total Suppliers: {engineered_df['Supplier Name and Address'].nunique()}")
        else:
            print("🏢 Supplier data not available")
        
    except FileNotFoundError:
        print(f"❌ Error: File not found at {excel_file_path}")
        print("Please ensure:")
        print("1. The Excel file is downloaded and placed in the 'data' folder")
        print("2. The file name is exactly 'Sample Data 2.xlsx'")
        print("3. The file path is correct")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()