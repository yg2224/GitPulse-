"""
GitHub Analyzer 配置文件
"""

import os
from typing import Dict, List

# GitHub API 配置
GITHUB_API_BASE_URL = "https://api.github.com"

# 评分权重配置
SCORING_WEIGHTS = {
    # 基础评分权重 (40分)
    'stars': 15,
    'forks': 10,
    'activity': 15,  # 包含更新频率和提交次数

    # 质量评分权重 (35分)
    'documentation': 10,  # README
    'license': 8,
    'tests': 7,
    'cicd': 5,  # GitHub Actions
    'contributors': 5,

    # 规模评分权重 (15分)
    'size': 15,

    # 技术评分权重 (10分)
    'language': 10,
}

# 评分阈值配置
SCORING_THRESHOLDS = {
    'stars': [
        (1000, 15), (500, 12), (100, 8), (50, 5), (10, 3), (0, 1)
    ],
    'forks': [
        (100, 10), (50, 7), (20, 5), (5, 3), (0, 1)
    ],
    'commits': [
        (50, 7), (20, 5), (10, 3), (5, 2), (0, 1)
    ],
    'contributors': [
        (10, 5), (5, 3), (2, 2), (0, 1)
    ],
    'size_kb': [
        (10000, 15), (5000, 12), (1000, 8), (500, 5), (100, 3), (0, 1)
    ],
    'days_since_update': [
        (7, 8), (30, 6), (90, 4), (365, 2), (float('inf'), 2)
    ]
}

# 流行编程语言列表
POPULAR_LANGUAGES = [
    'Python', 'JavaScript', 'TypeScript', 'Java', 'Go',
    'Rust', 'C++', 'C#', 'PHP', 'Ruby', 'Swift', 'Kotlin'
]

# API 限制配置
RATE_LIMIT = {
    'anonymous': 60,      # 匿名用户每小时限制
    'authenticated': 5000, # 认证用户每小时限制
    'buffer': 5,          # 保留的API调用缓冲
}

# 分析限制配置
ANALYSIS_LIMITS = {
    'max_repos_per_user': 100,      # 每个用户最多分析项目数
    'max_commits_per_repo': 50,     # 每个项目最多获取提交数
    'max_contributors_per_repo': 100, # 每个项目最多获取贡献者数
    'cache_duration': 3600,         # 缓存持续时间（秒）
}

# 输出格式配置
OUTPUT_FORMATS = {
    'text': {
        'extension': '.md',
        'encoding': 'utf-8'
    },
    'json': {
        'extension': '.json',
        'encoding': 'utf-8',
        'ensure_ascii': False,
        'indent': 2
    }
}

# 等级评定配置
GRADE_LEVELS = [
    (90, "S级 (卓越)", "项目质量极高，在GitHub社区具有重要影响力", "🥇"),
    (80, "A级 (优秀)", "项目质量优秀，具有良好的开发实践", "🥈"),
    (70, "B级 (良好)", "项目质量良好，有一定的技术深度", "🥉"),
    (60, "C级 (及格)", "项目质量一般，需要改进的地方较多", "📈"),
    (0, "D级 (需改进)", "项目质量需要大幅提升", "📉")
]

# 文件检查配置
FILE_CHECKS = {
    'readme': ['README.md', 'README.rst', 'README.txt', 'README'],
    'license': ['LICENSE', 'LICENSE.md', 'LICENSE.txt', 'COPYING'],
    'tests': ['test', 'tests', 'spec', '__tests__'],
    'cicd': ['.github/workflows', '.travis.yml', '.circleci']
}

# 默认配置
def get_default_config() -> Dict:
    """获取默认配置"""
    return {
        'github_token': os.getenv('GITHUB_TOKEN'),
        'api_base_url': GITHUB_API_BASE_URL,
        'scoring_weights': SCORING_WEIGHTS,
        'scoring_thresholds': SCORING_THRESHOLDS,
        'popular_languages': POPULAR_LANGUAGES,
        'rate_limit': RATE_LIMIT,
        'analysis_limits': ANALYSIS_LIMITS,
        'output_formats': OUTPUT_FORMATS,
        'grade_levels': GRADE_LEVELS,
        'file_checks': FILE_CHECKS,
        'timeout': 30,  # 请求超时时间
        'retry_count': 3,  # 重试次数
        'retry_delay': 1,  # 重试延迟（秒）
    }

# 环境变量配置
def load_config_from_env() -> Dict:
    """从环境变量加载配置"""
    config = get_default_config()

    # API配置
    if os.getenv('GITHUB_API_BASE_URL'):
        config['api_base_url'] = os.getenv('GITHUB_API_BASE_URL')

    # 分析限制
    if os.getenv('MAX_REPOS_PER_USER'):
        config['analysis_limits']['max_repos_per_user'] = int(os.getenv('MAX_REPOS_PER_USER'))

    # 超时配置
    if os.getenv('REQUEST_TIMEOUT'):
        config['timeout'] = int(os.getenv('REQUEST_TIMEOUT'))

    if os.getenv('RETRY_COUNT'):
        config['retry_count'] = int(os.getenv('RETRY_COUNT'))

    return config