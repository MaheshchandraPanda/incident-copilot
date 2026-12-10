"""Allow `python -m incident_copilot ...`.

This form runs through the Python interpreter itself instead of the generated
`incident-copilot.exe` launcher, which Windows Application Control may block.
"""

from incident_copilot.cli import main

raise SystemExit(main())
