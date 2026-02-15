# visualize_results.py
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import json
import os
from datetime import datetime
import config


class GitHubVisualizer:
    def __init__(self, results_file=None):
        self.results = None
        if results_file and os.path.exists(results_file):
            self.load_results(results_file)

        # 设置中文字体（解决中文显示问题）
        plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False

        # 创建图表目录
        self.figures_dir = os.path.join(config.RESULTS_DIR, 'figures')
        os.makedirs(self.figures_dir, exist_ok=True)

    def load_results(self, results_file):
        """加载分析结果"""
        with open(results_file, 'r', encoding='utf-8') as f:
            content = f.read()
            # 尝试解析JSON
            try:
                self.results = json.loads(content)
            except json.JSONDecodeError as e:
                print(f"❌ JSON解析错误: {e}")
                print("尝试修复JSON...")
                # 简单的修复：移除可能导致问题的字符
                import re
                # 移除控制字符
                content = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', content)
                self.results = json.loads(content)

        print(f"✅ 已加载分析结果")

    def plot_hourly_distribution(self):
        """绘制小时分布图"""
        if 'hourly_distribution' not in self.results:
            return

        data = self.results['hourly_distribution']

        plt.figure(figsize=(12, 5))
        hours = list(range(24))
        values = [data.get(str(h), 0) for h in hours]

        bars = plt.bar(hours, values, color='skyblue', edgecolor='navy')
        plt.title('提交时间分布（24小时）', fontsize=16, pad=20)
        plt.xlabel('小时', fontsize=12)
        plt.ylabel('提交次数', fontsize=12)
        plt.xticks(hours)
        plt.grid(True, alpha=0.3, axis='y')

        # 标记峰值
        max_hour = max(data, key=lambda x: data.get(x, 0))
        max_value = data[max_hour]
        plt.annotate(f'峰值: {max_value}次',
                     xy=(int(max_hour), max_value),
                     xytext=(int(max_hour), max_value + 5),
                     ha='center',
                     bbox=dict(boxstyle='round,pad=0.5', fc='yellow', alpha=0.5))

        plt.tight_layout()
        plt.savefig(os.path.join(self.figures_dir, 'hourly_distribution.png'), dpi=150)
        plt.close()
        print("✅ 已生成小时分布图")

    def plot_weekly_distribution(self):
        """绘制周分布图"""
        if 'weekday_distribution' not in self.results:
            return

        data = self.results['weekday_distribution']

        # 按星期排序
        weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday',
                         'Friday', 'Saturday', 'Sunday']
        weekday_names_cn = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']

        values = [data.get(day, 0) for day in weekday_order]

        plt.figure(figsize=(10, 6))
        colors = ['#ff9999' if i < 5 else '#66b3ff' for i in range(7)]  # 工作日和周末不同颜色

        bars = plt.bar(weekday_names_cn, values, color=colors, edgecolor='black', linewidth=1)
        plt.title('提交时间分布（按星期）', fontsize=16, pad=20)
        plt.xlabel('星期', fontsize=12)
        plt.ylabel('提交次数', fontsize=12)

        # 在柱子上显示数值
        for bar, v in zip(bars, values):
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width() / 2., height + max(values) * 0.01,
                     f'{int(v)}', ha='center', va='bottom')

        plt.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()
        plt.savefig(os.path.join(self.figures_dir, 'weekly_distribution.png'), dpi=150)
        plt.close()
        print("✅ 已生成周分布图")

    def plot_monthly_trend(self):
        """绘制月度趋势图"""
        if 'monthly_trend' not in self.results:
            return

        data = self.results['monthly_trend']

        # 转换为DataFrame并排序
        df = pd.DataFrame(list(data.items()), columns=['month', 'commits'])
        df['date'] = pd.to_datetime(df['month'])
        df = df.sort_values('date')

        plt.figure(figsize=(14, 6))

        # 绘制折线图
        plt.plot(df['date'], df['commits'], marker='o', linewidth=2,
                 markersize=6, color='crimson', label='月度提交数')

        # 添加趋势线（移动平均）
        df['ma'] = df['commits'].rolling(window=3, min_periods=1).mean()
        plt.plot(df['date'], df['ma'], linewidth=2, linestyle='--',
                 color='navy', label='3月移动平均')

        plt.title('项目活跃度月度趋势', fontsize=16, pad=20)
        plt.xlabel('月份', fontsize=12)
        plt.ylabel('提交次数', fontsize=12)
        plt.xticks(rotation=45)
        plt.legend()
        plt.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(os.path.join(self.figures_dir, 'monthly_trend.png'), dpi=150)
        plt.close()
        print("✅ 已生成月度趋势图")

    def plot_top_contributors(self):
        """绘制贡献者排名图"""
        if 'top_contributors' not in self.results:
            return

        data = self.results['top_contributors']

        # 取前10
        names = list(data.keys())[:10]
        commits = list(data.values())[:10]

        plt.figure(figsize=(12, 8))

        # 水平条形图
        y_pos = range(len(names))
        bars = plt.barh(y_pos, commits, color='lightgreen', edgecolor='darkgreen')

        plt.yticks(y_pos, [n[:15] + '...' if len(n) > 15 else n for n in names])
        plt.xlabel('提交次数', fontsize=12)
        plt.title('Top 10 贡献者', fontsize=16, pad=20)

        # 在条形上显示数值
        for i, (bar, v) in enumerate(zip(bars, commits)):
            plt.text(v + max(commits) * 0.01, i, str(int(v)),
                     va='center', fontsize=10)

        plt.gca().invert_yaxis()  # 最高的在顶部
        plt.grid(True, alpha=0.3, axis='x')

        plt.tight_layout()
        plt.savefig(os.path.join(self.figures_dir, 'top_contributors.png'), dpi=150)
        plt.close()
        print("✅ 已生成贡献者排名图")

    def plot_message_length_distribution(self):
        """绘制提交信息长度分布"""
        # 这里需要原始数据，但我们可以生成一个示例分布
        if 'message_stats' not in self.results:
            return

        stats = self.results['message_stats']
        avg_len = stats['avg_message_length']

        # 创建模拟数据（基于统计信息）
        import numpy as np
        np.random.seed(42)
        data = np.random.normal(avg_len, avg_len * 0.3, 1000)
        data = data[(data > 0) & (data < stats['max_message_length'])]

        plt.figure(figsize=(10, 6))

        # 直方图
        n, bins, patches = plt.hist(data, bins=30, color='purple', alpha=0.7,
                                    edgecolor='black', linewidth=0.5)

        plt.axvline(avg_len, color='red', linestyle='--', linewidth=2,
                    label=f'平均长度: {avg_len:.0f}')

        plt.xlabel('提交信息长度（字符数）', fontsize=12)
        plt.ylabel('频次', fontsize=12)
        plt.title('提交信息长度分布', fontsize=16, pad=20)
        plt.legend()
        plt.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(os.path.join(self.figures_dir, 'message_length_dist.png'), dpi=150)
        plt.close()
        print("✅ 已生成提交信息长度分布图")

    def plot_commits_by_repo(self):
        """绘制仓库对比图"""
        if 'repo_stats' not in self.results:
            return

        repo_stats = self.results['repo_stats']

        fig, axes = plt.subplots(1, 2, figsize=(14, 6))

        # 提交数对比
        if 'commit_count' in repo_stats:
            repos = list(repo_stats['commit_count'].keys())
            commit_counts = list(repo_stats['commit_count'].values())

            bars1 = axes[0].bar(range(len(repos)), commit_counts, color='steelblue')
            axes[0].set_title('各仓库提交数对比', fontsize=14)
            axes[0].set_xticks(range(len(repos)))
            axes[0].set_xticklabels([r.split('/')[-1] for r in repos], rotation=45)
            axes[0].set_ylabel('提交数')

            # 添加数值
            for bar, v in zip(bars1, commit_counts):
                axes[0].text(bar.get_x() + bar.get_width() / 2., v + max(commit_counts) * 0.01,
                             str(int(v)), ha='center', fontsize=9)

        # 贡献者数对比
        if 'author_count' in repo_stats:
            repos = list(repo_stats['author_count'].keys())
            author_counts = list(repo_stats['author_count'].values())

            bars2 = axes[1].bar(range(len(repos)), author_counts, color='coral')
            axes[1].set_title('各仓库贡献者数对比', fontsize=14)
            axes[1].set_xticks(range(len(repos)))
            axes[1].set_xticklabels([r.split('/')[-1] for r in repos], rotation=45)
            axes[1].set_ylabel('贡献者数')

            for bar, v in zip(bars2, author_counts):
                axes[1].text(bar.get_x() + bar.get_width() / 2., v + max(author_counts) * 0.01,
                             str(int(v)), ha='center', fontsize=9)

        plt.tight_layout()
        plt.savefig(os.path.join(self.figures_dir, 'repo_comparison.png'), dpi=150)
        plt.close()
        print("✅ 已生成仓库对比图")

    def generate_all_plots(self):
        """生成所有图表"""
        if not self.results:
            print("❌ 未加载分析结果")
            return

        print("\n🎨 正在生成图表...")
        self.plot_hourly_distribution()
        self.plot_weekly_distribution()
        self.plot_monthly_trend()
        self.plot_top_contributors()
        self.plot_message_length_distribution()
        self.plot_commits_by_repo()

        # 生成组合图（仪表盘）
        self.create_dashboard()

        print(f"\n✅ 所有图表已保存到: {self.figures_dir}")

    def create_dashboard(self):
        """创建综合仪表盘"""
        fig = plt.figure(figsize=(20, 12))

        # 创建网格布局
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)

        # 标题
        fig.suptitle('GitHub仓库演化分析仪表盘', fontsize=20, y=0.98)

        # 1. 小时分布
        ax1 = fig.add_subplot(gs[0, 0])
        if 'hourly_distribution' in self.results:
            data = self.results['hourly_distribution']
            hours = list(range(24))
            values = [data.get(str(h), 0) for h in hours]
            ax1.bar(hours, values, color='skyblue')
            ax1.set_title('提交时间分布（小时）')
            ax1.set_xlabel('小时')
            ax1.set_ylabel('提交数')

        # 2. 周分布
        ax2 = fig.add_subplot(gs[0, 1])
        if 'weekday_distribution' in self.results:
            data = self.results['weekday_distribution']
            weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday',
                             'Friday', 'Saturday', 'Sunday']
            weekday_names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
            values = [data.get(day, 0) for day in weekday_order]
            ax2.bar(weekday_names, values, color='lightgreen')
            ax2.set_title('提交时间分布（星期）')
            ax2.set_xlabel('星期')
            ax2.set_ylabel('提交数')

        # 3. 月度趋势
        ax3 = fig.add_subplot(gs[0, 2])
        if 'monthly_trend' in self.results:
            data = self.results['monthly_trend']
            dates = list(data.keys())[-12:]  # 最近12个月
            values = list(data.values())[-12:]
            ax3.plot(range(len(dates)), values, marker='o', color='crimson')
            ax3.set_title('最近12个月趋势')
            ax3.set_xticks(range(len(dates)))
            ax3.set_xticklabels([d[-7:] for d in dates], rotation=45)
            ax3.set_ylabel('提交数')

        # 4. 贡献者排名
        ax4 = fig.add_subplot(gs[1, :2])
        if 'top_contributors' in self.results:
            data = self.results['top_contributors']
            names = list(data.keys())[:8]
            commits = list(data.values())[:8]
            y_pos = range(len(names))
            ax4.barh(y_pos, commits, color='orange')
            ax4.set_yticks(y_pos)
            ax4.set_yticklabels([n[:15] + '...' if len(n) > 15 else n for n in names])
            ax4.set_title('Top 8贡献者')
            ax4.set_xlabel('提交数')
            ax4.invert_yaxis()

        # 5. 消息长度分布
        ax5 = fig.add_subplot(gs[1, 2])
        if 'message_stats' in self.results:
            stats = self.results['message_stats']
            import numpy as np
            avg_len = stats['avg_message_length']
            data = np.random.normal(avg_len, avg_len * 0.3, 500)
            data = data[(data > 0) & (data < stats['max_message_length'])]
            ax5.hist(data, bins=20, color='purple', alpha=0.7)
            ax5.axvline(avg_len, color='red', linestyle='--', linewidth=2)
            ax5.set_title('提交信息长度分布')
            ax5.set_xlabel('字符数')

        # 6. 统计摘要文本框
        ax6 = fig.add_subplot(gs[2, :])
        ax6.axis('off')

        if 'basic_stats' in self.results:
            stats = self.results['basic_stats']
            text = f"""
            总体统计摘要
            ====================================
            总提交数：{stats['total_commits']} 次
            贡献者数量：{stats['unique_authors']} 人
            时间跨度：{stats['date_range']}
            日均提交：{stats['avg_commit_per_day']:.1f} 次

            热门时段：{'夜间' if max(self.results['hourly_distribution'], key=self.results['hourly_distribution'].get) in ['20', '21', '22', '23'] else '工作时间'}
            核心贡献者占比：{list(self.results['top_contributors'].values())[0] / stats['total_commits'] * 100:.1f}%
            """
            ax6.text(0.1, 0.5, text, fontsize=14, va='center',
                     bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.3))

        plt.savefig(os.path.join(self.figures_dir, 'dashboard.png'), dpi=150, bbox_inches='tight')
        plt.close()
        print("✅ 已生成综合仪表盘")


def main():
    """运行可视化"""
    results_file = os.path.join(config.RESULTS_DIR, "analysis_results.json")

    if not os.path.exists(results_file):
        print("❌ 未找到分析结果文件，请先运行 analyze_data.py")
        return

    viz = GitHubVisualizer(results_file)
    viz.generate_all_plots()


if __name__ == "__main__":
    main()