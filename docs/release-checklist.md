# Release checklist

Before public distribution:

- Owner approves license and reviews source, dependencies and repository history for secrets.
- Run unit tests and CLI smoke test on a clean environment.
- Install optional dashboard and run upload/export tests.
- Validate MT5 historical download on Windows with a demo terminal.
- Replay real, timestamp-aligned XAUUSD bars and quotes; report dates, costs, trades and drawdown.
- Independently review API security before public deployment.
- Publish only with owner authorization; verify package name and repository settings.

Live order submission is deliberately absent from this research preview. Do not use it as an automated trading system.
