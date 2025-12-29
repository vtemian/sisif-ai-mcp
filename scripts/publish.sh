#!/bin/bash

# Sisif MCP Server Publishing Script
# This script automates the publishing process

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Helper functions
info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
    exit 1
}

# Check if we're in the right directory
if [ ! -f "pyproject.toml" ]; then
    error "pyproject.toml not found. Make sure you're in the project root directory."
fi

# Check if git is clean
if [ -n "$(git status --porcelain)" ]; then
    warning "Git working directory is not clean. Commit your changes first."
    git status --short
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Get current version
CURRENT_VERSION=$(python -c "import tomllib; print(tomllib.load(open('pyproject.toml', 'rb'))['project']['version'])")
info "Current version: $CURRENT_VERSION"

# Ask for new version
echo "Enter new version (current: $CURRENT_VERSION):"
read -p "Version: " NEW_VERSION

if [ -z "$NEW_VERSION" ]; then
    error "Version cannot be empty"
fi

# Validate version format (basic semver check)
if ! [[ $NEW_VERSION =~ ^[0-9]+\.[0-9]+\.[0-9]+(-[a-zA-Z0-9.-]+)?$ ]]; then
    error "Invalid version format. Use semantic versioning (e.g., 1.0.0)"
fi

info "Updating version to $NEW_VERSION"

# Update version in pyproject.toml
python -c "
import tomllib
import tomli_w

with open('pyproject.toml', 'rb') as f:
    config = tomllib.load(f)

config['project']['version'] = '$NEW_VERSION'

with open('pyproject.toml', 'wb') as f:
    tomli_w.dump(config, f)
"

# Update version in __init__.py
sed -i.bak "s/__version__ = \".*\"/__version__ = \"$NEW_VERSION\"/" sisif_mcp_server/__init__.py
rm sisif_mcp_server/__init__.py.bak

success "Version updated to $NEW_VERSION"

# Run tests
info "Running tests..."
if ! python -m pytest; then
    error "Tests failed. Fix the issues before publishing."
fi
success "Tests passed"

# Run linting
info "Running linting..."
if ! python -m mypy sisif_mcp_server/; then
    error "Type checking failed. Fix the issues before publishing."
fi
success "Type checking passed"

# Check code formatting
info "Checking code formatting..."
if ! python -m black --check sisif_mcp_server/ tests/; then
    error "Code formatting check failed. Run 'make format' to fix."
fi
success "Code formatting is correct"

# Build the package
info "Building package..."
rm -rf dist/ build/ *.egg-info/
python -m build
success "Package built successfully"

# Check the package
info "Checking package..."
python -m twine check dist/*
success "Package check passed"

# Ask for confirmation
echo
warning "Ready to publish version $NEW_VERSION"
echo "Files to be uploaded:"
ls -la dist/
echo
read -p "Proceed with publishing? (y/N): " -n 1 -r
echo

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    info "Publishing cancelled"
    exit 0
fi

# Commit version changes
info "Committing version changes..."
git add pyproject.toml sisif_mcp_server/__init__.py
git commit -m "chore: bump version to $NEW_VERSION"

# Create git tag
info "Creating git tag..."
git tag "v$NEW_VERSION"

# Push changes and tag
info "Pushing to GitHub..."
git push origin main
git push origin "v$NEW_VERSION"

# Upload to PyPI
info "Publishing to PyPI..."
if [ -n "$PYPI_TOKEN" ]; then
    python -m twine upload dist/* -u __token__ -p "$PYPI_TOKEN"
else
    python -m twine upload dist/*
fi

success "Successfully published version $NEW_VERSION to PyPI!"

# Create GitHub release
info "Creating GitHub release..."
gh release create "v$NEW_VERSION" \
    --title "Release v$NEW_VERSION" \
    --notes "See CHANGELOG.md for details" \
    --latest

success "GitHub release created!"

# Cleanup
rm -rf build/ *.egg-info/

echo
success "🎉 Publishing complete!"
echo
info "Next steps:"
echo "1. Update CHANGELOG.md with release notes"
echo "2. Announce the release on relevant platforms"
echo "3. Update documentation if needed"
echo "4. Monitor for user feedback and issues"