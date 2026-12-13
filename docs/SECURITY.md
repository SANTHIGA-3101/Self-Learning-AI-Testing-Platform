# Security notes

This is a local educational MVP, not a production-grade hostile-code execution service.

Before exposing it to users:
- Execute each project in a disposable container or VM with no network access.
- Run as a non-root user; enforce CPU, memory, process, disk and wall-clock limits.
- Mount source read-only and place generated tests/output on a separate writable mount.
- Add authentication, authorization, CSRF protection, audit logs and per-user quotas.
- Scan archives for symlinks, decompression bombs and malware; enforce file-count and compression-ratio limits.
- Do not expose environment secrets to the test process.
- Use a queue and worker isolation for concurrent jobs.
- Keep model calls opt-in; redact credentials and private data before sending code to any LLM.
- Review suggested patches manually; never auto-apply to production.
