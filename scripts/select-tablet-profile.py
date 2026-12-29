"""Select a tablet profile in the disposable Actions checkout, after the host tests."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
board = root / "board.toml"
display = root / "scripts/build-gop-legacy-display-27.py"
data = board.read_text()
code = display.read_text()
start = '"kernel_args" = ["dpu-layers=1", '
pen = '"touch-pen=4", '
if sys.argv[1:] == ["rotation"]:
    if data.count(start) != 1 or pen in data:
        raise SystemExit("Expected unmodified rotation profile")
    data = data.replace(start, start + pen)
elif sys.argv[1:] == ["multilayer"]:
    if data.count(start + pen) != 1:
        raise SystemExit("Expected the rotation build first")
    data = data.replace(start + pen, '"kernel_args" = [' + pen)
    for mark in ('"partially-occluded-display" = 0', 'dyld_shared_cache_arm64e.03,6fcd28c,', 'dyld_shared_cache_arm64e.03,6fcd7b4,'):
        if data.count(mark) != 1:
            raise SystemExit("Rotation marker mismatch: " + mark)
        data = "".join(line for line in data.splitlines(keepends=True) if mark not in line)
    marker = "if MACOS:\n    # Route B1 Phase R0:"
    if code.count(marker) != 1:
        raise SystemExit("Rotation build hook mismatch")
    first = code.index(marker)
    last = code.index("\n", code.index("    print('R0 display:", first))
    display.write_text(code[:first] + code[last:])
else:
    raise SystemExit("Expected rotation or multilayer")
board.write_text(data)
