# Flask House Web

二手房信息展示项目，基于 Flask + SQLAlchemy + MySQL。

## 运行方式
1. 安装依赖：`pip install -r requirement.txt`（如果没有就列一下 flask、flask-sqlalchemy、pymysql）
2. 配置 `settings.py` 数据库连接
3. 导入 `house.sql`
4. 启动：`python app.py`

## 页面
- 首页：`/`
- 列表：`/house`
- 详情：`/house/<id>`
