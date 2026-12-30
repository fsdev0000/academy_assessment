# Team Assessment Overview

Local demo using Python 3.10+ with SQLite and a modern browser. No packages, cloud services or build step required.

## Run

Open the academy_assessment_bilal folder in VS Code. In its terminal run

    python3 -m backend.server

Open http://127.0.0.1:8000 in Chrome. Use that exact address because the server checks the host. Paste one of the access codes printed in the terminal. Sign out before switching accounts.

| Terminal label | Expected result |
| --- | --- |
| Product Design | Alex Morgan sees eight completions. Research Ethics is still in progress and stays hidden. |
| Engineering | Sam Chen sees only Leo Park’s Secure Coding completion. |
| Employee | Access denied. |

Press Ctrl+C to stop. Each start generates new codes and resets the sample data and sessions. Keep codes private. Anyone with the terminal output can use the demo accounts.

## Test

From the same folder run

    python3 -m unittest -v

The four tests use a separate temporary HTTP server. They verify team isolation and completed status, rejected query parameters, authentication and role checks, and session revocation on logout.

For a manual check, sign in as Product Design and open http://127.0.0.1:8000/api/assessments?teamId=2 in another tab. Expect HTTP 400 with an error and no records.

See [HANDOVER.md](HANDOVER.md) for the API, design and AI proposal.
