FROM mysql:8.0


# 复制初始化脚本
COPY init.sql /docker-entrypoint-initdb.d/

# 暴露端口
EXPOSE 3306

# 启动MySQL服务
CMD ["mysqld"]