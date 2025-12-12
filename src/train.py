import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix
import joblib
import yaml
import os
import json
from datetime import datetime


class FraudDetectionTrainer:
    def __init__(self, config_path="config/config.yaml"):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.model = None
        self.feature_names = None
        self.training_metrics = {}
    
    def load_data(self, data_path):
        df = pd.read_csv(data_path)
        print(f"Loaded data shape: {df.shape}")
        print(f"Fraud ratio: {df['is_fraud'].mean():.2%}")
        return df
    
    def prepare_features(self, df):
        X = df.drop(['is_fraud'], axis=1)
        if 'timestamp' in X.columns:
            X = X.drop(['timestamp'], axis=1)
        y = df['is_fraud']
        
        self.feature_names = X.columns.tolist()
        return X, y
    
    def train_model(self, X_train, y_train, X_test, y_test):
        print("\nTraining XGBoost model...")
        
        params = self.config['training']['xgboost_params']
        
        self.model = xgb.XGBClassifier(**params)
        
        self.model.fit(
            X_train, y_train,
            eval_set=[(X_test, y_test)],
            verbose=True
        )
        
        print("\nTraining completed!")
        return self.model
    
    def evaluate_model(self, X_test, y_test):
        print("\nEvaluating model...")
        
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)[:, 1]
        
        auc_score = roc_auc_score(y_test, y_pred_proba)
        
        print(f"\nROC-AUC Score: {auc_score:.4f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        cm = confusion_matrix(y_test, y_pred)
        print("\nConfusion Matrix:")
        print(cm)
        
        self.training_metrics = {
            'roc_auc': float(auc_score),
            'confusion_matrix': cm.tolist(),
            'training_date': datetime.now().isoformat(),
            'model_version': self.config['model']['version'],
            'n_features': len(self.feature_names),
            'feature_names': self.feature_names
        }
        
        return self.training_metrics
    
    def save_model(self):
        model_dir = self.config['paths']['model_dir']
        os.makedirs(model_dir, exist_ok=True)
        
        model_path = os.path.join(model_dir, 'fraud_detection_model.joblib')
        joblib.dump(self.model, model_path)
        print(f"\nModel saved to {model_path}")
        
        metadata_path = os.path.join(model_dir, 'model_metadata.json')
        with open(metadata_path, 'w') as f:
            json.dump(self.training_metrics, f, indent=2)
        print(f"Model metadata saved to {metadata_path}")
        
        feature_path = os.path.join(model_dir, 'feature_names.json')
        with open(feature_path, 'w') as f:
            json.dump(self.feature_names, f, indent=2)
        print(f"Feature names saved to {feature_path}")
    
    def run_training_pipeline(self, data_path):
        df = self.load_data(data_path)
        
        X, y = self.prepare_features(df)
        
        test_size = self.config['training']['test_size']
        random_state = self.config['training']['random_state']
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        print(f"\nTrain set size: {X_train.shape[0]}")
        print(f"Test set size: {X_test.shape[0]}")
        
        self.train_model(X_train, y_train, X_test, y_test)
        
        metrics = self.evaluate_model(X_test, y_test)
        
        self.save_model()
        
        return metrics


if __name__ == "__main__":
    trainer = FraudDetectionTrainer()
    
    data_path = "data/raw/fraud_training_data.csv"
    
    if not os.path.exists(data_path):
        print(f"Data file not found at {data_path}")
        print("Please run data_generator.py first to generate training data.")
    else:
        metrics = trainer.run_training_pipeline(data_path)
        print("\n" + "="*50)
        print("Training pipeline completed successfully!")
        print("="*50)
