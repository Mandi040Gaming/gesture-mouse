"""Build PyInstaller and expose actionable failure output as CI annotations."""
import subprocess
import sys

result = subprocess.run([sys.executable, '-m', 'PyInstaller', '--noconfirm', 'packaging/GestureMouse.spec'],
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                        errors='replace')
print(result.stdout)
if result.returncode:
    for line in result.stdout.splitlines()[-30:]:
        print('::error::' + line.replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A'))
    sys.exit(result.returncode)
