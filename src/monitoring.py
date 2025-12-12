import pandas as pd
import numpy as np
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset, DataQualityPreset
from evidently.metrics import DatasetDriftMetric, ColumnDriftMetric
from evidently.test_suite import TestSuite
from evidently.tests import TestColumnDrift, TestShareOfDriftedColumns
import json
import os
from datetime import datetime
import yaml


class ModelMonitor:
    def __init__(self, config_path="config/config.yaml"):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.drift_threshold = self.config['monitoring']['drift_threshold']
        self.reports_dir = self.config['paths']['reports_dir']
        os.makedirs(self.reports_dir, exist_ok=True)
    
    def load_reference_data(self, reference_path):
        df = pd.read_csv(reference_path)
        if 'timestamp' in df.columns:
            df = df.drop(['timestamp'], axis=1)
        if 'is_fraud' in df.columns:
            df = df.drop(['is_fraud'], axis=1)
        return df
    
    def prepare_current_data(self, current_data):
        if isinstance(current_data, list):
            df = pd.DataFrame(current_data)
        else:
            df = current_data.copy()
        
        if 'timestamp' in df.columns:
            df = df.drop(['timestamp'], axis=1)
        if 'is_fraud' in df.columns:
            df = df.drop(['is_fraud'], axis=1)
        if 'prediction' in df.columns:
            df = df.drop(['prediction'], axis=1)
        if 'prediction_proba' in df.columns:
            df = df.drop(['prediction_proba'], axis=1)
        
        return df
    
    def detect_data_drift(self, reference_data, current_data):
        print("\nDetecting data drift...")
        
        data_drift_report = Report(metrics=[
            DataDriftPreset(),
        ])
        
        data_drift_report.run(
            reference_data=reference_data,
            current_data=current_data
        )
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = os.path.join(self.reports_dir, f"drift_report_{timestamp}.html")
        data_drift_report.save_html(report_path)
        print(f"Drift report saved to {report_path}")
        
        drift_results = data_drift_report.as_dict()
        
        return drift_results, report_path
    
    def run_drift_tests(self, reference_data, current_data):
        print("\nRunning drift tests...")
        
        test_suite = TestSuite(tests=[
            TestShareOfDriftedColumns(lt=0.3),
            TestColumnDrift(column_name='transaction_amount'),
            TestColumnDrift(column_name='transaction_hour'),
        ])
        
        test_suite.run(
            reference_data=reference_data,
            current_data=current_data
        )
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        test_report_path = os.path.join(self.reports_dir, f"drift_tests_{timestamp}.html")
        test_suite.save_html(test_report_path)
        print(f"Test report saved to {test_report_path}")
        
        test_results = test_suite.as_dict()
        
        return test_results, test_report_path
    
    def analyze_drift_results(self, drift_results):
        metrics = drift_results.get('metrics', [])
        
        drift_summary = {
            'timestamp': datetime.now().isoformat(),
            'dataset_drift_detected': False,
            'drifted_features': [],
            'drift_score': 0.0,
            'total_features': 0
        }
        
        for metric in metrics:
            if metric.get('metric') == 'DatasetDriftMetric':
                result = metric.get('result', {})
                drift_summary['dataset_drift_detected'] = result.get('dataset_drift', False)
                drift_summary['drift_score'] = result.get('drift_share', 0.0)
                
                drift_by_columns = result.get('drift_by_columns', {})
                drift_summary['total_features'] = len(drift_by_columns)
                
                for col, col_result in drift_by_columns.items():
                    if col_result.get('drift_detected', False):
                        drift_summary['drifted_features'].append({
                            'feature': col,
                            'drift_score': col_result.get('drift_score', 0.0)
                        })
        
        return drift_summary
    
    def log_monitoring_results(self, drift_summary):
        logs_dir = self.config['paths']['logs_dir']
        os.makedirs(logs_dir, exist_ok=True)
        
        log_path = os.path.join(logs_dir, 'monitoring_log.json')
        
        if os.path.exists(log_path):
            with open(log_path, 'r') as f:
                logs = json.load(f)
        else:
            logs = []
        
        logs.append(drift_summary)
        
        with open(log_path, 'w') as f:
            json.dump(logs, f, indent=2)
        
        print(f"\nMonitoring results logged to {log_path}")
    
    def generate_alert(self, drift_summary):
        if drift_summary['dataset_drift_detected']:
            print("\n" + "="*60)
            print("⚠️  ALERT: DATA DRIFT DETECTED!")
            print("="*60)
            print(f"Drift Score: {drift_summary['drift_score']:.2%}")
            print(f"Number of drifted features: {len(drift_summary['drifted_features'])}")
            print("\nDrifted Features:")
            for feature in drift_summary['drifted_features']:
                print(f"  - {feature['feature']}: {feature['drift_score']:.4f}")
            print("\nRecommendation: Consider retraining the model with recent data.")
            print("="*60)
        else:
            print("\n✅ No significant data drift detected.")
            print(f"Drift Score: {drift_summary['drift_score']:.2%}")
    
    def monitor(self, reference_data_path, current_data):
        reference_data = self.load_reference_data(reference_data_path)
        current_data_clean = self.prepare_current_data(current_data)
        
        drift_results, report_path = self.detect_data_drift(reference_data, current_data_clean)
        
        test_results, test_report_path = self.run_drift_tests(reference_data, current_data_clean)
        
        drift_summary = self.analyze_drift_results(drift_results)
        
        self.log_monitoring_results(drift_summary)
        
        self.generate_alert(drift_summary)
        
        return {
            'drift_summary': drift_summary,
            'report_path': report_path,
            'test_report_path': test_report_path
        }


if __name__ == "__main__":
    from data_generator import FraudDataGenerator
    
    monitor = ModelMonitor()
    
    generator = FraudDataGenerator()
    current_data = generator.generate_production_data(n_samples=100, drift_level='medium')
    
    reference_path = "data/raw/reference_data.csv"
    
    if os.path.exists(reference_path):
        results = monitor.monitor(reference_path, current_data)
        print("\nMonitoring completed!")
    else:
        print(f"Reference data not found at {reference_path}")
        print("Please run data_generator.py first.")
