import pandas as pd
import random
from sqlalchemy import create_engine, text

# === 数据库配置 ===
DB_USER = 'root'
DB_PASSWORD = 'Your_Password_here' 
DB_HOST = 'localhost'
DB_NAME = 'retail_db'

# 连接数据库
connection_str = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}?charset=utf8mb4"
engine = create_engine(connection_str)

def import_finance_data():
    print("--- 1. 读取金融评论数据 ---")
    try:
        # 读取 CSV
        df = pd.read_csv('finance_reviews.csv')
        reviews_list = df['review_text'].tolist()
        print(f"成功加载 {len(reviews_list)} 条金融语料。")
    except FileNotFoundError:
        print("❌ 错误: 找不到 finance_reviews.csv")
        return

    print("--- 2. 开始更新数据库 ---")
    with engine.begin() as conn:
        # 获取现有的 Review_ID 列表
        result = conn.execute(text("SELECT Review_ID FROM Customer_Review"))
        ids = [row[0] for row in result]
        
        print(f"即将更新 {len(ids)} 条数据...")

        for rid in ids:
            # 随机挑选一条评论
            selected_review = random.choice(reviews_list)
            
            # 为了数据更多样，有 30% 的概率把两条评论拼在一起
            if random.random() > 0.7:
                selected_review += " " + random.choice(reviews_list)

            # 更新数据库
            # 注意：Sentiment_Score 重置为 0，等待分析脚本重新计算
            sql = text("""
                UPDATE Customer_Review 
                SET Review_Text = :txt, Sentiment_Score = 0 
                WHERE Review_ID = :rid
            """)
            conn.execute(sql, {"txt": selected_review, "rid": rid})

    print("✅ 数据库已更新为金融产品评价！")
    print("👉 请务必运行: python ml_module/analyze_reviews.py")

if __name__ == "__main__":
    import_finance_data()
