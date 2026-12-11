# Security Policy

## Supported versions

Security fixes are applied to the current default branch.

## Reporting a vulnerability

Please do not publish credentials, personal data, or exploitable vulnerability details in a public issue. Use GitHub's private vulnerability reporting feature if it is enabled for this repository. Otherwise, contact the repository owner privately and include:

- A concise description and potential impact.
- Steps to reproduce in a safe test environment.
- A suggested mitigation, if known.

Allow time for investigation and a fix before public disclosure.

## Deployment checklist

- Set `APP_ENV=production`.
- Configure a unique `JWT_SECRET` with at least 32 characters.
- Configure a unique administrator username and a strong password of at least 12 characters.
- Store secrets outside source control.
- Serve the application behind HTTPS.
- Add login/API rate limiting, monitoring, backups and a retention policy before processing real complaints.
- Restrict database and deployment access to authorized operators.
