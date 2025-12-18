# database/seed_data.py
import pandas as pd
from sqlalchemy import create_engine, text
import os

# === 配置 ===
DB_USER = 'root'
DB_PASSWORD = 'By020315' # <--- 请确认这里是您的真实密码
DB_HOST = 'localhost'
DB_NAME = 'retail_db'

# 创建连接
# 【修改点】这里改用了 pymysql 驱动，解决兼容性报错
connection_str = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}?charset=utf8mb4"
engine = create_engine(connection_str)

def load_csv(file_name):
    """读取 CSV 文件，如果文件不存在则返回 None"""
    file_path = os.path.join("data", file_name)
    if os.path.exists(file_path):
        print(f"正在读取 {file_name}...")
        return pd.read_csv(file_path)
    print(f"警告: 未找到 {file_name}，将跳过。")
    return None

def seed():
    print("--- 开始初始化数据库 ---")
    
    # 1. 执行 Schema.sql (重建表结构)
    print("正在执行 schema.sql 重建表结构...")
    try:
        with engine.connect() as con:
            with open("database/schema.sql", "r", encoding="utf-8") as f:
                content = f.read()
                statements = content.split(';')
                for stmt in statements:
                    if stmt.strip():
                        if "FOREIGN_KEY_CHECKS" in stmt:
                            con.execute(text(stmt))
                            continue
                        con.execute(text(stmt))
        print("表结构创建成功。")
    except Exception as e:
        print(f"执行 SQL 脚本时出错: {e}")
        return

    # 2. 读取 CSV 文件
    df_reviews = load_csv("Customer_Review.csv")
    df_inventory = load_csv("Inventory.csv")
    df_customer = load_csv("Customer.csv")
    df_address = load_csv("Address.csv")
    df_iot = load_csv("IoT_Sensor_Log.csv")

    # 3. 智能补充缺失的基础数据 (Region 和 Product)
    print("正在生成基础维度数据...")
    
    # --- 处理 Region ---
    if df_address is not None:
        region_ids = set(df_address['Region_ID'].dropna().unique())
        df_region = pd.DataFrame({
            'Region_ID': list(region_ids),
            'Region_Name': [f'Region {int(i)}' for i in region_ids]
        })
        try:
            df_region.to_sql('Region', con=engine, if_exists='append', index=False)
            print(f"已插入 {len(df_region)} 条 Region 数据。")
        except Exception as e:
            print(f"Region 数据插入跳过 (可能已存在或错误): {e}")

    # --- 处理 Product ---
    product_ids = set()
    if df_inventory is not None:
        product_ids.update(df_inventory['Product_ID'].dropna().unique())
    if df_reviews is not None:
        product_ids.update(df_reviews['Product_ID'].dropna().unique())
    
    if product_ids:
        df_product = pd.DataFrame({
            'Product_ID': list(product_ids),
            'Name': [f'Product {int(i)}' for i in product_ids],
            'Price': 99.99
        })
        try:
            df_product.to_sql('Product', con=engine, if_exists='append', index=False)
            print(f"已插入 {len(df_product)} 条 Product 数据。")
        except Exception as e:
             print(f"Product 数据插入跳过 (可能已存在或错误): {e}")

    # 4. 写入 CSV 数据到数据库
    print("正在导入 CSV 数据...")
    try:
        if df_address is not None: 
            df_address.to_sql('Address', con=engine, if_exists='append', index=False)
        
        if df_customer is not None: 
            df_customer.to_sql('Customer', con=engine, if_exists='append', index=False)
        
        if df_inventory is not None: 
            df_inventory.to_sql('Inventory', con=engine, if_exists='append', index=False)
        
        if df_reviews is not None: 
            # 确保日期格式正确
            df_reviews['Created_At'] = pd.to_datetime(df_reviews['Created_At'])
            df_reviews.to_sql('Customer_Review', con=engine, if_exists='append', index=False)
        
        if df_iot is not None: 
            df_iot['Event_Timestamp'] = pd.to_datetime(df_iot['Event_Timestamp'])
            df_iot.to_sql('IoT_Sensor_Log', con=engine, if_exists='append', index=False)
            
        print("=== 所有数据导入成功！ ===")
        
    except Exception as e:
        print(f"导入数据时出错: {e}")

if __name__ == "__main__":
    seed()
