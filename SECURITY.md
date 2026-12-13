# Security policy

Report suspected vulnerabilities privately using the repository's Security tab if private vulnerability reporting is available. If it is not, use the maintainer's public profile contact channel to request a private reporting route without disclosing vulnerability details. Do not post secrets, private HTML, exploitable details or customer data in issues or discussions.

The latest stable release is the intended maintenance target; older releases may not receive fixes. No response-time guarantee is implied.

The CLI is a static metadata heuristic, not a sanitizer, HTML5 parser, browser sandbox or comprehensive security scanner. Run on intended files using a trusted environment. Reports may contain filesystem paths. The composite action is Linux-only, needs no secrets or write permissions, and must be pinned to a reviewed commit. Do not execute unreviewed workflow code with privileged tokens.
