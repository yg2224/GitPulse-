# 📁 Project Structure

## Core Files
```
github-analyzer/
├── github_analyzer.py          # Main analyzer (traditional)
├── llm_enhanced_analyzer.py    # AI-enhanced analyzer
├── optimized_analyzer.py       # Optimized batch analyzer
├── api_manager.py              # API rate limit management
├── config.py                   # Configuration settings
├── config_personal.py.template # Personal config template
├── requirements.txt            # Python dependencies
├── LICENSE                     # MIT License
└── README.md                   # Main documentation
```

## Utility Files
```
├── demo.py                     # Feature demonstrations
├── examples.py                 # Usage examples
├── test_analyzer.py           # Unit and integration tests
├── verify_token.py            # Token validation tool
└── QUICK_START.md             # Quick start guide
```

## Key Features by File

### 🎯 github_analyzer.py
- Basic GitHub repository analysis
- Multi-dimensional scoring system
- User profiling and ranking
- Traditional analysis without AI

### 🤖 llm_enhanced_analyzer.py
- AI-powered technical assessment
- Intelligent project analysis
- Trend prediction capabilities
- Career guidance suggestions

### ⚡ optimized_analyzer.py
- Smart API rate limit management
- Batch processing optimization
- Error recovery mechanisms
- Large-scale analysis support

### 🔧 api_manager.py
- GitHub API limit optimization (60 → 5000/hour)
- Intelligent batch processing
- Usage statistics and monitoring
- Retry mechanisms

## 🚀 Usage Hierarchy

1. **Quick Start**: `python optimized_analyzer.py username`
2. **AI Analysis**: `python llm_enhanced_analyzer.py username`
3. **Traditional**: `python github_analyzer.py username`
4. **Batch Mode**: Add `--ranking` for multiple users
5. **Verification**: `python verify_token.py YOUR_TOKEN`

## 📊 Performance

| Feature | Without Token | With Token | Improvement |
|---------|---------------|------------|-------------|
| API Limit | 60/hour | 5000/hour | **83x** |
| Batch Size | 1-2 users | 50+ users | **25x** |
| Wait Time | High | Minimal | **Better** |
| AI Features | ❌ | ✅ | **Available** |

## 🔑 Configuration

1. **Get Token**: https://github.com/settings/tokens
2. **Configure**: Copy `config_personal.py.template` to `config_personal.py`
3. **Verify**: Run `python verify_token.py YOUR_TOKEN`
4. **Analyze**: Start with any analyzer script

## 🎯 Next Steps

1. **Test**: `python optimized_analyzer.py octocat`
2. **Configure**: Set up your GitHub token
3. **Analyze**: Try with your username
4. **Scale**: Batch analyze multiple users
5. **Enhance**: Use AI features for deeper insights

---

**Ready to analyze?** Choose your analyzer and start exploring! 🚀

For detailed documentation, see [README.md](README.md) and [QUICK_START.md](QUICK_START.md).