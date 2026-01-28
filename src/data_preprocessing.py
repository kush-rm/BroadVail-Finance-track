"""
Data Preprocessing Module
Handles loading, cleaning, and preparing data for modeling
"""

import pandas as pd
import numpy as np
from pathlib import Path

class DataPreprocessor:
    def __init__(self, data_dir='.'):
        # Try data directory first, then root
        data_path = Path(data_dir)
        if (data_path / 'data').exists():
            self.data_dir = data_path / 'data'
        elif (data_path / 'master_panel_drv10.csv').exists():
            self.data_dir = data_path
        else:
            self.data_dir = data_path
        self.train_data = None
        self.scoring_data = None
        
    def load_data(self):
        """
        Load all panel data files and combine them
        
        Returns:
            tuple: (train_data, scoring_data) DataFrames containing training and scoring data
        """
        print("Loading data files...")
        
        # Load all drivetime panels
        drv10 = pd.read_csv(self.data_dir / 'master_panel_drv10.csv')
        drv15 = pd.read_csv(self.data_dir / 'master_panel_drv15.csv')
        drv30 = pd.read_csv(self.data_dir / 'master_panel_drv30.csv')
        
        # Combine all panels
        self.train_data = pd.concat([drv10, drv15, drv30], ignore_index=True)
        print(f"Loaded {len(self.train_data)} training records")
        
        # Load scoring data
        self.scoring_data = pd.read_csv(self.data_dir / 'scoring.csv')
        print(f"Loaded {len(self.scoring_data)} scoring records")
        
        return self.train_data, self.scoring_data
    
    def create_target(self, df):
        """
        Create target variable based on time window
        
        Args:
            df: DataFrame with time_window_tag column
            
        Returns:
            DataFrame with added 'target' column containing RevPAR growth percentage
        """
        df = df.copy()
        
        # Create target based on time window
        df['target'] = np.where(
            df['time_window_tag'] == 'pre',
            df['REVPAR_GROWTH_2015_2020_PCT'],
            df['REVPAR_GROWTH_2022_2025_PCT']
        )
        
        return df
    
    def validate_data(self, df, is_training=True):
        """Validate data quality and check for issues"""
        print("Validating data quality...")
        issues = []
        warnings = []
        
        # Check for missing values
        missing_counts = df.isnull().sum()
        high_missing = missing_counts[missing_counts > len(df) * 0.5]
        if len(high_missing) > 0:
            warnings.append(f"Columns with >50% missing values: {high_missing.index.tolist()}")
        
        # Check for duplicate rows
        duplicates = df.duplicated().sum()
        if duplicates > 0:
            warnings.append(f"Found {duplicates} duplicate rows")
        
        # Check for infinite values in numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        inf_counts = {}
        for col in numeric_cols:
            inf_count = np.isinf(df[col]).sum()
            if inf_count > 0:
                inf_counts[col] = inf_count
        
        if inf_counts:
            warnings.append(f"Columns with infinite values: {inf_counts}")
        
        # Check for constant columns (no variance)
        constant_cols = []
        for col in numeric_cols:
            if df[col].nunique() <= 1:
                constant_cols.append(col)
        
        if constant_cols:
            warnings.append(f"Constant columns (no variance): {constant_cols}")
        
        # Check for required columns
        required_cols = ['UBID', 'time_window_tag']
        if is_training:
            required_cols.extend(['REVPAR_GROWTH_2015_2020_PCT', 'REVPAR_GROWTH_2022_2025_PCT'])
        
        missing_req = [col for col in required_cols if col not in df.columns]
        if missing_req:
            issues.append(f"Missing required columns: {missing_req}")
        
        # Check data types
        if 'time_window_tag' in df.columns:
            valid_tags = df['time_window_tag'].isin(['pre', 'post']).all()
            if not valid_tags:
                issues.append("Invalid time_window_tag values found")
        
        # Print validation results
        if issues:
            print("  ⚠️  DATA QUALITY ISSUES:")
            for issue in issues:
                print(f"     - {issue}")
        
        if warnings:
            print("  ⚠️  DATA QUALITY WARNINGS:")
            for warning in warnings:
                print(f"     - {warning}")
        
        if not issues and not warnings:
            print("  ✅ Data validation passed")
        
        return len(issues) == 0
    
    def handle_missing_values(self, df):
        """
        Handle missing values in the dataset
        
        Args:
            df: DataFrame with potential missing values
            
        Returns:
            DataFrame with missing values filled (numeric: median, categorical: mode)
        """
        df = df.copy()
        
        # Fill missing numeric columns with median
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if df[col].isna().sum() > 0:
                df[col].fillna(df[col].median(), inplace=True)
        
        # Fill missing categorical columns with mode
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if df[col].isna().sum() > 0:
                df[col].fillna(df[col].mode()[0] if len(df[col].mode()) > 0 else 'Unknown', inplace=True)
        
        return df
    
    def prepare_features(self, df, is_training=True):
        """
        Prepare features for modeling
        
        Args:
            df: Raw DataFrame
            is_training: Whether this is training data (creates target if True)
            
        Returns:
            DataFrame ready for feature engineering and modeling
        """
        df = df.copy()
        
        # Validate data quality
        self.validate_data(df, is_training=is_training)
        
        # Create target if training
        if is_training:
            df = self.create_target(df)
            # Remove rows with missing target
            df = df[df['target'].notna()]
        
        # Handle missing values
        df = self.handle_missing_values(df)
        
        return df
    
    def get_feature_columns(self):
        """Get list of feature columns to use for modeling"""
        # Columns to exclude
        exclude_cols = [
            'UBID', 'target', 'REVPAR_2015', 'REVPAR_2020', 'REVPAR_2022', 'REVPAR_2025',
            'REVPAR_GROWTH_2015_2020_USD', 'REVPAR_GROWTH_2022_2025_USD',
            'REVPAR_GROWTH_2015_2020_PCT', 'REVPAR_GROWTH_2022_2025_PCT',
            'QTL_2015_2020_PCT_IN_MARKET', 'QTL_2022_2025_PCT_IN_MARKET',
            'time_window_tag', 'time_window_label', 'MARKET', 'mrkt_name', 'submrkt_name',
            'msa_title', 'city', 'state', 'zip_metro', 'state_metro'
        ]
        
        return exclude_cols

