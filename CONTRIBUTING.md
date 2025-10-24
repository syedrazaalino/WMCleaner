# Contributing to WMCleaner

Thank you for your interest in contributing to WMCleaner! This document provides guidelines for contributing to the project.

## 🚀 Getting Started

### Development Setup

1. **Fork the repository**
   - Click the "Fork" button on the GitHub repository page
   - Clone your fork to your local machine

2. **Clone your fork**
   ```bash
   git clone https://github.com/YOUR_USERNAME/WMCleaner.git
   cd WMCleaner
   ```

3. **Install dependencies**
   ```bash
   # Using uv (recommended)
   uv sync
   
   # Or using pip
   pip install -r requirements.txt
   ```

4. **Activate virtual environment**
   ```bash
   # Windows
   .venv\Scripts\activate
   
   # Linux/Mac
   source .venv/bin/activate
   ```

5. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

## 📝 Development Guidelines

### Code Style
- Follow **PEP 8** Python style guidelines
- Use **type hints** for function parameters and return values
- Add **docstrings** for all functions and classes
- Keep lines under 100 characters when possible

### Code Structure
- Place new features in appropriate modules
- Update tests for new functionality
- Update documentation for new features
- Follow the existing project structure

### Testing
- Write tests for new features
- Ensure all existing tests pass
- Add integration tests for complex features
- Test with different video formats and sizes

## 🔧 Making Changes

### 1. Feature Development
- Start with a clear understanding of the problem
- Design the solution before coding
- Implement incrementally
- Test frequently during development

### 2. Bug Fixes
- Reproduce the bug with a minimal example
- Write a test that demonstrates the bug
- Fix the bug
- Ensure the test passes

### 3. Documentation
- Update README.md for user-facing changes
- Add docstrings for new functions
- Update API documentation if applicable
- Include examples for new features

## 🧪 Testing

### Running Tests
```bash
# Run all tests
python -m pytest

# Run specific test file
python -m pytest tests/test_detector.py

# Run with coverage
python -m pytest --cov=sorawm
```

### Test Requirements
- All tests must pass before submitting PR
- New features require corresponding tests
- Bug fixes require regression tests
- Performance improvements need benchmarks

## 📋 Pull Request Process

### Before Submitting
1. **Update documentation** for any new features
2. **Add tests** for new functionality
3. **Ensure all tests pass**
4. **Update CHANGELOG.md** if applicable
5. **Test with different video formats**

### PR Description Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Performance improvement
- [ ] Documentation update
- [ ] Code refactoring

## Testing
- [ ] Tests pass
- [ ] Manual testing completed
- [ ] Performance tested

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
```

### Review Process
1. **Automated checks** must pass
2. **Code review** by maintainers
3. **Testing** on different environments
4. **Documentation** review
5. **Performance** evaluation

## 🐛 Reporting Issues

### Bug Reports
Use the bug report template and include:
- **Description** of the issue
- **Steps to reproduce**
- **Expected behavior**
- **Actual behavior**
- **Environment details**
- **Screenshots/videos** if applicable

### Feature Requests
Use the feature request template and include:
- **Problem description**
- **Proposed solution**
- **Alternatives considered**
- **Additional context**

## 🏗️ Project Structure

```
WMCleaner/
├── sorawm/                    # Core library
│   ├── core.py               # Main SoraWM class
│   ├── watermark_detector.py # Detection logic
│   ├── watermark_cleaner.py  # Removal logic
│   └── utils/                # Utility functions
├── tests/                    # Test files
├── docs/                     # Documentation
├── examples/                 # Example scripts
└── scripts/                  # Development scripts
```

## 🎯 Areas for Contribution

### High Priority
- **Performance optimization** for large videos
- **GPU acceleration** support
- **Batch processing** capabilities
- **Additional video formats** support

### Medium Priority
- **Web interface** improvements
- **API enhancements**
- **Documentation** improvements
- **Test coverage** expansion

### Low Priority
- **Code refactoring**
- **Style improvements**
- **Minor bug fixes**
- **Documentation updates**

## 📚 Resources

### Documentation
- [README.md](README.md) - Project overview
- [API Documentation](docs/api.md) - API reference
- [Examples](examples/) - Usage examples

### External Resources
- [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner) - Original project
- [IOPaint](https://github.com/Sanster/IOPaint) - LAMA implementation
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) - YOLO framework

## 🤝 Community Guidelines

### Code of Conduct
- Be respectful and inclusive
- Provide constructive feedback
- Help others learn and grow
- Follow the golden rule

### Communication
- Use clear, descriptive commit messages
- Provide context in PR descriptions
- Ask questions when unsure
- Share knowledge and insights

## 📞 Getting Help

- **Issues**: Use GitHub Issues for bug reports and feature requests
- **Discussions**: Use GitHub Discussions for questions and ideas
- **Email**: Contact maintainers for sensitive issues
- **Documentation**: Check existing docs first

## 🏆 Recognition

Contributors will be recognized in:
- **CONTRIBUTORS.md** file
- **Release notes** for significant contributions
- **GitHub contributors** page
- **Project acknowledgments**

Thank you for contributing to WMCleaner! 🎉
