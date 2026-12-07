@echo off
setlocal
pushd "%~dp0" || exit /b 1
if "%~1"=="test" (
    py -3 -X utf8 -m unittest discover -s tests -v
) else if "%~1"=="check" (
    py -3 -X utf8 -m scripts.check_style
) else if "%~1"=="demo" (
    if not exist out mkdir out
    for %%n in (squares mixed zeros) do (
        py -3 -X utf8 -m src.uvm assemble examples/vector-%%n.csv out/%%n.bin
        if errorlevel 1 exit /b 1
        py -3 -X utf8 -m src.uvm run out/%%n.bin out/%%n.csv --range 100:104
        if errorlevel 1 exit /b 1
        type out\%%n.csv
    )
) else (
    py -3 -X utf8 -m src.uvm %*
)
set "result=%errorlevel%"
popd
exit /b %result%
