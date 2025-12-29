# Contributing to Sisif MCP Server

Thank you for your interest in contributing to the Sisif MCP Server! This document provides guidelines and information for contributors.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [Testing](#testing)
- [Submitting Changes](#submitting-changes)
- [Style Guidelines](#style-guidelines)
- [Release Process](#release-process)

## 📜 Code of Conduct

By participating in this project, you agree to abide by our Code of Conduct. Please be respectful and constructive in all interactions.

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- Git
- pip or uv for package management

### Development Setup

1. **Fork and clone the repository**:
```bash
git clone https://github.com/YOUR_USERNAME/mcp-server.git
cd mcp-server
```

2. **Create a virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install development dependencies**:
```bash
pip install -e ".[dev]"
```

4. **Set up environment variables**:
```bash
cp .env.example .env
# Edit .env with your API key for testing
```

5. **Verify installation**:
```bash
make test
```

## 🔄 Making Changes

### Branch Naming

- Features: `feature/description-of-feature`
- Bug fixes: `fix/description-of-fix`
- Documentation: `docs/description-of-change`
- Refactoring: `refactor/description-of-change`

### Commit Messages

Follow conventional commit format:

```
type(scope): description

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Adding or modifying tests
- `chore`: Maintenance tasks

Examples:
```
feat(client): add retry logic for failed requests
fix(server): handle missing video_id parameter properly  
docs(readme): update installation instructions
test(client): add tests for error handling
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
make test

# Run specific test file
pytest tests/test_client.py

# Run with coverage
make test-coverage
```

### Writing Tests

- Place tests in the `tests/` directory
- Use descriptive test names that explain what is being tested
- Follow the existing test patterns and structure
- Aim for good test coverage of new features

### Test Requirements

- All new features must include tests
- Bug fixes should include regression tests
- Tests should be independent and not rely on external services
- Use mocking for API calls in tests

## 📤 Submitting Changes

### Pull Request Process

1. **Update your branch**:
```bash
git checkout main
git pull upstream main
git checkout your-feature-branch
git rebase main
```

2. **Run the full test suite**:
```bash
make test
make lint
make format
```

3. **Create a pull request**:
   - Use a clear, descriptive title
   - Include a detailed description of changes
   - Reference any related issues
   - Add screenshots for UI changes (if applicable)

4. **Pull request template**:
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Code refactoring

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Tests added for new functionality
- [ ] Documentation updated
```

## 🎨 Style Guidelines

### Code Style

- **Formatting**: Use `black` for code formatting
- **Linting**: Use `mypy` for type checking
- **Import sorting**: Use `isort` for import organization
- **Line length**: 88 characters (black default)

### Python Guidelines

- Use type hints for all function parameters and return values
- Write descriptive docstrings for all public functions and classes
- Follow PEP 8 naming conventions
- Use `async/await` for asynchronous operations
- Handle errors gracefully with appropriate exception types

### Documentation

- Keep README.md up to date
- Update CHANGELOG.md for user-facing changes
- Add docstrings to all public APIs
- Include code examples in documentation

## 🚢 Release Process

### Version Numbering

We follow [Semantic Versioning](https://semver.org/):

- **Major** (X.0.0): Breaking changes
- **Minor** (0.X.0): New features, backwards compatible
- **Patch** (0.0.X): Bug fixes, backwards compatible

### Release Steps

1. Update version in `pyproject.toml`
2. Update `CHANGELOG.md` with new version
3. Create release commit: `chore: release v0.X.0`
4. Create git tag: `git tag v0.X.0`
5. Push changes and tag: `git push origin main --tags`
6. Create GitHub release
7. Automated PyPI publishing via GitHub Actions

## 🐛 Reporting Issues

### Bug Reports

Include:
- Python version and OS
- MCP server version
- Steps to reproduce
- Expected vs actual behavior
- Error messages and logs
- Environment variables (without sensitive data)

### Feature Requests

Include:
- Clear description of the feature
- Use case and motivation
- Proposed API or interface
- Alternative solutions considered

## 💡 Questions and Support

- **GitHub Discussions**: For questions and community support
- **GitHub Issues**: For bug reports and feature requests
- **Email**: hello@sisif.ai for direct support

## 🏆 Recognition

Contributors will be:
- Listed in the README acknowledgments
- Credited in release notes
- Invited to join the maintainer team (for significant contributions)

Thank you for contributing to Sisif MCP Server! 🎉