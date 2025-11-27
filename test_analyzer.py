#!/usr/bin/env python3
"""
GitHub Analyzer 测试脚本
测试核心功能的正确性
"""

import unittest
from unittest.mock import Mock, patch
import json
from datetime import datetime, timezone
from github_analyzer import GitHubAnalyzer, RepositoryStats, UserStats

class TestGitHubAnalyzer(unittest.TestCase):
    """测试GitHub分析器"""

    def setUp(self):
        """测试前的设置"""
        self.analyzer = GitHubAnalyzer()

    def test_repository_stats_creation(self):
        """测试RepositoryStats创建"""
        stats = RepositoryStats(
            name="test-repo",
            stars=100,
            forks=20,
            watchers=30,
            issues=5,
            language="Python",
            size_kb=1024,
            created_at="2023-01-01T00:00:00Z",
            updated_at="2023-12-01T00:00:00Z",
            has_readme=True,
            has_license=True,
            has_tests=True,
            has_actions=False,
            commit_count=50,
            contributor_count=5
        )

        self.assertEqual(stats.name, "test-repo")
        self.assertEqual(stats.stars, 100)
        self.assertEqual(stats.language, "Python")
        self.assertTrue(stats.has_readme)

    def test_calculate_repository_score(self):
        """测试仓库评分计算"""
        stats = RepositoryStats(
            name="test-repo",
            stars=500,  # 应该得到12分
            forks=50,   # 应该得到7分
            watchers=100,
            issues=10,
            language="Python",  # 应该得到10分
            size_kb=2000,  # 应该得到8分
            created_at="2023-01-01T00:00:00Z",
            updated_at=datetime.now(timezone.utc).isoformat(),  # 最近更新，8分
            has_readme=True,  # 10分
            has_license=True,  # 8分
            has_tests=True,  # 7分
            has_actions=True,  # 5分
            commit_count=30,  # 5分
            contributor_count=8  # 3分
        )

        score = self.analyzer.calculate_repository_score(stats)

        # 预期分数: 12+7+8+8+10+10+8+7+5+3+8+10 = 96分
        self.assertGreaterEqual(score, 90)
        self.assertLessEqual(score, 100)

    def test_calculate_score_with_minimal_repo(self):
        """测试最小项目的评分"""
        stats = RepositoryStats(
            name="minimal-repo",
            stars=0,
            forks=0,
            watchers=0,
            issues=0,
            language=None,
            size_kb=10,
            created_at="2023-01-01T00:00:00Z",
            updated_at="2023-01-01T00:00:00Z",
            has_readme=False,
            has_license=False,
            has_tests=False,
            has_actions=False,
            commit_count=0,
            contributor_count=1
        )

        score = self.analyzer.calculate_repository_score(stats)

        # 最小项目也应该有基础分数
        self.assertGreater(score, 0)
        self.assertLessEqual(score, 30)  # 应该很低

    def test_calculate_score_with_excellent_repo(self):
        """测试优秀项目的评分"""
        stats = RepositoryStats(
            name="excellent-repo",
            stars=2000,  # 15分
            forks=200,   # 10分
            watchers=500,
            issues=20,
            language="Python",  # 10分
            size_kb=15000,  # 15分
            created_at="2020-01-01T00:00:00Z",
            updated_at=datetime.now(timezone.utc).isoformat(),  # 8分
            has_readme=True,  # 10分
            has_license=True,  # 8分
            has_tests=True,  # 7分
            has_actions=True,  # 5分
            commit_count=100,  # 7分
            contributor_count=20  # 5分
        )

        score = self.analyzer.calculate_repository_score(stats)

        # 优秀项目应该接近满分
        self.assertGreaterEqual(score, 95)
        self.assertLessEqual(score, 100)

    @patch('requests.get')
    def test_get_user_info_success(self, mock_get):
        """测试成功获取用户信息"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'login': 'testuser',
            'followers': 100,
            'following': 50,
            'public_repos': 10,
            'created_at': '2020-01-01T00:00:00Z',
            'bio': 'Test user',
            'location': 'Test City',
            'company': 'Test Company'
        }
        mock_get.return_value = mock_response

        user_info = self.analyzer.get_user_info('testuser')

        self.assertIsNotNone(user_info)
        self.assertEqual(user_info['login'], 'testuser')
        self.assertEqual(user_info['followers'], 100)

    @patch('requests.get')
    def test_get_user_info_not_found(self, mock_get):
        """测试用户不存在的情况"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        user_info = self.analyzer.get_user_info('nonexistentuser')

        self.assertIsNone(user_info)

    @patch('requests.get')
    def test_check_rate_limit(self, mock_get):
        """测试API限制检查"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'rate': {
                'limit': 60,
                'remaining': 30,
                'reset': 1234567890
            }
        }
        mock_get.return_value = mock_response

        rate_info = self.analyzer.check_rate_limit()

        self.assertEqual(rate_info['remaining'], 30)
        self.assertEqual(rate_info['limit'], 60)

    def test_grade_levels(self):
        """测试等级评定"""
        from config import GRADE_LEVELS

        # 测试各个分数段的等级
        test_scores = [
            (95, "S级 (卓越)"),
            (85, "A级 (优秀)"),
            (75, "B级 (良好)"),
            (65, "C级 (及格)"),
            (55, "D级 (需改进)")
        ]

        for score, expected_grade in test_scores:
            # 找到对应的等级
            grade = None
            for threshold, grade_name, _, _ in GRADE_LEVELS:
                if score >= threshold:
                    grade = grade_name
                    break

            self.assertEqual(grade, expected_grade)

    def test_file_checks(self):
        """测试文件检查配置"""
        from config import FILE_CHECKS

        # 确保配置不为空
        self.assertIn('readme', FILE_CHECKS)
        self.assertIn('license', FILE_CHECKS)
        self.assertIn('tests', FILE_CHECKS)
        self.assertIn('cicd', FILE_CHECKS)

        # 确保有具体的文件路径
        self.assertGreater(len(FILE_CHECKS['readme']), 0)
        self.assertGreater(len(FILE_CHECKS['license']), 0)

    def test_scoring_weights(self):
        """测试评分权重配置"""
        from config import SCORING_WEIGHTS

        # 确保权重总和为100
        total_weight = sum(SCORING_WEIGHTS.values())
        self.assertEqual(total_weight, 100)

        # 确保所有必要的权重都存在
        expected_keys = [
            'stars', 'forks', 'activity', 'documentation',
            'license', 'tests', 'cicd', 'contributors', 'size', 'language'
        ]
        for key in expected_keys:
            self.assertIn(key, SCORING_WEIGHTS)

    def test_popular_languages(self):
        """测试流行编程语言列表"""
        from config import POPULAR_LANGUAGES

        # 确保包含主流语言
        expected_languages = ['Python', 'JavaScript', 'Java', 'Go', 'Rust']
        for lang in expected_languages:
            self.assertIn(lang, POPULAR_LANGUAGES)

    def test_rate_limit_config(self):
        """测试API限制配置"""
        from config import RATE_LIMIT

        # 确保配置合理
        self.assertIn('anonymous', RATE_LIMIT)
        self.assertIn('authenticated', RATE_LIMIT)
        self.assertIn('buffer', RATE_LIMIT)

        # 认证用户的限制应该更高
        self.assertGreater(RATE_LIMIT['authenticated'], RATE_LIMIT['anonymous'])

    def test_analysis_limits(self):
        """测试分析限制配置"""
        from config import ANALYSIS_LIMITS

        # 确保所有限制都是正数
        for key, value in ANALYSIS_LIMITS.items():
            if key != 'cache_duration':
                self.assertGreater(value, 0)

class TestIntegration(unittest.TestCase):
    """集成测试"""

    def setUp(self):
        """设置集成测试"""
        self.analyzer = GitHubAnalyzer()

    @unittest.skipIf(True, "需要网络连接和API调用")
    def test_real_user_analysis(self):
        """测试真实用户分析（跳过，需要网络）"""
        username = "octocat"

        analysis = self.analyzer.analyze_user(username)

        self.assertIsNotNone(analysis)
        self.assertIn('user_info', analysis)
        self.assertIn('repositories', analysis)
        self.assertIn('summary', analysis)

        # 验证摘要信息
        summary = analysis['summary']
        self.assertIn('total_repos', summary)
        self.assertIn('total_stars', summary)
        self.assertIn('average_score', summary)

        # 验证仓库列表
        repositories = analysis['repositories']
        self.assertIsInstance(repositories, list)
        if repositories:
            first_repo = repositories[0]
            self.assertIn('stats', first_repo)
            self.assertIn('score', first_repo)

    def test_report_generation(self):
        """测试报告生成"""
        # 创建模拟分析数据
        mock_analysis = {
            'user_info': {
                'login': 'testuser',
                'followers': 100,
                'following': 50,
                'public_repos': 5,
                'created_at': '2020-01-01T00:00:00Z',
                'bio': 'Test bio',
                'location': 'Test City',
                'company': 'Test Company'
            },
            'repositories': [
                {
                    'stats': RepositoryStats(
                        name="test-repo-1",
                        stars=100,
                        forks=20,
                        watchers=30,
                        issues=5,
                        language="Python",
                        size_kb=1024,
                        created_at="2023-01-01T00:00:00Z",
                        updated_at="2023-12-01T00:00:00Z",
                        has_readme=True,
                        has_license=True,
                        has_tests=True,
                        has_actions=False,
                        commit_count=50,
                        contributor_count=5
                    ),
                    'score': 85.5
                }
            ],
            'summary': {
                'total_repos': 1,
                'total_stars': 100,
                'total_forks': 20,
                'average_score': 85.5,
                'median_score': 85.5,
                'highest_score': 85.5,
                'lowest_score': 85.5,
                'top_languages': [('Python', 1)]
            }
        }

        # 生成报告
        report = self.analyzer.generate_user_report(mock_analysis)

        # 验证报告内容
        self.assertIn('testuser', report)
        self.assertIn('GitHub 用户分析报告', report)
        self.assertIn('基本信息', report)
        self.assertIn('项目统计', report)
        self.assertIn('技术栈分析', report)
        self.assertIn('项目质量分析', report)
        self.assertIn('综合评分', report)
        self.assertIn('改进建议', report)

    def test_ranking_generation(self):
        """测试排行榜生成"""
        # 创建模拟的多用户数据
        user_analyses = {
            'user1': {
                'user_info': {'login': 'user1'},
                'summary': {
                    'total_repos': 5,
                    'total_stars': 500,
                    'average_score': 85.0,
                    'top_languages': [('Python', 3), ('JavaScript', 2)]
                }
            },
            'user2': {
                'user_info': {'login': 'user2'},
                'summary': {
                    'total_repos': 3,
                    'total_stars': 300,
                    'average_score': 75.0,
                    'top_languages': [('Java', 2), ('Python', 1)]
                }
            }
        }

        ranking_report = self.analyzer.generate_ranking_report(user_analyses)

        # 验证排行榜内容
        self.assertIn('GitHub 用户排行榜', ranking_report)
        self.assertIn('user1', ranking_report)
        self.assertIn('user2', ranking_report)
        self.assertIn('85.0/100', ranking_report)
        self.assertIn('75.0/100', ranking_report)

    def test_empty_user_analyses(self):
        """测试空用户数据的情况"""
        ranking_report = self.analyzer.generate_ranking_report({})
        self.assertIn('暂无用户数据', ranking_report)

def run_tests():
    """运行所有测试"""
    # 创建测试套件
    test_suite = unittest.TestSuite()

    # 添加测试类
    test_suite.addTest(unittest.makeSuite(TestGitHubAnalyzer))
    test_suite.addTest(unittest.makeSuite(TestIntegration))

    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)

    return result.wasSuccessful()

if __name__ == '__main__':
    success = run_tests()
    exit(0 if success else 1)