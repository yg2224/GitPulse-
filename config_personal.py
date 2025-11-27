"""
个人配置文件 - 请填入你的GitHub密钥
"""

import os
from typing import Dict

# 个人配置 - 请修改这里
PERSONAL_CONFIG = {
    # GitHub Token - 请在这里填入你的GitHub Token
    'github_token': os.getenv('GITHUB_TOKEN', ''),  # 从环境变量读取或手动填入

    # OpenRouter配置 - 可自定义
    'openrouter_key': os.getenv('OPENROUTER_API_KEY', ''),

    # 模型配置
    'default_model': 'x-ai/grok-4.1-fast:free',
    'reasoning_model': 'x-ai/grok-4.1-fast:free',

    # API配置
    'github_api_base': 'https://api.github.com',
    'openrouter_base': 'https://openrouter.ai/api/v1',

    # 分析限制配置
    'max_repos_per_user': 100,      # 每个用户最多分析项目数
    'max_commits_per_repo': 100,    # 每个项目最多获取提交数
    'api_retry_count': 3,           # API重试次数
    'api_retry_delay': 1,           # 重试延迟（秒）

    # LLM调用限制
    'llm_max_tokens': 2000,         # LLM最大token数
    'llm_temperature': 0.3,         # LLM温度参数
}

def get_personal_config() -> Dict:
    """获取个人配置"""
    config = PERSONAL_CONFIG.copy()

    # 检查GitHub Token
    if not config['github_token']:
        print("⚠️  警告: 未配置GitHub Token")
        print("请设置环境变量: export GITHUB_TOKEN='your_token_here'")
        print("或者直接在config_personal.py中修改PERSONAL_CONFIG")

    return config

def setup_github_token(token: str):
    """设置GitHub Token"""
    PERSONAL_CONFIG['github_token'] = token
    print(f"✅ GitHub Token已设置: {token[:10]}...")

def check_api_limits():
    """检查API限制状态"""
    config = get_personal_config()

    print("🔍 API配置检查:")
    print(f"GitHub Token: {'✅ 已配置' if config['github_token'] else '❌ 未配置'}")
    print(f"OpenRouter Key: {'✅ 已配置' if config['openrouter_key'] else '❌ 未配置'}")

    if config['github_token']:
        print(f"GitHub API限制: 5000次/小时 (认证用户)")
    else:
        print(f"GitHub API限制: 60次/小时 (匿名用户)")

    print(f"OpenRouter模型: {config['default_model']}")

if __name__ == '__main__':
    check_api_limits()