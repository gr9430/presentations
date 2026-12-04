import sys
from pathlib import Path
import os; sys.path.insert(0, os.environ.get("PEEPER_CODE", os.path.expanduser("~/Documents/peeper")))
from peeper.server import make_server
from peeper.workspace import Workspace
ws = Workspace(Path(sys.argv[1]))
server, token, url = make_server(ws, port=0, projects_root=Path(sys.argv[1]) / "_projects", last_file=Path(sys.argv[1]) / "_last")
print(url, flush=True)
server.serve_forever()
