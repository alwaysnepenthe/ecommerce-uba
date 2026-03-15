#!/usr/bin/env python3
import random
import time
import json
import pymysql
from datetime import datetime, timedelta
import sys

# 数据库配置
DB_CONFIG = {
    'host': 'mysql',
    'user': 'root',
    'password': '171819ssj99!',
    'database': 'ecommerce_db',
    'charset': 'utf8mb4'
}

# 商品ID范围
PRODUCT_IDS = list(range(1, 101))
# 用户ID范围
USER_IDS = list(range(1, 1001))
# 行为类型
BEHAVIOR_TYPES = ['view', 'click', 'add_to_cart', 'purchase']

def get_db_connection():
    """获取数据库连接"""
    return pymysql.connect(**DB_CONFIG)

def generate_log():
    """生成一条用户行为日志"""
    return {
        'user_id': random.choice(USER_IDS),
        'product_id': random.choice(PRODUCT_IDS),
        'behavior_type': random.choice(BEHAVIOR_TYPES),
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'ip_address': f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"
    }

def generate_logs_batch(batch_size=100):
    """生成一批日志数据"""
    return [generate_log() for _ in range(batch_size)]

def write_logs_to_db(logs):
    """将日志写入数据库"""
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        for log in logs:
            # 插入用户行为日志
            cursor.execute(
                "INSERT INTO user_behavior_logs (user_id, product_id, behavior_type, timestamp, ip_address) VALUES (%s, %s, %s, %s, %s)",
                (log['user_id'], log['product_id'], log['behavior_type'], log['timestamp'], log['ip_address'])
            )

        conn.commit()
        return True
    except Exception as e:
        print(f"写入数据库错误: {e}", file=sys.stderr)
        conn.rollback()
        return False
    finally:
        conn.close()

def main():
    """主函数，持续生成并写入日志数据"""
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # 确保user_behavior_logs表存在
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_behavior_logs (
                id INT PRIMARY KEY AUTO_INCREMENT,
                user_id INT,
                product_id INT,
                behavior_type VARCHAR(20) NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ip_address VARCHAR(45),
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        ''')
        conn.commit()
    except Exception as e:
        print(f"创建表错误: {e}", file=sys.stderr)
    finally:
        conn.close()

    try:
        while True:
            logs = generate_logs_batch(10)  # 每次生成10条日志
            success = write_logs_to_db(logs)
            if success:
                for log in logs:
                    print(json.dumps(log))
            time.sleep(1)  # 每秒生成10条日志
    except KeyboardInterrupt:
        print("日志生成器已停止")

if __name__ == "__main__":
    main()