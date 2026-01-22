#!/usr/bin/env python3
"""
Quick Start Script for Prediction Tracking System
Run this to test and set up the tracking system.
"""

import os
import sys
from pathlib import Path


def print_header(text):
    """Print formatted header."""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70 + "\n")


def check_dependencies():
    """Check if required packages are installed."""
    print_header("CHECKING DEPENDENCIES")
    
    required_packages = {
        'pandas': 'pandas',
        'numpy': 'numpy',
        'sklearn': 'scikit-learn',
        'yfinance': 'yfinance',
    }
    
    missing = []
    for import_name, package_name in required_packages.items():
        try:
            __import__(import_name)
            print(f"✅ {package_name}")
        except ImportError:
            print(f"❌ {package_name} - MISSING")
            missing.append(package_name)
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print(f"\nInstall with:\n  pip install {' '.join(missing)}\n")
        return False
    
    print("\n✅ All dependencies installed!")
    return True


def create_directories():
    """Create necessary directories."""
    print_header("CREATING DIRECTORIES")
    
    directories = [
        'prediction_history',
    ]
    
    for dir_name in directories:
        Path(dir_name).mkdir(exist_ok=True)
        print(f"✅ Created/verified: {dir_name}/")
    
    print()


def test_system():
    """Test the tracking system."""
    print_header("TESTING PREDICTION TRACKING SYSTEM")
    
    try:
        from prediction_tracker import record_prediction, check_previous_predictions, \
                                       analyze_failed_predictions
        
        # Test 1: Record a test prediction
        print("Test 1: Recording a test prediction...")
        test_pred = record_prediction(
            ticker='TEST',
            prediction='BULLISH',
            current_price=100.00,
            target1=105.00,
            target2=110.00,
            stop_loss=95.00,
            confidence=65.0,
            reasoning="System test prediction"
        )
        print(f"✅ Prediction recorded with ID: {test_pred['id']}\n")
        
        # Test 2: Retrieve predictions
        print("Test 2: Retrieving predictions...")
        history = check_previous_predictions('TEST', days=1)
        print(f"✅ Found {history['total_predictions']} predictions for TEST\n")
        
        # Test 3: Check file creation
        print("Test 3: Checking file creation...")
        storage_dir = Path('prediction_history')
        
        files_to_check = [
            'predictions.jsonl',
            'validations.csv',
        ]
        
        for file_name in files_to_check:
            file_path = storage_dir / file_name
            if file_path.exists():
                size = file_path.stat().st_size
                print(f"✅ {file_name} created ({size} bytes)")
            else:
                print(f"⚠️  {file_name} not yet created")
        
        print("\n✅ System test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False


def show_example_usage():
    """Show example usage."""
    print_header("EXAMPLE USAGE")
    
    print("""
1. RECORD A PREDICTION:
   ─────────────────────────────────────────
   from prediction_tracker import record_prediction
   
   record_prediction(
       ticker='AAPL',
       prediction='BULLISH',
       current_price=150.50,
       target1=155.00,
       target2=160.00,
       stop_loss=148.00,
       confidence=72.5,
       reasoning="Strong uptrend with RSI oversold"
   )


2. CHECK PREVIOUS PREDICTIONS:
   ─────────────────────────────────────────
   from prediction_tracker import check_previous_predictions
   
   history = check_previous_predictions('AAPL', days=30)
   print(f"Accuracy: {history['performance_summary']['accuracy_percent']}%")


3. ANALYZE FAILURES:
   ─────────────────────────────────────────
   from prediction_tracker import analyze_failed_predictions
   
   analysis = analyze_failed_predictions('AAPL')
   for rec in analysis['recommendations']:
       print(rec)


4. PRINT PERFORMANCE REPORT:
   ─────────────────────────────────────────
   from prediction_tracker import print_performance_report
   
   print_performance_report('AAPL')


5. VIEW PREDICTION HISTORY:
   ─────────────────────────────────────────
   - predictions.jsonl: All predictions (JSON Lines format)
   - validations.csv: Validation results with outcomes
   - performance_metrics.json: Historical metrics
""")


def show_next_steps():
    """Show next steps."""
    print_header("NEXT STEPS")
    
    print("""
1. ✅ READ THE GUIDE
   Read: PREDICTION_TRACKING_GUIDE.md

2. ✅ INTEGRATE INTO YOUR CODE
   Check: prediction_tracking_examples.py
   
   Copy the integration examples into:
   - main.py (for command-line predictions)
   - dashboard.py (for Streamlit dashboard)

3. ✅ START RECORDING PREDICTIONS
   Every prediction you make will be automatically stored

4. ✅ MONITOR PERFORMANCE
   After 20-30 predictions:
   - Run print_performance_report('TICKER')
   - Check recommendations
   - Implement high-impact improvements

5. ✅ CONTINUOUS IMPROVEMENT
   Each week:
   - Analyze failures
   - Implement one improvement
   - Compare before/after accuracy
   - Track what works


📁 IMPORTANT FILES:
   • PREDICTION_TRACKING_GUIDE.md        - Full documentation
   • prediction_tracking_examples.py     - Code examples
   • prediction_tracker.py               - Main API
   • prediction_storage.py               - Storage system
   • prediction_analyzer.py              - Analysis engine
   • prediction_history/                 - Data directory


🎯 YOUR FIRST TASKS:

   1. Read PREDICTION_TRACKING_GUIDE.md
   
   2. Pick one of the examples from prediction_tracking_examples.py
   
   3. Add to your main.py or dashboard.py:
      from prediction_tracker import record_prediction
      record_prediction(...)
   
   4. Make 20-30 predictions over next week
   
   5. Generate first report:
      from prediction_tracker import print_performance_report
      print_performance_report('AAPL')
""")


def main():
    """Main execution."""
    print("\n" + "🚀 " * 20)
    print("PREDICTION TRACKING SYSTEM - QUICK START")
    print("🚀 " * 20)
    
    # Step 1: Check dependencies
    if not check_dependencies():
        print("\n❌ Please install missing dependencies and try again.")
        return False
    
    # Step 2: Create directories
    create_directories()
    
    # Step 3: Test system
    if not test_system():
        print("\n❌ System test failed. Please check the errors above.")
        return False
    
    # Step 4: Show example usage
    show_example_usage()
    
    # Step 5: Show next steps
    show_next_steps()
    
    print("\n" + "=" * 70)
    print("✅ SETUP COMPLETE!")
    print("=" * 70)
    print("\nYou're ready to start using the prediction tracking system.")
    print("\nStart by reading: PREDICTION_TRACKING_GUIDE.md\n")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
