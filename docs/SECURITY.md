# Security Guidelines

## 🔒 Sensitive Data Management

### Environment Variables
- **NEVER** commit `.env` files to version control
- Use `.env.template` as a reference for required variables
- Store actual values in local `.env` files only

### API Keys and Credentials
The following information should NEVER be committed to Git:
- New Relic API keys (`NEWRELIC_API_KEY`)
- Azure Storage connection strings (`AZURE_STORAGE_CONNECTION_STRING`)
- Database passwords (`SQL_PASSWORD`)
- Webhook endpoints with authentication tokens

### Best Practices

#### 1. Local Development
```bash
# Copy template and fill in your values
cp .env.template .env
# Edit .env with your actual credentials (this file is gitignored)
```

#### 2. Production Deployment
- Use Azure Key Vault or similar secret management
- Set environment variables directly in Azure App Service
- Use managed identities where possible

#### 3. Git Hygiene
- Always review commits before pushing
- Use `git diff --cached` to check staged changes
- The `.gitignore` file protects common sensitive files

### Emergency Response
If sensitive data is accidentally committed:
1. **Immediately** rotate all exposed credentials
2. Remove sensitive data from Git history
3. Force push clean history
4. Update all systems with new credentials

### Monitoring
- Enable GitHub secret scanning
- Use tools like GitLeaks for local scanning
- Regular security audits of repository

## 📋 Security Checklist

- [ ] `.env` file is not tracked by Git
- [ ] All API keys are rotated regularly
- [ ] Production uses managed identities
- [ ] Database connections use minimal required permissions
- [ ] Webhook endpoints use HTTPS
- [ ] Logs don't contain sensitive information
- [ ] Error messages don't expose credentials