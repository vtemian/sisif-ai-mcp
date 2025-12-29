# Publishing Guide

This guide covers how to publish the Sisif MCP Server to make it available for public use.

## 📦 Publishing Platforms

### 1. PyPI (Python Package Index)

PyPI is the primary distribution platform for Python packages.

#### Setup

1. **Create PyPI account**:
   - Go to [pypi.org](https://pypi.org/account/register/)
   - Create an account
   - Enable 2FA for security

2. **Create API token**:
   - Go to Account Settings → API tokens
   - Create a new token with scope "Entire account"
   - Save the token securely

3. **Install publishing tools**:
```bash
pip install build twine
```

#### Manual Publishing

```bash
# 1. Update version in pyproject.toml
# 2. Update CHANGELOG.md
# 3. Build the package
python -m build

# 4. Check the package
twine check dist/*

# 5. Upload to PyPI
twine upload dist/*
```

#### Automated Publishing (Recommended)

The repository includes GitHub Actions for automated publishing:

1. **Set up secrets in GitHub**:
   - Go to repository → Settings → Secrets and variables → Actions
   - Add `PYPI_API_TOKEN` with your PyPI token

2. **Create a release**:
   - Go to GitHub → Releases → Create a new release
   - Tag: `v0.1.0` (follow semantic versioning)
   - Title: `Release v0.1.0`
   - Description: Copy from CHANGELOG.md
   - Publish release

3. **Automatic deployment**:
   - GitHub Actions will automatically build and publish to PyPI
   - Check the Actions tab for deployment status

### 2. GitHub Repository

#### Setup

1. **Create repository**:
```bash
# Create new repository on GitHub: sisif-ai/mcp-server
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/sisif-ai/mcp-server.git
git push -u origin main
```

2. **Repository settings**:
   - Add description: "MCP server for Sisif AI Video Generation API"
   - Add topics: `mcp`, `ai`, `video`, `generation`, `claude`, `anthropic`
   - Enable Issues and Discussions
   - Set up branch protection for `main`

3. **Documentation**:
   - Ensure README.md is comprehensive
   - Add Wiki pages for detailed documentation
   - Set up GitHub Pages for documentation site

### 3. Model Context Protocol Registry

#### MCP Registry Submission

The MCP Registry is the official directory for MCP servers.

1. **Prepare submission**:
   - Ensure package is published on PyPI
   - Verify all documentation is complete
   - Test with multiple MCP clients

2. **Registry format**:
Create `mcp-registry-entry.json`:
```json
{
  "name": "sisif-mcp-server",
  "displayName": "Sisif AI Video Generator",
  "description": "Generate AI videos from text prompts using the Sisif AI API",
  "author": "Sisif AI",
  "homepage": "https://sisif.ai",
  "repository": "https://github.com/sisif-ai/mcp-server",
  "license": "MIT",
  "installation": {
    "pip": "sisif-mcp-server"
  },
  "configuration": {
    "command": "sisif-mcp-server",
    "environment": {
      "SISIF_API_KEY": {
        "description": "Your Sisif AI API key",
        "required": true,
        "secret": true
      }
    }
  },
  "capabilities": [
    "video-generation",
    "api-integration",
    "content-creation"
  ],
  "tags": ["ai", "video", "generation", "multimedia", "content"],
  "categories": ["Content Creation", "AI Tools"]
}
```

3. **Submit to registry**:
   - Fork the MCP Registry repository
   - Add your entry to the registry
   - Submit a pull request

## 🚀 Release Process

### Version Management

Follow [Semantic Versioning](https://semver.org/):

- **Major** (X.0.0): Breaking API changes
- **Minor** (0.X.0): New features, backward compatible
- **Patch** (0.0.X): Bug fixes, backward compatible

### Release Checklist

- [ ] Update version in `pyproject.toml`
- [ ] Update `CHANGELOG.md` with new features/fixes
- [ ] Run full test suite: `make test`
- [ ] Test with real API integration
- [ ] Update documentation if needed
- [ ] Create git tag: `git tag v0.X.0`
- [ ] Push tag: `git push origin v0.X.0`
- [ ] Create GitHub release
- [ ] Verify PyPI publication
- [ ] Update MCP registry entry (if needed)
- [ ] Announce release

### Pre-release Testing

```bash
# Test installation from TestPyPI
pip install --index-url https://test.pypi.org/simple/ sisif-mcp-server

# Test with different Python versions
tox

# Test with different MCP clients
# - Claude Desktop
# - VS Code with MCP extension
# - Custom MCP client
```

## 📢 Marketing and Distribution

### 1. Community Outreach

- **MCP Community**:
  - Announce on MCP Discord/forums
  - Share in MCP GitHub discussions
  - Write blog post about the integration

- **AI/Video Communities**:
  - Post on relevant Reddit communities
  - Share on Twitter/X with relevant hashtags
  - Write tutorial articles

### 2. Documentation Sites

- **Product Hunt**: Launch the MCP server
- **GitHub Awesome Lists**: Submit to awesome-mcp lists
- **Developer Blogs**: Write integration tutorials

### 3. SEO and Discovery

- **Keywords**: Optimize for "MCP server", "Claude video generation", "AI video API"
- **GitHub Topics**: Use relevant topics for discoverability
- **Package Keywords**: Optimize PyPI keywords

## 🔒 Security Considerations

### API Key Management

- Never commit API keys to repository
- Use environment variables for sensitive data
- Provide clear documentation on secure key storage
- Implement key validation and error handling

### Package Security

- Enable security alerts on GitHub
- Use dependabot for dependency updates
- Regular security audits with `safety` and `bandit`
- Sign releases with GPG keys

## 📊 Analytics and Monitoring

### Package Usage

- Monitor PyPI download statistics
- Track GitHub repository statistics
- Monitor user feedback and issues

### User Support

- Set up issue templates for bug reports
- Create discussion forums for questions
- Provide clear documentation and examples
- Maintain responsive support channels

## 🔄 Maintenance

### Regular Updates

- Monthly dependency updates
- Quarterly security reviews
- API compatibility checks
- Documentation updates
- Community engagement

### Long-term Support

- Maintain backward compatibility
- Provide migration guides for breaking changes
- Support multiple Python versions
- Regular performance optimizations

## 📞 Support Channels

- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: Community questions
- **Email**: hello@sisif.ai for direct support
- **Documentation**: Comprehensive guides and examples

---

Following this guide will ensure your MCP server reaches the widest possible audience and provides a great experience for users!