# GitHub仓库演化分析工具

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![GitHub](https://img.shields.io/badge/GitHub-API-brightgreen)
![License](https://img.shields.io/badge/License-MIT-green)

## 项目简介
本项目是一个针对GitHub开源项目的**演化规律分析工具**，通过对知名Python项目的提交历史进行数据采集、分析和可视化，揭示开源软件的开发规律和社区特征。

### 分析对象
- **[Requests](https://github.com/psf/requests)** - Python HTTP库
- **[Flask](https://github.com/pallets/flask)** - Python Web框架  
- **[Django](https://github.com/django/django)** - Python Web框架

## 功能特点

### 数据采集
- 自动获取GitHub仓库提交历史
- 支持多仓库并行分析
- 处理API速率限制
- 数据本地化存储

### 分析维度
| 维度 | 分析内容 | 发现 |
|------|----------|------|
| **时间特征** | 提交时段分布、季节性趋势 | 最活跃时段：16:00-17:00 |
| **社区特征** | 贡献者分布、核心成员识别 | 前10贡献者占比62.0% |
| **演化趋势** | 项目活跃度变化 | 呈增长趋势 |
| **提交习惯** | 提交信息长度、关键词 | 平均119字符 |
| **多仓库对比** | 提交数、贡献者数对比 | Django社区最大 |

### 可视化输出
生成7种专业图表：
1. **小时分布图** - 一天中提交最活跃的时间段
2. **周分布图** - 工作日vs周末提交对比
3. **月度趋势图** - 项目长期活跃度变化
4. **贡献者排名图** - 核心贡献者识别
5. **提交信息长度分布** - 开发者的提交习惯
6. **仓库对比图** - 多项目横向对比
7. **综合仪表盘** - 所有分析结果总览

## 技术栈

| 技术                     | 用途 |
|------------------------|------|
| **Python 3.8+**        | 核心开发语言 |
| **Requests**           | GitHub API调用 |
| **Pandas**             | 数据分析处理 |
| **Matplotlib/Seaborn** | 数据可视化 |
| **GitPython**          | Git仓库分析 |
| **JSON**               | 数据存储交换 |

## 分析结果展示

### 1. 提交时间分布
- **最活跃时段**：16:00-17:00（工作时间）
- **工作日提交**：周二（662次）> 周一（514次）> 周三（416次）
- **周末提交**：周六（286次）、周日（263次）明显较少

### 2. 贡献者分析
- **总贡献者数**：549人
- **核心贡献者**：David Lord（774次，占比25.8%）
- **帕累托法则**：前10贡献者占总提交62.0%

### 3. 项目演化趋势
- **时间跨度**：2017-04-06 至 2026-02-14
- **日均提交**：0.9次
- **活跃度趋势**：呈增长态势

### 4. 提交信息特征
- **平均长度**：119字符
- **常见词汇**：fix, update, add, merge, release

### 环境要求
- Python 3.8+
- pip包管理工具
- GitHub账号（用于API Token）

### 安装步骤

1. **克隆项目**
```bash
git clone https://github.com/你的用户名/github-analyzer.git
cd github-analyzer
```
2. **创建虚拟环境**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```
3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **配置GitHub Token（可选但推荐）**

访问：https://github.com/settings/tokens

生成新Token，勾选 repo 权限

在 config.py 中设置：

```python
GITHUB_TOKEN = "你的token"
```

### 运行分析
**一键运行完整分析**
```bash
python run_analysis.py
```
**或者分步运行**
```bash
# 1. 采集数据
python collect_data.py

# 2. 分析数据
python analyze_data.py

# 3. 生成图表
python visualize_results.py
```
### 项目结构
```text
github-analyzer/
├── README.md                 # 项目文档
├── requirements.txt          # 依赖包列表
├── config.py                 # 配置文件
├── collect_data.py           # 数据采集模块
├── analyze_data.py           # 数据分析模块
├── visualize_results.py      # 可视化模块
├── run_analysis.py           # 主运行脚本
└── results/                  # 分析结果目录
    ├── figures/              # 图表文件
    │   ├── hourly_distribution.png
    │   ├── weekly_distribution.png
    │   ├── monthly_trend.png
    │   ├── top_contributors.png
    │   ├── message_length_dist.png
    │   ├── repo_comparison.png
    │   └── dashboard.png
    ├── all_repos_commits.json
    └── analysis_results.json
```
### 分析解读
**核心发现**
- 社区活跃时间：下午16点是提交高峰，符合工作时间规律
- 核心贡献者效应：少数人贡献大部分代码（25.8%来自头号贡献者）
- 项目健康度：三个项目都保持活跃，呈增长趋势
- 提交规范：平均119字符的提交信息，说明开发者注重提交说明

**实际应用价值**
- 新人 onboarding：识别核心贡献者，了解社区结构
- 项目管理：把握项目活跃周期，合理规划版本发布
- 社区运营：分析贡献者分布，制定激励策略
- 代码审查：通过提交习惯识别潜在问题
