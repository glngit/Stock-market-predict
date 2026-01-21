#!/bin/bash

echo "Creating virtual environment..."
python -m venv env_stock

echo ""
echo "Activating virtual environment..."
source env_stock/bin/activate

echo ""
echo "Installing dependencies..."
pip install -r requirements.txt --upgrade

echo ""
echo "Setup complete! Virtual environment 'env_stock' is ready."
echo ""
echo "To activate the environment in the future, run:"
echo "  source env_stock/bin/activate"
echo ""
echo "To run a stock analysis, use:"
echo "  python main.py TICKER [period]"
echo ""
echo "Examples:"
echo "  python main.py AAPL"
echo "  python main.py MSFT 5y"
