# run_analysis.py
import os
import sys
import subprocess
from datetime import datetime


def print_header(text):
    """打印标题"""
    print("\n" + "=" * 60)
    print(f" {text}")
    print("=" * 60)


def run_script(script_name, description):
    """运行Python脚本"""
    print_header(description)

    try:
        # 运行脚本
        result = subprocess.run([sys.executable, script_name],
                                capture_output=False, text=True)

        if result.returncode == 0:
            print(f"\n✅ {description} 完成")
            return True
        else:
            print(f"\n❌ {description} 失败")
            return False
    except Exception as e:
        print(f"\n❌ 运行出错: {e}")
        return False


def main():
    """主流程"""
    print_header("GitHub仓库演化分析工具 v1.0")
    print("开始时间:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    # 检查文件是否存在
    required_files = ['collect_data.py', 'analyze_data.py', 'visualize_results.py']
    for file in required_files:
        if not os.path.exists(file):
            print(f"❌ 缺少文件: {file}")
            return

    # 步骤1：采集数据
    if not run_script('collect_data.py', '步骤1：采集GitHub数据'):
        print("\n⚠️ 数据采集失败，请检查网络或GitHub Token")
        response = input("是否继续分析已有数据？(y/n): ")
        if response.lower() != 'y':
            return

    # 步骤2：分析数据
    if not run_script('analyze_data.py', '步骤2：数据分析'):
        print("\n❌ 数据分析失败")
        return

    # 步骤3：可视化
    if not run_script('visualize_results.py', '步骤3：生成可视化图表'):
        print("\n❌ 可视化失败")
        return

    print_header("🎉 所有分析完成！")
    print("\n结果文件位置：")
    print(f"  📁 数据文件: {os.path.abspath('results')}/")
    print(f"  📊 分析结果: results/analysis_results.json")
    print(f"  📈 图表: results/figures/")
    print("\n生成的文件：")
    print("  - hourly_distribution.png  (小时分布)")
    print("  - weekly_distribution.png   (周分布)")
    print("  - monthly_trend.png         (月度趋势)")
    print("  - top_contributors.png       (贡献者排名)")
    print("  - message_length_dist.png    (提交信息长度)")
    print("  - repo_comparison.png        (仓库对比)")
    print("  - dashboard.png              (综合仪表盘)")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()