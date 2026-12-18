@echo off
setlocal
cd /d "%~dp0.."
set "PY=%CD%\.venv-next\Scripts\python.exe"
if not exist "%PY%" (
  echo Create .venv-next first using py -3 -m venv .venv-next
  exit /b 1
)
"%PY%" -m pip install -r mazinga_next\requirements-build.txt || exit /b 1
"%PY%" -m unittest discover -s mazinga_next -p "test_*.py" || exit /b 1
"%PY%" -m mazinga_next.main --smoke || exit /b 1
"%PY%" mazinga_next\build_icon.py || exit /b 1
"%PY%" -m PyInstaller --noconfirm --clean --distpath mazinga_next\dist-next --workpath mazinga_next\build-next mazinga_next\Mazinga3000Next.spec || exit /b 1
start "" /wait "%CD%\mazinga_next\dist-next\Mazinga3000Next\Mazinga3000Next.exe" --smoke
if errorlevel 1 exit /b 1
echo Build and smoke test complete: mazinga_next\dist-next\Mazinga3000Next
exit /b 0
