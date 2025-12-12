import requests
import time
import random
from data_generator import FraudDataGenerator
import pandas as pd


class ProductionSimulator:
    def __init__(self, api_url="http://localhost:8000"):
        self.api_url = api_url
        self.generator = FraudDataGenerator()
    
    def check_api_health(self):
        try:
            response = requests.get(f"{self.api_url}/health")
            return response.status_code == 200
        except:
            return False
    
    def send_prediction_request(self, transaction_data):
        try:
            response = requests.post(
                f"{self.api_url}/predict",
                json=transaction_data
            )
            return response.json()
        except Exception as e:
            print(f"Error sending request: {e}")
            return None
    
    def simulate_normal_traffic(self, n_requests=50):
        print(f"\nSimulating {n_requests} normal transactions...")
        
        data = self.generator.generate_production_data(
            n_samples=n_requests,
            drift_level='none'
        )
        
        results = []
        for idx, row in data.iterrows():
            transaction = row.drop(['is_fraud', 'timestamp']).to_dict()
            
            result = self.send_prediction_request(transaction)
            if result:
                results.append(result)
                print(f"Request {idx+1}/{n_requests}: Fraud Prob = {result['fraud_probability']:.3f}, Risk = {result['risk_level']}")
            
            time.sleep(0.1)
        
        return results
    
    def simulate_drift_traffic(self, n_requests=50, drift_level='medium'):
        print(f"\nSimulating {n_requests} transactions with {drift_level} drift...")
        
        data = self.generator.generate_production_data(
            n_samples=n_requests,
            drift_level=drift_level
        )
        
        results = []
        for idx, row in data.iterrows():
            transaction = row.drop(['is_fraud', 'timestamp']).to_dict()
            
            result = self.send_prediction_request(transaction)
            if result:
                results.append(result)
                print(f"Request {idx+1}/{n_requests}: Fraud Prob = {result['fraud_probability']:.3f}, Risk = {result['risk_level']}")
            
            time.sleep(0.1)
        
        return results
    
    def trigger_monitoring(self):
        print("\nTriggering drift monitoring...")
        try:
            response = requests.post(f"{self.api_url}/monitor")
            result = response.json()
            
            print("\n" + "="*60)
            print("MONITORING RESULTS")
            print("="*60)
            print(f"Drift Detected: {result['drift_detected']}")
            print(f"Drift Score: {result['drift_score']:.2%}")
            print(f"Number of Drifted Features: {len(result['drifted_features'])}")
            
            if result['drifted_features']:
                print("\nDrifted Features:")
                for feature in result['drifted_features']:
                    print(f"  - {feature['feature']}: {feature['drift_score']:.4f}")
            
            print(f"\nReport saved to: {result['report_path']}")
            print("="*60)
            
            return result
        except Exception as e:
            print(f"Error triggering monitoring: {e}")
            return None
    
    def get_stats(self):
        try:
            response = requests.get(f"{self.api_url}/stats")
            return response.json()
        except Exception as e:
            print(f"Error getting stats: {e}")
            return None
    
    def run_full_simulation(self):
        print("="*60)
        print("PRODUCTION SIMULATION WITH DRIFT DETECTION")
        print("="*60)
        
        if not self.check_api_health():
            print("❌ API is not running. Please start the API first.")
            print("Run: python src/api.py")
            return
        
        print("✅ API is healthy and running")
        
        print("\n--- Phase 1: Normal Traffic ---")
        normal_results = self.simulate_normal_traffic(n_requests=60)
        
        print("\n--- Phase 2: Monitoring Check (No Drift Expected) ---")
        self.trigger_monitoring()
        
        print("\n--- Phase 3: Simulating Data Drift ---")
        drift_results = self.simulate_drift_traffic(n_requests=60, drift_level='high')
        
        print("\n--- Phase 4: Monitoring Check (Drift Expected) ---")
        self.trigger_monitoring()
        
        print("\n--- Phase 5: Getting Final Stats ---")
        stats = self.get_stats()
        if stats:
            print("\nAPI Statistics:")
            print(f"  Total Predictions: {stats['total_predictions']}")
            print(f"  Monitoring Runs: {stats.get('total_monitoring_runs', 0)}")
        
        print("\n" + "="*60)
        print("SIMULATION COMPLETED!")
        print("="*60)
        print("\nCheck the monitoring/reports/ directory for detailed drift reports.")


if __name__ == "__main__":
    simulator = ProductionSimulator()
    simulator.run_full_simulation()
