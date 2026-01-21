"""
Export prediction results to CSV for charting software integration.
"""

import csv
from datetime import datetime
from main import StockPredictionSystem

def export_to_csv(ticker, filename=None):
    """
    Run analysis and export results to CSV.
    
    Args:
        ticker: Stock symbol (e.g., 'RELIANCE.NS')
        filename: Output CSV filename (auto-generated if None)
    """
    
    if filename is None:
        filename = f"{ticker.replace('.', '_')}_prediction_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    # Run analysis
    print(f"Analyzing {ticker}...")
    system = StockPredictionSystem(ticker, period='10y')
    results = system.run_analysis(verbose=False)
    
    if not results:
        print(f"❌ Failed to analyze {ticker}")
        return
    
    # Extract data
    r = results
    rt = r['risk_targets']
    ra = r['risk_analysis']
    pred = r['prediction']
    trend = r['trend']
    momentum = r['momentum']
    sentiment = r['sentiment']
    
    # Create CSV data
    data = {
        'Timestamp': datetime.now().isoformat(),
        'Ticker': r['ticker'],
        'Current_Price': f"${r['current_price']:.2f}",
        'Prediction': pred['direction'],
        'Confidence': f"{pred['combined_confidence']:.1f}%",
        'Entry_Price': f"${rt['entry_price']:.2f}",
        'Stop_Loss': f"${rt['stop_loss']:.2f}",
        'Target_1': f"${rt['target_1']:.2f}",
        'Target_2': f"${rt['target_2']:.2f}",
        'RR_Ratio': f"{rt['reward_risk_ratio_1']}:1",
        'Trade_Quality': ra['trade_quality'],
        'Trend': trend['trend'],
        'RSI': f"{momentum['rsi']:.1f}",
        'Sentiment': sentiment['overall_sentiment'],
        'Volume_Trend': sentiment['volume_analysis']['volume_trend'],
    }
    
    # Write to CSV
    try:
        with open(filename, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=data.keys())
            writer.writeheader()
            writer.writerow(data)
        
        print(f"✅ Results exported to: {filename}")
        print(f"\nData exported:")
        for key, value in data.items():
            print(f"  {key}: {value}")
            
    except Exception as e:
        print(f"❌ Error exporting to CSV: {str(e)}")


def batch_export(tickers, output_file='all_predictions.csv'):
    """
    Export predictions for multiple stocks to single CSV.
    
    Args:
        tickers: List of stock symbols
        output_file: Output CSV filename
    """
    
    all_data = []
    
    for ticker in tickers:
        print(f"\nAnalyzing {ticker}...")
        try:
            system = StockPredictionSystem(ticker, period='10y')
            results = system.run_analysis(verbose=False)
            
            if not results:
                print(f"⚠️  Skipped {ticker}")
                continue
            
            r = results
            rt = r['risk_targets']
            ra = r['risk_analysis']
            pred = r['prediction']
            
            row = {
                'Timestamp': datetime.now().isoformat(),
                'Ticker': ticker,
                'Price': r['current_price'],
                'Prediction': pred['direction'],
                'Confidence': pred['combined_confidence'],
                'Entry': rt['entry_price'],
                'StopLoss': rt['stop_loss'],
                'Target1': rt['target_1'],
                'Target2': rt['target_2'],
                'RRRatio': rt['reward_risk_ratio_1'],
                'Quality': ra['trade_quality'],
            }
            
            all_data.append(row)
            print(f"✅ {ticker} added")
            
        except Exception as e:
            print(f"❌ Error with {ticker}: {str(e)}")
    
    # Write all data to CSV
    if all_data:
        try:
            with open(output_file, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=all_data[0].keys())
                writer.writeheader()
                writer.writerows(all_data)
            
            print(f"\n✅ All results exported to: {output_file}")
            
        except Exception as e:
            print(f"❌ Error writing CSV: {str(e)}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        ticker = sys.argv[1]
        export_to_csv(ticker)
    else:
        # Example: Export multiple stocks
        stocks = ['RELIANCE.NS', 'TCS.NS', 'INFY.NS']
        batch_export(stocks)
