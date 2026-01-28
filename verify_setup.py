"""
Setup Verification Script
Checks if all required files and dependencies are present
"""

import sys
from pathlib import Path
import importlib

def check_files():
    """Check if required data files exist"""
    print("Checking data files...")
    required_files = [
        'master_panel_drv10.csv',
        'master_panel_drv15.csv',
        'master_panel_drv30.csv',
        'scoring.csv',
        'dictionary.csv'
    ]
    
    missing_files = []
    for file in required_files:
        if Path(file).exists():
            print(f"  ✅ {file}")
        else:
            print(f"  ❌ {file} - MISSING")
            missing_files.append(file)
    
    return len(missing_files) == 0

def check_dependencies():
    """Check if required Python packages are installed"""
    print("\nChecking dependencies...")
    required_packages = [
        'pandas',
        'numpy',
        'sklearn',
        'xgboost',
        'lightgbm',
        'catboost',
        'plotly',
        'streamlit'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - NOT INSTALLED")
            missing_packages.append(package)
    
    return len(missing_packages) == 0

def check_source_files():
    """Check if source code files exist"""
    print("\nChecking source files...")
    required_files = [
        'src/data_preprocessing.py',
        'src/feature_engineering.py',
        'src/model_training.py',
        'train_models.py',
        'predict.py',
        'app.py'
    ]
    
    missing_files = []
    for file in required_files:
        if Path(file).exists():
            print(f"  ✅ {file}")
        else:
            print(f"  ❌ {file} - MISSING")
            missing_files.append(file)
    
    return len(missing_files) == 0

def check_models():
    """Check if models are trained"""
    print("\nChecking trained models...")
    model_dir = Path('models')
    
    if not model_dir.exists():
        print("  ⚠️  models/ directory does not exist")
        print("  💡 Run 'python train_models.py' to train models")
        return False
    
    model_files = ['xgb_model.pkl', 'lgb_model.pkl', 'cat_model.pkl']
    missing_models = []
    
    for model_file in model_files:
        if (model_dir / model_file).exists():
            print(f"  ✅ {model_file}")
        else:
            print(f"  ⚠️  {model_file} - NOT FOUND")
            missing_models.append(model_file)
    
    if missing_models:
        print("  💡 Run 'python train_models.py' to train models")
        return False
    
    return True

def main():
    print("=" * 60)
    print("BroadVail Finance Track - Setup Verification")
    print("=" * 60)
    print()
    
    results = {
        'Files': check_files(),
        'Dependencies': check_dependencies(),
        'Source Code': check_source_files(),
        'Models': check_models()
    }
    
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    
    all_good = True
    for check, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{check}: {status}")
        if not passed:
            all_good = False
    
    print()
    if all_good:
        print("🎉 All checks passed! You're ready to go!")
        print("\nNext steps:")
        print("  1. python train_models.py  (if models not trained)")
        print("  2. python predict.py       (to generate predictions)")
        print("  3. streamlit run app.py    (to launch dashboard)")
    else:
        print("⚠️  Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  - Install dependencies: pip install -r requirements.txt")
        print("  - Train models: python train_models.py")
    
    print("=" * 60)

if __name__ == "__main__":
    main()

