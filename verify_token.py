#!/usr/bin/env python3
"""
GitHub Token 验证工具
帮助用户验证Token是否有效
"""

import requests
import sys
import os
from typing import Dict, Optional

def verify_github_token(token: str) -> Dict:
    """验证GitHub Token的有效性"""
    print(f"正在验证Token: {token[:10]}...")

    headers = {
        'Authorization': f'token {token}',
        'Accept': 'application/vnd.github.v3+json',
        'User-Agent': 'GitHub-Token-Verifier'
    }

    try:
        # 测试1：验证用户身份
        user_response = requests.get('https://api.github.com/user', headers=headers)

        # 测试2：检查API限制
        rate_response = requests.get('https://api.github.com/rate_limit', headers=headers)

        results = {
            'token_valid': False,
            'user_info': None,
            'rate_limit': None,
            'scopes': [],
            'error': None
        }

        # 检查用户验证
        if user_response.status_code == 200:
            results['token_valid'] = True
            results['user_info'] = user_response.json()

            # 获取Token权限范围
            scopes_header = user_response.headers.get('X-OAuth-Scopes', '')
            results['scopes'] = [scope.strip() for scope in scopes_header.split(',') if scope.strip()]

            print("✅ Token验证成功！")
            print(f"   用户: {results['user_info']['login']}")
            print(f"   权限: {', '.join(results['scopes']) if results['scopes'] else '无特殊权限'}")

        elif user_response.status_code == 401:
            results['error'] = 'Token无效或已过期'
            print("❌ Token验证失败：Token无效或已过期")

        elif user_response.status_code == 403:
            results['error'] = 'Token被限制或权限不足'
            print("❌ Token验证失败：Token被限制或权限不足")

        else:
            results['error'] = f'未知错误: {user_response.status_code}'
            print(f"❌ Token验证失败：HTTP {user_response.status_code}")

        # 检查API限制
        if rate_response.status_code == 200:
            rate_data = rate_response.json()
            results['rate_limit'] = rate_data['rate']

            print(f"   API限制: {rate_data['rate']['remaining']}/{rate_data['rate']['limit']}")
            print(f"   重置时间: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(rate_data['rate']['reset']))}")

            # 判断用户类型
            if rate_data['rate']['limit'] == 5000:
                print("   用户类型: ✅ 认证用户 (5000次/小时)")
            elif rate_data['rate']['limit'] == 60:
                print("   用户类型: ⚠️  匿名用户 (60次/小时)")
            else:
                print(f"   用户类型: 特殊限制 ({rate_data['rate']['limit']}次/小时)")

        return results

    except requests.exceptions.RequestException as e:
        print(f"❌ 网络请求失败: {e}")
        return {
            'token_valid': False,
            'error': f'网络请求失败: {e}'
        }
    except Exception as e:
        print(f"❌ 验证过程出错: {e}")
        return {
            'token_valid': False,
            'error': f'验证过程出错: {e}'
        }

def check_token_permissions(token: str) -> None:
    """检查Token的具体权限"""
    print("\n📋 权限详细检查:")

    headers = {
        'Authorization': f'token {token}',
        'Accept': 'application/vnd.github.v3+json'
    }

    # 检查仓库访问权限
    try:
        # 测试访问公开仓库
        repo_response = requests.get(
            'https://api.github.com/repos/octocat/Hello-World',
            headers=headers
        )

        if repo_response.status_code == 200:
            print("✅ 公开仓库访问权限: 正常")
        else:
            print(f"❌ 公开仓库访问权限: 失败 ({repo_response.status_code})")

    except Exception as e:
        print(f"❌ 仓库权限检查失败: {e}")

    # 检查用户列表访问权限
    try:
        users_response = requests.get(
            'https://api.github.com/users/octocat',
            headers=headers
        )

        if users_response.status_code == 200:
            print("✅ 用户信息公开访问: 正常")
        else:
            print(f"❌ 用户信息访问: 失败 ({users_response.status_code})")

    except Exception as e:
        print(f"❌ 用户信息检查失败: {e}")

def test_analysis_capability(token: str, test_username: str = 'octocat') -> None:
    """测试完整的分析能力"""
    print(f"\n🧪 测试分析能力（用户: {test_username}）:")

    headers = {
        'Authorization': f'token {token}',
        'Accept': 'application/vnd.github.v3+json'
    }

    try:
        # 1. 获取用户信息
        print("1. 获取用户信息...")
        user_response = requests.get(f'https://api.github.com/users/{test_username}', headers=headers)

        if user_response.status_code == 200:
            user_data = user_response.json()
            print(f"   ✅ 成功 - 用户: {user_data['login']}, 项目数: {user_data['public_repos']}")
        else:
            print(f"   ❌ 失败 - {user_response.status_code}")
            return

        # 2. 获取仓库列表
        print("2. 获取仓库列表...")
        repos_response = requests.get(
            f'https://api.github.com/users/{test_username}/repos',
            headers=headers,
            params={'per_page': 5, 'sort': 'updated'}
        )

        if repos_response.status_code == 200:
            repos_data = repos_response.json()
            print(f"   ✅ 成功 - 获取到 {len(repos_data)} 个仓库")

            if repos_data:
                repo = repos_data[0]
                print(f"   📁 最新仓库: {repo['name']} ({repo['stargazers_count']} stars)")
        else:
            print(f"   ❌ 失败 - {repos_response.status_code}")

        # 3. 获取仓库详情
        if repos_data:
            print("3. 获取仓库详情...")
            repo_name = repos_data[0]['name']
            repo_detail_response = requests.get(
                f'https://api.github.com/repos/{test_username}/{repo_name}',
                headers=headers
            )

            if repo_detail_response.status_code == 200:
                repo_detail = repo_detail_response.json()
                print(f"   ✅ 成功 - 大小: {repo_detail['size']}KB, Forks: {repo_detail['forks_count']}")
            else:
                print(f"   ❌ 失败 - {repo_detail_response.status_code}")

        print("\n✅ 分析能力测试完成！Token可以正常使用。")

    except Exception as e:
        print(f"❌ 分析能力测试失败: {e}")

def main():
    """主函数"""
    import time

    print("🔑 GitHub Token 验证工具")
    print("=" * 50)

    # 获取Token
    token = None

    # 方法1：命令行参数
    if len(sys.argv) > 1:
        token = sys.argv[1]
        print(f"使用命令行提供的Token: {token[:10]}...")

    # 方法2：环境变量
    elif os.getenv('GITHUB_TOKEN'):
        token = os.getenv('GITHUB_TOKEN')
        print(f"使用环境变量GITHUB_TOKEN: {token[:10]}...")

    # 方法3：手动输入
    else:
        print("未发现Token，请输入你的GitHub Token:")
        print("（Token格式类似: ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx）")
        token = input("Token: ").strip()

    if not token:
        print("❌ 未提供Token")
        return

    # 基本验证
    if not token.startswith('ghp_') and not token.startswith('github_pat_'):
        print("⚠️  警告: Token格式可能不正确")
        print("   个人访问Token通常以 'ghp_' 开头")
        print("   GitHub App Token通常以 'github_pat_' 开头")
        response = input("是否继续验证？(y/n): ")
        if response.lower() != 'y':
            return

    # 执行验证
    print(f"\n🔍 开始验证Token...")
    results = verify_github_token(token)

    # 详细检查
    if results['token_valid']:
        print("\n" + "="*50)
        print("进行详细权限检查...")

        # 权限检查
        check_token_permissions(token)

        # 分析能力测试
        test_analysis_capability(token)

        # 最终建议
        print("\n" + "="*50)
        print("🎯 配置建议:")

        if results['rate_limit'] and results['rate_limit']['limit'] == 5000:
            print("✅ 你的Token配置正确！可以享受5000次/小时的API限制")
        else:
            print("⚠️  API限制较低，确认Token已正确配置")

        if results['scopes']:
            print(f"✅ 已配置的权限: {', '.join(results['scopes'])}")
            if 'public_repo' in results['scopes']:
                print("✅ 具备公开仓库访问权限，可以正常分析项目")
            else:
                print("⚠️  缺少public_repo权限，可能无法完整分析项目")

        # 保存建议
        print(f"\n💾 保存Token的方法:")
        print(f"方法1 - 环境变量:")
        print(f'  export GITHUB_TOKEN="{token}"')
        print(f"方法2 - 配置文件:")
        print(f"  编辑 config_personal.py，设置 github_token = '{token}'")

    else:
        print(f"\n❌ Token验证失败")
        if results['error']:
            print(f"错误信息: {results['error']}")

        print(f"\n🔧 解决建议:")
        print("1. 检查Token是否正确复制")
        print("2. 确认Token没有过期")
        print("3. 重新生成新的Token")
        print("4. 访问: https://github.com/settings/tokens")

if __name__ == '__main__':
    main()