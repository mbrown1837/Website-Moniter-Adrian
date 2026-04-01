# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added
- Comprehensive README.md with detailed documentation
- Quick Start Guide for rapid deployment
- Environment variable fallback support (non-prefixed variables)
- Improved configuration loading with proper cache management

### Fixed
- **Critical**: SMTP credentials not showing in production deployment
  - Fixed config cache logic in `src/config_loader.py`
  - Production config now loads correctly in Docker environments
  - Environment-specific configuration properly detected
- SMTP port configuration updated from 465 (SSL) to 587 (TLS)
- Configuration priority: environment variables now properly override YAML files

### Changed
- Updated SMTP configuration to use modern TLS (port 587) instead of legacy SSL (port 465)
- Improved environment detection for Docker deployments
- Enhanced configuration documentation with examples

---

## [1.0.0] - 2024-03-31

### Added
- Initial release of Website Monitoring System
- Visual regression testing with Playwright
- Blur detection for images and screenshots
- Comprehensive web crawler with broken link detection
- SEO meta tag analysis
- Performance monitoring with Google PageSpeed integration
- Email notification system with HTML templates
- Interactive web dashboard with real-time updates
- Robust background scheduler with persistent queue
- SQLite database with WAL mode for reliability
- Docker and Docker Compose support
- Dokploy deployment configuration
- Bulk website import functionality
- Manual check queue system
- SSL certificate monitoring
- Configurable check intervals per website
- Historical data tracking and reporting
- Export functionality (CSV/JSON)

### Features

#### Monitoring Capabilities
- **Uptime Monitoring**: Real-time availability checks
- **Visual Monitoring**: Screenshot comparison with baseline
- **Content Monitoring**: HTML structure and text change detection
- **SEO Monitoring**: Meta tags, titles, descriptions validation
- **Link Monitoring**: Broken link detection (internal and external)
- **Performance Monitoring**: Response time and PageSpeed metrics
- **SSL Monitoring**: Certificate validation and expiry tracking
- **Blur Detection**: Automatic detection of blurry images

#### Dashboard Features
- Website management (add, edit, delete)
- Real-time status overview
- Check history with detailed results
- Visual comparison reports
- Broken link reports
- Performance trend charts
- Settings management
- Email notification configuration

#### Technical Features
- Environment-based configuration (development/production)
- YAML configuration with environment variable overrides
- Persistent scheduler state across restarts
- Concurrent check processing (configurable workers)
- Retry logic with exponential backoff
- Queue-based manual checks
- WebSocket support for real-time updates
- RESTful API endpoints
- Comprehensive logging system

### Configuration
- YAML-based configuration files
- Environment variable support with `WEBSITE_MONITOR_` prefix
- Fallback support for non-prefixed environment variables
- Separate development and production configurations
- Configurable thresholds for all check types
- SMTP configuration for email alerts
- Crawler settings (depth, robots.txt, user agent)
- Performance monitoring settings

### Deployment
- Docker support with optimized Dockerfile
- Docker Compose configuration
- Dokploy deployment ready
- Systemd service configuration
- Production startup scripts
- Volume management for persistent data
- Health check endpoints

### Documentation
- Comprehensive README with installation guide
- Quick Start Guide for rapid deployment
- Dokploy deployment guide
- Email configuration guide
- Bulk import guide
- Manual checks guide
- Environment setup guide
- Troubleshooting documentation
- API documentation

### Scripts
- Bulk website import script
- Email configuration test script
- Environment verification script
- Database migration scripts
- Cleanup utilities

---

## Version History

### Version Numbering

This project uses [Semantic Versioning](https://semver.org/):
- **MAJOR** version for incompatible API changes
- **MINOR** version for new functionality in a backward compatible manner
- **PATCH** version for backward compatible bug fixes

### Release Notes

#### v1.0.0 - Initial Release
First stable release with complete monitoring functionality, web dashboard, and deployment support.

---

## Upgrade Guide

### From Development to v1.0.0

If you're upgrading from a development version:

1. **Backup your data**:
   ```bash
   cp data/website_monitor.db data/website_monitor.db.backup
   ```

2. **Pull latest changes**:
   ```bash
   git pull origin main
   ```

3. **Update dependencies**:
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

4. **Update configuration**:
   - Review `config/config.production.yaml`
   - Update SMTP settings if needed
   - Verify environment variables

5. **Restart application**:
   ```bash
   # Docker
   docker-compose down && docker-compose up -d
   
   # Local
   python src/app.py
   ```

### Configuration Changes

#### SMTP Configuration (v1.0.0)

**Old (SSL - Port 465)**:
```yaml
smtp_port: 465
smtp_use_tls: false
smtp_use_ssl: true
```

**New (TLS - Port 587)**:
```yaml
smtp_port: 587
smtp_use_tls: true
smtp_use_ssl: false
```

**Action Required**: Update your SMTP configuration to use port 587 with TLS for better compatibility.

---

## Breaking Changes

### v1.0.0
- None (initial release)

---

## Deprecations

### v1.0.0
- None (initial release)

---

## Security Updates

### v1.0.0
- Secure password handling in configuration
- Environment variable support for sensitive data
- HTTPS enforcement for production deployments
- SQL injection prevention with parameterized queries
- XSS protection in web dashboard
- CSRF protection for form submissions

---

## Known Issues

### v1.0.0
- None reported

---

## Roadmap

### Planned Features

#### v1.1.0 (Q2 2024)
- [ ] Multi-user support with authentication
- [ ] Role-based access control (RBAC)
- [ ] Custom alert rules and thresholds
- [ ] Webhook notifications (Slack, Discord, Teams)
- [ ] Mobile app for iOS and Android
- [ ] Advanced reporting with PDF export
- [ ] API rate limiting and authentication
- [ ] Database backup automation

#### v1.2.0 (Q3 2024)
- [ ] Machine learning for anomaly detection
- [ ] Predictive analytics for performance trends
- [ ] Custom dashboard widgets
- [ ] Integration with monitoring tools (Grafana, Prometheus)
- [ ] Multi-language support (i18n)
- [ ] Dark mode for dashboard
- [ ] Advanced filtering and search
- [ ] Bulk operations for websites

#### v2.0.0 (Q4 2024)
- [ ] Distributed monitoring with multiple agents
- [ ] Geographic monitoring from multiple locations
- [ ] Advanced visual regression with AI
- [ ] Custom check plugins
- [ ] GraphQL API
- [ ] Real-time collaboration features
- [ ] Advanced analytics dashboard
- [ ] Enterprise features (SSO, LDAP, audit logs)

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on how to contribute to this project.

---

## Support

For questions, issues, or feature requests:

- 📖 [Documentation](README.md)
- 🐛 [Issue Tracker](https://github.com/yourusername/website-monitoring-system/issues)
- 💬 [Discussions](https://github.com/yourusername/website-monitoring-system/discussions)
- 📧 Email: support@example.com

---

**Last Updated**: 2024-03-31
