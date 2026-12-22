## Architecture

The repository follows a strict layered architecture. Read `ARCHITECTURE.md` before making structural changes.

Architecture rules are mechanically enforced by:

    ./scripts/check-architecture.sh

Do not bypass or weaken architectural checks. If an architectural check fails, fix the dependency violation rather than disabling the check.
