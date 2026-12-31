# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/2.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-31

### Added

- MCP server at `/mcp`, with a `ping` tool that confirms the server answers.
- `/health` route that reports whether the server reaches the database.
- API key required on every request.
- Check of the settings at startup: time zone, database address and API key.
- Container image that runs the server on AWS Lambda.
- Terraform configuration for the database, the Lambda function, the public address and the cost alert.

[Unreleased]: https://github.com/Ang-m4/personal-assistant/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Ang-m4/personal-assistant/releases/tag/v0.1.0
