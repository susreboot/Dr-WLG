#!/bin/bash
# save.sh ROOM "message"   Commits one finished room: its script, its baked files and exactly the textures it uses. Then pushes the current branch.
cd "$(dirname "$0")/../.."; set -e
python3 - "$1" <<'P' | xargs -0 git add --
import json, sys
r = sys.argv[1]; j = json.load(open(f'assets/rooms/{r}/room.json'))
print('\0'.join([f'tools/rooms/{r}.py', f'assets/rooms/{r}', *sorted({'assets/textures/' + v for m in j['materials'].values() for k, v in m.items() if k in ('d', 'n', 'r')})]), end='')
P
git commit -q -m "$2"; git push -u origin "$(git branch --show-current)"
