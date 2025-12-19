"""
TRACE - Data Generator Module
Generates simulated user activity data for anomaly detection demo
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random


class ActivityDataGenerator:
    """Generates simulated user activity data with normal and anomalous patterns"""
    
    def __init__(self, seed=42):
        """Initialize the data generator with a random seed for reproducibility"""
        np.random.seed(seed)
        random.seed(seed)
        
        # Define normal behavior patterns (baseline)
        self.normal_patterns = {
            'transaction_amount': {'mean': 150, 'std': 50},
            'session_duration': {'mean': 25, 'std': 10},  # minutes
            'action_frequency': {'mean': 15, 'std': 5},  # actions per session
        }
        
        # Common locations for normal behavior
        self.normal_locations = ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix']
        
        # Suspicious locations (for anomalies)
        self.suspicious_locations = ['Unknown', 'Foreign IP', 'Proxy Server']
    
    def generate_normal_activity(self, num_records=100):
        """Generate normal user activity data"""
        data = []
        
        for i in range(num_records):
            record = {
                'user_id': f'USER_{random.randint(1000, 9999)}',
                'login_time': self._generate_login_time(),
                'location': random.choice(self.normal_locations),
                'transaction_amount': max(0, np.random.normal(
                    self.normal_patterns['transaction_amount']['mean'],
                    self.normal_patterns['transaction_amount']['std']
                )),
                'session_duration': max(5, np.random.normal(
                    self.normal_patterns['session_duration']['mean'],
                    self.normal_patterns['session_duration']['std']
                )),
                'action_frequency': max(1, int(np.random.normal(
                    self.normal_patterns['action_frequency']['mean'],
                    self.normal_patterns['action_frequency']['std']
                )))
            }
            data.append(record)
        
        return pd.DataFrame(data)
    
    def generate_anomalous_activity(self, num_records=10):
        """Generate anomalous user activity data with suspicious patterns"""
        data = []
        
        for i in range(num_records):
            # Create different types of anomalies
            anomaly_type = random.choice(['high_transaction', 'suspicious_location', 
                                         'unusual_time', 'high_frequency'])
            
            record = {
                'user_id': f'USER_{random.randint(1000, 9999)}',
                'login_time': self._generate_login_time(),
                'location': random.choice(self.normal_locations),
                'transaction_amount': max(0, np.random.normal(
                    self.normal_patterns['transaction_amount']['mean'],
                    self.normal_patterns['transaction_amount']['std']
                )),
                'session_duration': max(5, np.random.normal(
                    self.normal_patterns['session_duration']['mean'],
                    self.normal_patterns['session_duration']['std']
                )),
                'action_frequency': max(1, int(np.random.normal(
                    self.normal_patterns['action_frequency']['mean'],
                    self.normal_patterns['action_frequency']['std']
                )))
            }
            
            # Inject anomalous behavior based on type
            if anomaly_type == 'high_transaction':
                record['transaction_amount'] = np.random.uniform(500, 1000)  # Unusually high
            elif anomaly_type == 'suspicious_location':
                record['location'] = random.choice(self.suspicious_locations)
            elif anomaly_type == 'unusual_time':
                record['login_time'] = self._generate_unusual_time()
            elif anomaly_type == 'high_frequency':
                record['action_frequency'] = random.randint(50, 100)  # Unusually high
                record['transaction_amount'] = np.random.uniform(300, 600)
            
            data.append(record)
        
        return pd.DataFrame(data)
    
    def generate_mixed_activity(self, normal_count=20, anomaly_count=3):
        """Generate mixed dataset with both normal and anomalous activities"""
        normal_data = self.generate_normal_activity(normal_count)
        anomaly_data = self.generate_anomalous_activity(anomaly_count)
        
        # Combine and shuffle
        combined = pd.concat([normal_data, anomaly_data], ignore_index=True)
        combined = combined.sample(frac=1).reset_index(drop=True)
        
        return combined
    
    def _generate_login_time(self):
        """Generate login time during normal business hours (9 AM - 6 PM)"""
        base_time = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
        hours_offset = random.uniform(0, 9)  # 9 AM to 6 PM
        minutes_offset = random.uniform(0, 60)
        
        login_time = base_time + timedelta(hours=hours_offset, minutes=minutes_offset)
        return login_time.strftime('%Y-%m-%d %H:%M:%S')
    
    def _generate_unusual_time(self):
        """Generate login time during unusual hours (midnight - 5 AM)"""
        base_time = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        hours_offset = random.uniform(0, 5)  # Midnight to 5 AM
        minutes_offset = random.uniform(0, 60)
        
        login_time = base_time + timedelta(hours=hours_offset, minutes=minutes_offset)
        return login_time.strftime('%Y-%m-%d %H:%M:%S')


# Utility function for quick access
def generate_sample_data(normal=100, anomalies=10):
    """Quick function to generate sample data"""
    generator = ActivityDataGenerator()
    return generator.generate_mixed_activity(normal, anomalies)
