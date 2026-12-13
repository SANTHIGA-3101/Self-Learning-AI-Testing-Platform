# Architecture

```text
Browser dashboard
      |
      v
FastAPI upload/API layer
      |
      +--> Safe ZIP validation and workspace extraction
      |
      +--> Static analyzer (AST + rule checks)
      |
      +--> Test generator (public-function smoke tests)
      |
      +--> Controlled test runner (opt-in, timeout)
      |
      +--> JSON quality report
```

The analyzer identifies syntax errors, unfinished code, risky dynamic execution, possible hard-coded credentials, bare exception handlers, long lines, repeated lines and large functions. It also inventories project files and Python imports.

The optional LLM layer is deliberately an adapter point rather than a hard-coded external API call. A production deployment should use an approved model, redact secrets, obtain consent, and treat model output as advisory.
