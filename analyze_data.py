# analyze_data.py
import pandas as pd
import json
from datetime import datetime
import os
import config
import numpy as np


class GitHubAnalyzer:
    def __init__(self, data_file=None):
        self.df = None
        self.results = {}

        if data_file and os.path.exists(data_file):
            self.load_data(data_file)

    def load_data(self, data_file):
        """加载JSON数据为DataFrame"""
        with open(data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.df = pd.DataFrame(data)

        # 转换日期列 - 修复时区问题
        self.df['date'] = pd.to_datetime(self.df['date']).dt.tz_localize(None)

        # 提取时间特征
        self.df['year'] = self.df['date'].dt.year
        self.df['month'] = self.df['date'].dt.month
        self.df['day'] = self.df['date'].dt.day
        self.df['hour'] = self.df['date'].dt.hour
        self.df['weekday'] = self.df['date'].dt.day_name()
        self.df['week_num'] = self.df['date'].dt.isocalendar().week
        self.df['year_month'] = self.df['date'].dt.strftime('%Y-%m')  # 修复：用字符串代替Period

        print(f"✅ 已加载 {len(self.df)} 条提交记录")
        return self.df

    def analyze_commits(self):
        """执行各项分析"""
        if self.df is None or self.df.empty:
            print("❌ 没有数据可分析")
            return {}

        print("\n🔍 开始分析...")

        # 1. 基本统计
        self.results['basic_stats'] = {
            'total_commits': int(len(self.df)),
            'unique_authors': int(self.df['author_name'].nunique()),
            'date_range': f"{self.df['date'].min()} 到 {self.df['date'].max()}",
            'avg_commit_per_day': float(len(self.df) / max(1, (self.df['date'].max() - self.df['date'].min()).days))
        }

        # 2. 提交时间分布 - 确保键是字符串
        hourly = self.df['hour'].value_counts().sort_index()
        self.results['hourly_distribution'] = {str(int(k)): int(v) for k, v in hourly.items()}

        weekday = self.df['weekday'].value_counts()
        self.results['weekday_distribution'] = {str(k): int(v) for k, v in weekday.items()}

        # 3. 作者贡献排名
        author_counts = self.df['author_name'].value_counts()
        self.results['top_contributors'] = {str(k): int(v) for k, v in author_counts.head(10).items()}

        # 4. 时间趋势（按年-月分组）- 修复：使用字符串格式
        monthly_trend = self.df.groupby('year_month').size()
        self.results['monthly_trend'] = {str(k): int(v) for k, v in monthly_trend.items()}

        # 5. 提交信息分析
        self.results['message_stats'] = {
            'avg_message_length': float(self.df['message_length'].mean()),
            'max_message_length': int(self.df['message_length'].max()),
            'min_message_length': int(self.df['message_length'].min())
        }

        # 6. 按仓库分组统计
        if 'repo' in self.df.columns:
            repo_stats = self.df.groupby('repo').agg({
                'sha': 'count',
                'author_name': lambda x: x.nunique()
            }).rename(columns={'sha': 'commit_count', 'author_name': 'author_count'})

            self.results['repo_stats'] = {
                'commit_count': {str(k): int(v) for k, v in repo_stats['commit_count'].to_dict().items()},
                'author_count': {str(k): int(v) for k, v in repo_stats['author_count'].to_dict().items()}
            }

        # 7. 提取关键词（简单版本）
        all_messages = ' '.join(self.df['message'].dropna().astype(str)).lower().split()
        word_counts = pd.Series(all_messages).value_counts().head(20)
        self.results['common_words'] = {str(k): int(v) for k, v in word_counts.items()}

        print("✅ 分析完成！")
        return self.results

    def get_insights(self):
        """生成关键洞察"""
        if not self.results:
            self.analyze_commits()

        insights = []

        # 洞察1：最活跃时间 - 修复类型错误
        if self.results.get('hourly_distribution'):
            # 找到值最大的键（小时）
            hourly = self.results['hourly_distribution']
            peak_hour = max(hourly, key=lambda x: hourly.get(x, 0))
            peak_hour_int = int(peak_hour)  # 转为整数
            insights.append(f"⏰ 提交最活跃时段：{peak_hour_int}:00-{peak_hour_int + 1}:00")

        # 洞察2：核心贡献者
        if self.results.get('top_contributors'):
            top_author = list(self.results['top_contributors'].keys())[0]
            top_count = list(self.results['top_contributors'].values())[0]
            total = self.results['basic_stats']['total_commits']
            insights.append(f"👤 核心贡献者：{top_author}（{top_count}次，占比{top_count / total * 100:.1f}%）")

        # 洞察3：帕累托法则
        if self.results.get('top_contributors'):
            top_10_total = sum(list(self.results['top_contributors'].values()))
            total = self.results['basic_stats']['total_commits']
            insights.append(f"📊 前10贡献者提交占比：{top_10_total / total * 100:.1f}%")

        # 洞察4：增长趋势
        if self.results.get('monthly_trend'):
            monthly = self.results['monthly_trend']
            if len(monthly) >= 2:
                values = list(monthly.values())
                if values[-1] > values[0]:
                    insights.append(f"📈 项目活跃度呈增长趋势")
                else:
                    insights.append(f"📉 项目活跃度呈下降趋势")

        # 洞察5：提交信息习惯
        if self.results.get('message_stats'):
            avg_len = self.results['message_stats']['avg_message_length']
            insights.append(f"📝 平均提交信息长度：{avg_len:.0f}字符")

        return insights

    def save_results(self, filename="analysis_results.json"):
        """保存分析结果"""
        filepath = os.path.join(config.RESULTS_DIR, filename)

        # 直接保存，所有数据都已经是JSON可序列化的了
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, ensure_ascii=False, indent=2)

        print(f"✅ 分析结果已保存: {filepath}")
        return filepath


def main():
    """测试分析功能"""
    # 加载最新采集的数据
    data_file = os.path.join(config.RESULTS_DIR, "all_repos_commits.json")

    if not os.path.exists(data_file):
        print("❌ 未找到数据文件，请先运行 collect_data.py")
        return

    analyzer = GitHubAnalyzer(data_file)
    results = analyzer.analyze_commits()
    insights = analyzer.get_insights()

    print("\n" + "=" * 50)
    print("📊 关键洞察结果")
    print("=" * 50)
    for insight in insights:
        print(insight)

    analyzer.save_results()


if __name__ == "__main__":
    main()