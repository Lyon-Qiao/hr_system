import os
from  dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
# 从.env文件中读取数据到环境变量
load_dotenv()
# 从环境变量中读取数据
user = os.getenv('DB_USER')
password = os.getenv('DB_PASSWORD')
host = os.getenv('DB_HOST')
port = os.getenv('DB_PORT')
database = os.getenv('DB_NAME')

# 创建数据库的引擎
engine = create_engine(
                f'mysql+pymysql://{user}:{password}@{host}:{port}/{database}',
                pool_size=10
        )

# 创建基类
Base = declarative_base()
# 创建会话工厂
Session = sessionmaker(bind=engine)
# 创建会话
def get_db():
    db = Session()
    try:
        yield db
    finally:
        db.close()


