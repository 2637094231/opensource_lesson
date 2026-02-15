# config.py
import os

# GitHub配置
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")  # 从环境变量读取
HEADERS = {
    'Authorization': f'token {GITHUB_TOKEN}' if GITHUB_TOKEN else {},
    'Accept': 'application/vnd.github.v3+json'
}

# 要分析的仓库（选择3个知名Python项目）
REPOSITORIES = [
    {"owner": "psf", "name": "requests", "description": "HTTP库"},
    {"owner": "pallets", "name": "flask", "description": "Web框架"},
    {"owner": "django", "name": "django", "description": "Web框架"}
]

# 分析配置
MAX_COMMITS = 1000  # 每个仓库最多分析的提交数
SAMPLE_SIZE = 500   # 用于快速测试的样本量

# 结果目录
RESULTS_DIR = "results"
os.makedirs(RESULTS_DIR, exist_ok=True)