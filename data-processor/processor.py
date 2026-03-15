#!/usr/bin/env python3
import json
import sys
from collections import defaultdict
import pymysql
from datetime import datetime, timedelta
import random

# 数据库配置
DB_CONFIG = {
    'host': 'mysql',
    'user': 'root',
    'port': 3306,
    'password': '171819ssj99!',
    'database': 'ecommerce_db',
    'charset': 'utf8mb4'
}

class DataProcessor:
    def __init__(self):
        self.conn = pymysql.connect(**DB_CONFIG)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        """创建必要的数据库表"""
        # 商品浏览统计表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS product_views (
                product_id INT PRIMARY KEY,
                view_count INT DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        ''')

        # 实时在线用户表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS online_users (
                user_id INT PRIMARY KEY,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        ''')

        # 爆款商品表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS hot_products (
                product_id INT PRIMARY KEY,
                view_count INT DEFAULT 0,
                conversion_rate FLOAT DEFAULT 0.0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        ''')

        # 转化率统计表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversion_stats (
                product_id INT PRIMARY KEY,
                views INT DEFAULT 0,
                purchases INT DEFAULT 0,
                conversion_rate FLOAT DEFAULT 0.0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        ''')

        # 用户行为日志表
        self.cursor.execute('''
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

        self.conn.commit()

    def process_log(self, log_data):
        """处理单条日志数据"""
        try:
            log = json.loads(log_data)
            user_id = log['user_id']
            product_id = log['product_id']
            behavior_type = log['behavior_type']
            timestamp = log['timestamp']

            # 插入用户行为日志
            self.cursor.execute(
                "INSERT INTO user_behavior_logs (user_id, product_id, behavior_type, timestamp, ip_address) VALUES (%s, %s, %s, %s, %s)",
                (user_id, product_id, behavior_type, timestamp, log.get('ip_address', None))
            )

            # 更新在线用户表
            self.cursor.execute(
                "INSERT INTO online_users (user_id) VALUES (%s) ON DUPLICATE KEY UPDATE last_seen = %s",
                (user_id, timestamp)
            )

            # 根据行为类型处理
            if behavior_type == 'view':
                # 更新商品浏览统计
                self.cursor.execute(
                    "INSERT INTO product_views (product_id, view_count) VALUES (%s, 1) ON DUPLICATE KEY UPDATE view_count = view_count + 1",
                    (product_id,)
                )

                # 更新转化率统计
                self.cursor.execute(
                    "INSERT INTO conversion_stats (product_id, views) VALUES (%s, 1) ON DUPLICATE KEY UPDATE views = views + 1",
                    (product_id,)
                )

            elif behavior_type == 'purchase':
                # 更新转化率统计
                self.cursor.execute(
                    "INSERT INTO conversion_stats (product_id, purchases) VALUES (%s, 1) ON DUPLICATE KEY UPDATE purchases = purchases + 1",
                    (product_id,)
                )

            self.conn.commit()

            # 定期更新爆款商品和转化率（每100条记录更新一次）
            if random.randint(1, 100) == 1:
                self.update_hot_products()

        except Exception as e:
            print(f"处理日志错误: {e}", file=sys.stderr)
            self.conn.rollback()

    def update_hot_products(self):
        """更新爆款商品和转化率统计"""
        try:
            # 获取商品浏览统计
            self.cursor.execute("SELECT product_id, view_count FROM product_views ORDER BY view_count DESC LIMIT 10")
            hot_products = self.cursor.fetchall()

            # 获取转化率统计
            self.cursor.execute("SELECT product_id, views, purchases FROM conversion_stats WHERE views > 0")
            conversion_data = self.cursor.fetchall()

            # 更新爆款商品表
            for product_id, view_count in hot_products:
                conversion_rate = 0.0
                for pid, views, purchases in conversion_data:
                    if pid == product_id and views > 0:
                        conversion_rate = purchases / views

                self.cursor.execute(
                    "INSERT INTO hot_products (product_id, view_count, conversion_rate) VALUES (%s, %s, %s) ON DUPLICATE KEY UPDATE view_count = %s, conversion_rate = %s",
                    (product_id, view_count, conversion_rate, view_count, conversion_rate)
                )

            self.conn.commit()

        except Exception as e:
            print(f"更新爆款商品错误: {e}", file=sys.stderr)
            self.conn.rollback()

    def get_statistics(self):
        """获取统计数据"""
        try:
            # 获取总浏览数
            self.cursor.execute("SELECT SUM(view_count) FROM product_views")
            total_views = self.cursor.fetchone()[0] or 0

            # 获取实时在线用户数（最近5分钟内活跃的用户）
            five_minutes_ago = datetime.now() - timedelta(minutes=5)
            self.cursor.execute("SELECT COUNT(*) FROM online_users WHERE last_seen > %s", (five_minutes_ago,))
            online_users = self.cursor.fetchone()[0] or 0

            # 获取爆款商品（浏览量最高的10个）
            self.cursor.execute("SELECT product_id, view_count FROM hot_products ORDER BY view_count DESC LIMIT 10")
            hot_products = self.cursor.fetchall()

            # 获取转化率排行榜（转化率最高的10个）
            self.cursor.execute("SELECT product_id, conversion_rate FROM hot_products WHERE conversion_rate > 0 ORDER BY conversion_rate DESC LIMIT 10")
            conversion_ranking = self.cursor.fetchall()

            return {
                'total_views': total_views,
                'online_users': online_users,
                'hot_products': hot_products,
                'conversion_ranking': conversion_ranking
            }

        except Exception as e:
            print(f"获取统计数据错误: {e}", file=sys.stderr)
            return {}

    def cleanup_old_users(self):
        """清理不活跃的用户（超过30分钟）"""
        thirty_minutes_ago = datetime.now() - timedelta(minutes=30)
        self.cursor.execute("DELETE FROM online_users WHERE last_seen < %s", (thirty_minutes_ago,))
        self.conn.commit()

    def __del__(self):
        """析构函数，关闭数据库连接"""
        if hasattr(self, 'conn'):
            self.conn.close()

def main():
    """主函数，处理输入的日志数据"""
    processor = DataProcessor()

    try:
        # 每隔5分钟清理一次不活跃用户
        while True:
            line = sys.stdin.readline()
            if not line:
                break

            processor.process_log(line.strip())

            # 每100条记录输出一次统计信息
            if random.randint(1, 100) == 1:
                stats = processor.get_statistics()
                print(json.dumps(stats))

    except KeyboardInterrupt:
        print("数据处理服务已停止")
    finally:
        processor.cleanup_old_users()

if __name__ == "__main__":
    main()