import numpy as np
import pandas as pd
from sklearn.datasets import make_classification
from datetime import datetime, timedelta
import os


class FraudDataGenerator:
    def __init__(self, random_state=42):
        self.random_state = random_state
        np.random.seed(random_state)
    
    def generate_training_data(self, n_samples=10000, fraud_ratio=0.1):
        n_fraud = int(n_samples * fraud_ratio)
        n_legitimate = n_samples - n_fraud
        
        X, y = make_classification(
            n_samples=n_samples,
            n_features=20,
            n_informative=15,
            n_redundant=3,
            n_clusters_per_class=2,
            weights=[1-fraud_ratio, fraud_ratio],
            flip_y=0.01,
            random_state=self.random_state
        )
        
        feature_names = [
            'transaction_amount', 'transaction_hour', 'day_of_week',
            'merchant_category', 'card_present', 'online_transaction',
            'international', 'merchant_risk_score', 'customer_age',
            'account_age_days', 'num_transactions_24h', 'avg_transaction_amount',
            'distance_from_home', 'distance_from_last_transaction',
            'time_since_last_transaction', 'num_declined_24h',
            'credit_limit_usage', 'num_addresses', 'num_cards',
            'velocity_score'
        ]
        
        df = pd.DataFrame(X, columns=feature_names)
        df['is_fraud'] = y
        
        df['transaction_amount'] = np.abs(df['transaction_amount'] * 500 + 100)
        df['transaction_hour'] = ((df['transaction_hour'] + 3) * 12) % 24
        df['day_of_week'] = ((df['day_of_week'] + 3) * 3.5) % 7
        df['customer_age'] = np.abs(df['customer_age'] * 15 + 35)
        df['account_age_days'] = np.abs(df['account_age_days'] * 500 + 100)
        
        return df
    
    def generate_production_data(self, n_samples=100, drift_level='none'):
        X, y = make_classification(
            n_samples=n_samples,
            n_features=20,
            n_informative=15,
            n_redundant=3,
            n_clusters_per_class=2,
            weights=[0.9, 0.1],
            flip_y=0.01,
            random_state=np.random.randint(0, 10000)
        )
        
        feature_names = [
            'transaction_amount', 'transaction_hour', 'day_of_week',
            'merchant_category', 'card_present', 'online_transaction',
            'international', 'merchant_risk_score', 'customer_age',
            'account_age_days', 'num_transactions_24h', 'avg_transaction_amount',
            'distance_from_home', 'distance_from_last_transaction',
            'time_since_last_transaction', 'num_declined_24h',
            'credit_limit_usage', 'num_addresses', 'num_cards',
            'velocity_score'
        ]
        
        df = pd.DataFrame(X, columns=feature_names)
        df['is_fraud'] = y
        
        if drift_level == 'low':
            df['transaction_amount'] = df['transaction_amount'] * 1.1
            df['transaction_hour'] = (df['transaction_hour'] + 0.2) % 24
        elif drift_level == 'medium':
            df['transaction_amount'] = df['transaction_amount'] * 1.3
            df['transaction_hour'] = (df['transaction_hour'] + 0.5) % 24
            df['online_transaction'] = df['online_transaction'] + 0.3
        elif drift_level == 'high':
            df['transaction_amount'] = df['transaction_amount'] * 2.0
            df['transaction_hour'] = (df['transaction_hour'] + 2) % 24
            df['online_transaction'] = df['online_transaction'] + 0.8
            df['international'] = df['international'] + 0.5
        
        df['transaction_amount'] = np.abs(df['transaction_amount'] * 500 + 100)
        df['transaction_hour'] = ((df['transaction_hour'] + 3) * 12) % 24
        df['day_of_week'] = ((df['day_of_week'] + 3) * 3.5) % 7
        df['customer_age'] = np.abs(df['customer_age'] * 15 + 35)
        df['account_age_days'] = np.abs(df['account_age_days'] * 500 + 100)
        
        df['timestamp'] = pd.date_range(
            start=datetime.now(),
            periods=n_samples,
            freq='1min'
        )
        
        return df
    
    def save_data(self, df, filepath):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        df.to_csv(filepath, index=False)
        print(f"Data saved to {filepath}")


if __name__ == "__main__":
    generator = FraudDataGenerator()
    
    train_data = generator.generate_training_data(n_samples=10000)
    generator.save_data(train_data, "data/raw/fraud_training_data.csv")
    
    reference_data = generator.generate_production_data(n_samples=1000, drift_level='none')
    generator.save_data(reference_data, "data/raw/reference_data.csv")
    
    print(f"Training data shape: {train_data.shape}")
    print(f"Fraud ratio: {train_data['is_fraud'].mean():.2%}")
