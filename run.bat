@echo off
setlocal
pushd "%~dp0" || exit /b 1
if "%~1"=="test" (
    py -3 -X utf8 -m unittest discover -s tests -v
) else if "%~1"=="check" (
    py -3 -X utf8 -m scripts.check_style
) else if "%~1"=="demo" (
    if not exist out mkdir out
    py -3 -X utf8 -m src.uvm examples/spec.csv out/spec.bin --test
) else (
    py -3 -X utf8 -m src.uvm %*
)
set "result=%errorlevel%"
popd
exit /b %result%
