@echo off
echo Creating virtual environment...
python -m venv env_stock

echo.
echo Activating virtual environment...
call env_stock\Scripts\activate.bat

echo.
echo Installing dependencies...
pip install -r requirements.txt --upgrade

echo.
echo Setup complete! Virtual environment 'env_stock' is ready.
echo.
echo To activate the environment in the future, run:
echo   env_stock\Scripts\activate.bat
echo.
echo To run a stock analysis, use:
echo   python main.py TICKER [period]
echo.
echo Example:
echo   python main.py AAPL
echo   python main.py MSFT 5y
echo.
pause
