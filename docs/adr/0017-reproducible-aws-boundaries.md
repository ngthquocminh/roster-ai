# Reproducible AWS process and data boundaries (AD-17)

When hosted on AWS, the SPA is served from private S3 through CloudFront, the API and worker are separate Fargate services, and RDS is private. Everything is provisioned by Terraform with short-lived deploy credentials, encryption in transit and at rest, and least-privilege roles. This is a practice deployment on the `epic-6/*` branches; nothing on `main` depends on it.
