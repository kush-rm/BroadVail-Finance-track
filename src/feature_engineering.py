"""
Feature Engineering Module
Creates advanced features for better model performance
"""

import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

class FeatureEngineer:
    def __init__(self):
        self.feature_groups = {}
        
    def validate_interaction_feature(self, df, feature_name, min_value=None, max_value=None):
        """Validate an interaction feature for reasonable values"""
        if feature_name not in df.columns:
            return False
        
        # Check for infinite values
        if np.isinf(df[feature_name]).any():
            logger.warning(f"Feature {feature_name} contains infinite values")
            return False
        
        # Check for NaN values
        nan_count = df[feature_name].isna().sum()
        if nan_count > len(df) * 0.5:  # More than 50% NaN
            logger.warning(f"Feature {feature_name} has {nan_count} NaN values ({nan_count/len(df)*100:.1f}%)")
            return False
        
        # Check value range if specified
        if min_value is not None and (df[feature_name] < min_value).any():
            logger.warning(f"Feature {feature_name} has values below {min_value}")
            return False
        
        if max_value is not None and (df[feature_name] > max_value).any():
            logger.warning(f"Feature {feature_name} has values above {max_value}")
            return False
        
        return True
    
    def create_interaction_features(self, df):
        """Create interaction features between key variables"""
        df = df.copy()
        created_features = []
        
        # Amenity density features
        if 'total_amenities_ta' in df.columns and 'drv10_area' in df.columns:
            df['amenity_density_10'] = df['total_amenities_ta'] / (df['drv10_area'] + 1)
            if self.validate_interaction_feature(df, 'amenity_density_10', min_value=0):
                created_features.append('amenity_density_10')
            else:
                df.drop('amenity_density_10', axis=1, inplace=True)
        
        if 'total_amenities_ta' in df.columns and 'drv15_area' in df.columns:
            df['amenity_density_15'] = df['total_amenities_ta'] / (df['drv15_area'] + 1)
            if self.validate_interaction_feature(df, 'amenity_density_15', min_value=0):
                created_features.append('amenity_density_15')
            else:
                df.drop('amenity_density_15', axis=1, inplace=True)
        
        if 'total_amenities_ta' in df.columns and 'drv30_area' in df.columns:
            df['amenity_density_30'] = df['total_amenities_ta'] / (df['drv30_area'] + 1)
            if self.validate_interaction_feature(df, 'amenity_density_30', min_value=0):
                created_features.append('amenity_density_30')
            else:
                df.drop('amenity_density_30', axis=1, inplace=True)
        
        # Food diversity score
        if all(col in df.columns for col in ['food_count_fast_food', 'food_count_sit_down', 'food_count_cafe']):
            total_food = df[['food_count_fast_food', 'food_count_sit_down', 'food_count_cafe']].sum(axis=1)
            df['food_diversity'] = (df['food_count_fast_food'] * df['food_count_sit_down'] * df['food_count_cafe']) / (total_food + 1)
            if self.validate_interaction_feature(df, 'food_diversity', min_value=0):
                created_features.append('food_diversity')
            else:
                df.drop('food_diversity', axis=1, inplace=True)
        
        # High-end grocery ratio
        if 'num_grocery_ta' in df.columns and 'num_grocery_highend_ta' in df.columns:
            df['high_end_grocery_ratio'] = df['num_grocery_highend_ta'] / (df['num_grocery_ta'] + 1)
            if self.validate_interaction_feature(df, 'high_end_grocery_ratio', min_value=0, max_value=1):
                created_features.append('high_end_grocery_ratio')
            else:
                df.drop('high_end_grocery_ratio', axis=1, inplace=True)
        
        # Supply growth interaction with baseline
        if 'supply_baseline_units' in df.columns and 'supply_growth_pct' in df.columns:
            df['supply_growth_abs'] = df['supply_baseline_units'] * df['supply_growth_pct'] / 100
            if self.validate_interaction_feature(df, 'supply_growth_abs'):
                created_features.append('supply_growth_abs')
            else:
                df.drop('supply_growth_abs', axis=1, inplace=True)
        
        # Own-rent affordability
        if 'ownrent_avg_mortgage' in df.columns and 'ownrent_avg_rent' in df.columns:
            df['ownrent_affordability'] = df['ownrent_avg_rent'] / (df['ownrent_avg_mortgage'] + 1)
            if self.validate_interaction_feature(df, 'ownrent_affordability', min_value=0):
                created_features.append('ownrent_affordability')
            else:
                df.drop('ownrent_affordability', axis=1, inplace=True)
        
        # AARP composite scores
        aarp_score_cols = [col for col in df.columns if col.startswith('aarp_score_') and col != 'aarp_score']
        if len(aarp_score_cols) > 0:
            df['aarp_score_mean'] = df[aarp_score_cols].mean(axis=1)
            df['aarp_score_std'] = df[aarp_score_cols].std(axis=1)
        
        # Property age features
        if 'yearbuilt' in df.columns:
            current_year = 2025
            df['property_age'] = current_year - df['yearbuilt']
            df['is_renovated'] = df['year_renov'].notna().astype(int)
            if 'year_renov' in df.columns:
                df['years_since_renov'] = current_year - df['year_renov'].fillna(df['yearbuilt'])
        
        # MSA position features
        if 'msa_norm_dist' in df.columns:
            df['is_urban_core'] = (df['msa_norm_dist'] < 0.2).astype(int)
            df['is_suburban'] = ((df['msa_norm_dist'] >= 0.2) & (df['msa_norm_dist'] < 0.5)).astype(int)
            df['is_outer'] = (df['msa_norm_dist'] >= 0.5).astype(int)
        
        # Drivetime specific features
        if 'drivetime_minutes' in df.columns:
            df['is_10min'] = (df['drivetime_minutes'] == 10).astype(int)
            df['is_15min'] = (df['drivetime_minutes'] == 15).astype(int)
            df['is_30min'] = (df['drivetime_minutes'] == 30).astype(int)
        
        # Time window features
        if 'time_window_tag' in df.columns:
            df['is_pre_covid'] = (df['time_window_tag'] == 'pre').astype(int)
            df['is_post_covid'] = (df['time_window_tag'] == 'post').astype(int)
            created_features.extend(['is_pre_covid', 'is_post_covid'])
        
        logger.info(f"Created {len(created_features)} interaction features: {created_features[:10]}...")
        return df
    
    def create_aggregate_features(self, df):
        """Create aggregate features by grouping"""
        df = df.copy()
        
        # Food category aggregates
        food_cols = [col for col in df.columns if 'food_count' in col or 'food_total' in col]
        if len(food_cols) > 0:
            df['total_food_establishments'] = df[food_cols].sum(axis=1)
        
        # AARP metric aggregates
        aarp_met_cols = [col for col in df.columns if col.startswith('aarp_met_')]
        if len(aarp_met_cols) > 0:
            df['aarp_metrics_mean'] = df[aarp_met_cols].mean(axis=1)
        
        # Social services aggregate
        social_cols = [col for col in df.columns if 'social' in col.lower() or 'senior' in col.lower() or 'childcare' in col.lower()]
        if len(social_cols) > 0:
            df['total_social_services'] = df[social_cols].sum(axis=1)
        
        return df
    
    def create_polynomial_features(self, df, degree=2):
        """Create polynomial features for key variables"""
        df = df.copy()
        
        key_features = [
            'msa_norm_dist', 'supply_growth_pct', 'aarp_score',
            'total_amenities_ta', 'num_food_ta'
        ]
        
        for feature in key_features:
            if feature in df.columns:
                df[f'{feature}_squared'] = df[feature] ** 2
                if degree >= 3:
                    df[f'{feature}_cubed'] = df[feature] ** 3
        
        return df
    
    def engineer_all_features(self, df):
        """Apply all feature engineering steps"""
        df = self.create_interaction_features(df)
        df = self.create_aggregate_features(df)
        df = self.create_polynomial_features(df)
        
        return df

