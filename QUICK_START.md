# 🚀 Quick Start Guide

## 1. Get GitHub Token (Recommended)

Visit: https://github.com/settings/tokens

Generate a token with scopes: `public_repo`, `read:user`

## 2. Configure Token

```bash
# Option 1: Environment variable
export GITHUB_TOKEN="your_token_here"

# Option 2: Configuration file
cp config_personal.py.template config_personal.py
# Edit config_personal.py with your token
```

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## 4. Start Analyzing

```bash
# Basic analysis
python github_analyzer.py username

# AI enhanced analysis
python llm_enhanced_analyzer.py username

# Optimized batch analysis
python optimized_analyzer.py username
```

## 5. Verify Setup

```bash
# Check if token is working
python verify_token.py YOUR_TOKEN
```

## 📊 Performance Boost

| Feature | Without Token | With Token | Improvement |
|---------|---------------|------------|-------------|
| API Limit | 60/hour | 5000/hour | **83x** |
| Batch Size | 1-2 users | 50+ users | **25x** |
| Wait Time | High | Minimal | **Better** |

## 🎯 Next Steps

1. **Test with your username**: `python optimized_analyzer.py your_username`
2. **Try batch analysis**: `python optimized_analyzer.py user1 user2 user3`
3. **Generate rankings**: Add `--ranking` flag
4. **Explore AI features**: Use `llm_enhanced_analyzer.py`

## 🔧 Troubleshooting

- **Token issues**: Run `python verify_token.py YOUR_TOKEN`
- **API limits**: Check with `--batch-size` and `--delay` parameters
- **LLM errors**: Ensure OpenRouter key is configured for AI features

---

**Ready to analyze?** Start with: `python optimized_analyzer.py octocat` 🚀