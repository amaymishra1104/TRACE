"""
TRACE - ML Model Module
Implements Isolation Forest for behavioral anomaly detection
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import LabelEncoder, StandardScaler
import pickle
import os


class AnomalyDetector:
    """Anomaly detection model using Isolation Forest algorithm"""
    
    def __init__(self, contamination=0.1, random_state=42):
        """
        Initialize the anomaly detector
        
        Args:
            contamination: Expected proportion of anomalies in dataset (default 10%)
            random_state: Random seed for reproducibility
        """
        self.contamination = contamination
        self.random_state = random_state
        
        # Initialize Isolation Forest model
        self.model = IsolationForest(
            contamination=contamination,
            random_state=random_state,
            n_estimators=100,
            max_samples='auto',
            max_features=1.0,
            bootstrap=False
        )
        
        # Preprocessing components
        self.location_encoder = LabelEncoder()
        self.scaler = StandardScaler()
        self.is_trained = False
        
        # Feature columns used for training
        self.feature_columns = [
            'transaction_amount', 
            'session_duration', 
            'action_frequency',
            'location_encoded',
            'login_hour'
        ]
    
    def preprocess_data(self, df, fit=False):
        """
        Preprocess activity data for model input
        
        Args:
            df: DataFrame with raw activity data
            fit: Whether to fit encoders/scalers (True for training data)
        
        Returns:
            Preprocessed feature array
        """
        df_processed = df.copy()
        
        # Extract hour from login_time
        df_processed['login_time'] = pd.to_datetime(df_processed['login_time'])
        df_processed['login_hour'] = df_processed['login_time'].dt.hour
        
        # Encode location
        if fit:
            df_processed['location_encoded'] = self.location_encoder.fit_transform(df_processed['location'])
        else:
            # Handle unseen locations during prediction
            df_processed['location_encoded'] = df_processed['location'].apply(
                lambda x: self.location_encoder.transform([x])[0] 
                if x in self.location_encoder.classes_ 
                else -1
            )
        
        # Select features
        X = df_processed[self.feature_columns].values
        
        # Scale features
        if fit:
            X_scaled = self.scaler.fit_transform(X)
        else:
            X_scaled = self.scaler.transform(X)
        
        return X_scaled, df_processed
    
    def train(self, training_data):
        """
        Train the Isolation Forest model on normal behavior data
        
        Args:
            training_data: DataFrame with normal user activity
        """
        print("Training anomaly detection model...")
        
        # Preprocess training data
        X_train, _ = self.preprocess_data(training_data, fit=True)
        
        # Train Isolation Forest
        self.model.fit(X_train)
        self.is_trained = True
        
        print(f"Model trained on {len(training_data)} samples")
        print(f"Features used: {self.feature_columns}")
    
    def predict(self, activity_data):
        """
        Predict anomalies in activity data
        
        Args:
            activity_data: DataFrame with user activity to analyze
        
        Returns:
            DataFrame with anomaly scores and labels
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction!")
        
        # Preprocess input data
        X, df_processed = self.preprocess_data(activity_data, fit=False)
        
        # Get anomaly scores (lower score = more anomalous)
        anomaly_scores = self.model.decision_function(X)
        
        # Get predictions (-1 for anomaly, 1 for normal)
        predictions = self.model.predict(X)
        
        # Add results to dataframe
        df_processed['anomaly_score'] = anomaly_scores
        df_processed['prediction'] = predictions
        df_processed['label'] = df_processed['prediction'].apply(
            lambda x: 'ANOMALOUS' if x == -1 else 'NORMAL'
        )
        
        # Normalize scores to 0-100 range (higher = more suspicious)
        min_score = anomaly_scores.min()
        max_score = anomaly_scores.max()
        df_processed['risk_score'] = (
            100 * (max_score - anomaly_scores) / (max_score - min_score)
        ).round(2)
        
        return df_processed
    
    def get_anomaly_summary(self, predictions_df):
        """
        Generate summary statistics for anomaly detection results
        
        Args:
            predictions_df: DataFrame with prediction results
        
        Returns:
            Dictionary with summary statistics
        """
        total = len(predictions_df)
        anomalies = (predictions_df['label'] == 'ANOMALOUS').sum()
        normal = (predictions_df['label'] == 'NORMAL').sum()
        
        summary = {
            'total_activities': total,
            'normal_count': int(normal),
            'anomalous_count': int(anomalies),
            'anomaly_rate': round(100 * anomalies / total, 2),
            'avg_risk_score': round(predictions_df['risk_score'].mean(), 2),
            'max_risk_score': round(predictions_df['risk_score'].max(), 2)
        }
        
        return summary
    
    def save_model(self, filepath='model_checkpoint.pkl'):
        """Save trained model and preprocessors"""
        if not self.is_trained:
            raise ValueError("Cannot save untrained model!")
        
        model_data = {
            'model': self.model,
            'location_encoder': self.location_encoder,
            'scaler': self.scaler,
            'feature_columns': self.feature_columns,
            'contamination': self.contamination
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath='model_checkpoint.pkl'):
        """Load trained model and preprocessors"""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")
        
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.location_encoder = model_data['location_encoder']
        self.scaler = model_data['scaler']
        self.feature_columns = model_data['feature_columns']
        self.contamination = model_data['contamination']
        self.is_trained = True
        
        print(f"Model loaded from {filepath}")


# Global model instance (will be initialized in main.py)
detector = None


def initialize_detector(training_data=None):
    """Initialize and train the global detector instance"""
    global detector
    detector = AnomalyDetector(contamination=0.1)
    
    if training_data is not None:
        detector.train(training_data)
    
    return detector


def get_detector():
    """Get the global detector instance"""
    if detector is None:
        raise ValueError("Detector not initialized! Call initialize_detector() first.")
    return detector
