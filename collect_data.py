# collect_data.py
import requests
import json
import time
from datetime import datetime
from tqdm import tqdm
import config
import os


class GitHubDataCollector:
    def __init__(self):
        self.headers = config.HEADERS
        self.base_url = "https://api.github.com"

    def get_commits(self, owner, repo, max_commits=1000):
        """获取仓库的提交历史"""
        commits = []
        page = 1
        per_page = 100  # GitHub API最大每页数量

        print(f"正在获取 {owner}/{repo} 的提交历史...")

        # 创建进度条
        pbar = tqdm(total=max_commits, desc="获取提交")

        while len(commits) < max_commits:
            url = f"{self.base_url}/repos/{owner}/{repo}/commits"
            params = {
                'page': page,
                'per_page': min(per_page, max_commits - len(commits))
            }

            try:
                response = requests.get(url, headers=self.headers, params=params)

                # 检查速率限制
                if response.status_code == 403 and 'rate limit' in response.text.lower():
                    print("\n⚠️ 达到API速率限制，等待60秒...")
                    time.sleep(60)
                    continue

                response.raise_for_status()
                page_commits = response.json()

                if not page_commits:
                    break

                # 处理每个提交
                for commit in page_commits:
                    if len(commits) >= max_commits:
                        break

                    # 提取基本信息
                    commit_info = {
                        'repo': f"{owner}/{repo}",
                        'sha': commit['sha'][:8],
                        'author_name': commit['commit']['author']['name'],
                        'author_email': commit['commit']['author']['email'],
                        'date': commit['commit']['author']['date'],
                        'message': commit['commit']['message'].split('\n')[0][:100],
                        'message_length': len(commit['commit']['message']),
                        'url': commit['html_url']
                    }

                    # 尝试获取更详细的统计（需要额外API调用）
                    if len(commits) % 50 == 0:  # 每50个提交获取一次详细信息
                        try:
                            detail_url = commit['url']
                            detail_response = requests.get(detail_url, headers=self.headers)
                            if detail_response.status_code == 200:
                                detail = detail_response.json()
                                commit_info['files_changed'] = len(detail.get('files', []))
                                commit_info['additions'] = detail.get('stats', {}).get('additions', 0)
                                commit_info['deletions'] = detail.get('stats', {}).get('deletions', 0)
                            else:
                                commit_info['files_changed'] = 0
                                commit_info['additions'] = 0
                                commit_info['deletions'] = 0
                        except:
                            commit_info['files_changed'] = 0
                            commit_info['additions'] = 0
                            commit_info['deletions'] = 0
                    else:
                        commit_info['files_changed'] = 0
                        commit_info['additions'] = 0
                        commit_info['deletions'] = 0

                    commits.append(commit_info)
                    pbar.update(1)

                page += 1
                time.sleep(0.5)  # 避免请求过快

            except Exception as e:
                print(f"\n❌ 获取失败: {e}")
                break

        pbar.close()
        return commits

    def get_issues(self, owner, repo, max_issues=500):
        """获取仓库的issues"""
        issues = []
        page = 1
        per_page = 100

        url = f"{self.base_url}/repos/{owner}/{repo}/issues"
        params = {
            'state': 'all',
            'page': page,
            'per_page': per_page,
            'sort': 'created',
            'direction': 'desc'
        }

        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()

            for issue in response.json()[:max_issues]:
                if 'pull_request' not in issue:  # 排除PR，只保留issue
                    issues.append({
                        'repo': f"{owner}/{repo}",
                        'number': issue['number'],
                        'title': issue['title'][:100],
                        'state': issue['state'],
                        'created_at': issue['created_at'],
                        'closed_at': issue.get('closed_at'),
                        'comments': issue['comments'],
                        'user': issue['user']['login']
                    })

        except Exception as e:
            print(f"获取issues失败: {e}")

        return issues

    def save_data(self, data, filename):
        """保存数据到JSON文件"""
        filepath = os.path.join(config.RESULTS_DIR, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"✅ 数据已保存: {filepath}")
        return filepath


def main():
    """主函数：采集所有配置的仓库数据"""
    collector = GitHubDataCollector()

    # 如果没有GitHub token，提醒用户
    if not config.GITHUB_TOKEN:
        print("⚠️  未设置GitHub Token，API速率限制较严格")
        print("   建议访问 https://github.com/settings/tokens 生成token\n")

    all_commits = []

    for repo in config.REPOSITORIES:
        print(f"\n{'=' * 50}")
        print(f"开始分析: {repo['owner']}/{repo['name']} - {repo['description']}")
        print(f"{'=' * 50}")

        # 获取提交历史
        commits = collector.get_commits(repo['owner'], repo['name'], config.MAX_COMMITS)
        all_commits.extend(commits)

        # 保存单个仓库的数据
        collector.save_data(commits, f"{repo['owner']}_{repo['name']}_commits.json")

        # 获取issues（可选）
        if len(commits) > 0:
            issues = collector.get_issues(repo['owner'], repo['name'], 200)
            collector.save_data(issues, f"{repo['owner']}_{repo['name']}_issues.json")

        print(f"✅ 完成: 获取了 {len(commits)} 次提交")

    # 保存所有数据
    collector.save_data(all_commits, "all_repos_commits.json")
    print(f"\n🎉 数据采集完成！总共获取 {len(all_commits)} 次提交")

    return all_commits


if __name__ == "__main__":
    main()