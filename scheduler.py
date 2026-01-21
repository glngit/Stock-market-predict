"""
Scheduler for continuous predictions.
Run predictions at regular intervals and track results over time.
"""

import schedule
import time
from datetime import datetime
from export_results import batch_export, export_to_csv
import os

# Configuration
WATCH_LIST = ['RELIANCE.NS', 'TCS.NS', 'INFY.NS', 'WIPRO.NS']
OUTPUT_DIR = 'prediction_history'
UPDATE_INTERVAL = 60  # minutes

# Create output directory
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)


def run_predictions():
    """Run predictions for all stocks in watch list."""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = os.path.join(OUTPUT_DIR, f'predictions_{timestamp}.csv')
    
    print(f"\n{'='*70}")
    print(f"Running predictions at {datetime.now()}")
    print(f"{'='*70}\n")
    
    batch_export(WATCH_LIST, output_file)
    print(f"✅ Predictions saved to {output_file}\n")


def schedule_daily(hour=9, minute=15):
    """Schedule predictions at specific time daily (9:15 AM IST for market open)."""
    schedule.every().day.at(f"{hour:02d}:{minute:02d}").do(run_predictions)
    print(f"✅ Scheduled daily predictions at {hour:02d}:{minute:02d}\n")


def start_scheduler():
    """Start the scheduler."""
    print(f"{'='*70}")
    print("PREDICTION SCHEDULER STARTED")
    print(f"{'='*70}")
    print(f"Watch List: {', '.join(WATCH_LIST)}")
    print(f"Update Interval: Every {UPDATE_INTERVAL} minutes")
    print(f"Output Directory: {OUTPUT_DIR}\n")
    
    # Schedule at market open (9:15 AM IST)
    schedule_daily(9, 15)
    
    # Run every X minutes as backup
    schedule.every(UPDATE_INTERVAL).minutes.do(run_predictions)
    
    # Keep scheduler running
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute


if __name__ == "__main__":
    try:
        # Run once immediately
        run_predictions()
        
        # Start scheduler
        start_scheduler()
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Scheduler stopped by user")
