"""Constrain both installation profiles to the dedicated 120 GiB GPT entry."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
header = root / 'drivers/ShengUfs/RootLayout.h'
marker = 'unixnu GPT geometry mismatch'
if sys.argv[1:] == ['prepare']:
    code = header.read_text()
    wanted = 'static const char wanted[] = "userdata";'
    before = '  gRootDiagnostic.first = layout->userdataFirst;'
    if code.count(wanted) != 1 or code.count(before) != 1:
        raise SystemExit('Unexpected UFS root selector')
    code = code.replace('"userdata"', '"unixnu"').replace('userdata partition', 'unixnu partition').replace('userdata first block', 'unixnu first block')
    code = code.replace(before, '''  if (layout->userdataFirst != 32549632ULL || layout->userdataLast != 64006911ULL) {
    *why = "unixnu GPT geometry mismatch";
    return false;
  }
''' + before)
    header.write_text(code)
elif sys.argv[1:] == ['verify']:
    kernel = root.parent / 'UniXNU/out/sheng/macos-27.3-26C5035r/sheng_macos/kernel/kernel.macho'
    data = kernel.read_bytes()
    if (marker.encode() not in data or b'no unixnu partition' not in data
            or b'duplicate unixnu partition' not in data
            or b'no userdata partition' in data or b'duplicate userdata partition' in data):
        raise SystemExit('Kernel does not have the expected dual-system selector')
    print('Verified unixnu selector and LBA guard in kernel')
else:
    raise SystemExit('Expected prepare or verify')
