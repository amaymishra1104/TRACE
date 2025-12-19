"""
TRACE - FastAPI Backend
Provides REST API endpoints for anomaly detection system
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any
import pandas as pd
import uvicorn

# Import local modules
from data_generator import ActivityDataGenerator, generate_sample_data
from model import AnomalyDetector, initialize_detector, get_detector


# Initialize FastAPI app
app = FastAPI(
    title="TRACE - Behavioral Anomaly Detection API",
    description="AI-powered system for detecting suspicious user activity",
    version="1.0.0"
)

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic models for request/response validation
class ActivityRecord(BaseModel):
    """Single user activity record"""
    user_id: str
    login_time: str
    location: str
    transaction_amount: float
    session_duration: float
    action_frequency: int


class ActivityBatch(BaseModel):
    """Batch of activity records for detection"""
    activities: List[ActivityRecord]


class DetectionResult(BaseModel):
    """Anomaly detection result for a single record"""
    user_id: str
    login_time: str
    location: str
    transaction_amount: float
    session_duration: float
    action_frequency: int
    anomaly_score: float
    risk_score: float
    label: str
    prediction: int


class DetectionResponse(BaseModel):
    """Response containing detection results and summary"""
    results: List[Dict[str, Any]]
    summary: Dict[str, Any]


class GenerateDataRequest(BaseModel):
    """Request parameters for data generation"""
    normal_count: int = Field(default=20, ge=1, le=100, description="Number of normal records")
    anomaly_count: int = Field(default=3, ge=0, le=20, description="Number of anomalous records")


# Global instances
data_generator = ActivityDataGenerator()
detector_instance = None


@app.on_event("startup")
async def startup_event():
    """Initialize and train the model on startup"""
    global detector_instance
    
    print("=" * 60)
    print("TRACE - Behavioral Anomaly Detection System Starting...")
    print("=" * 60)
    
    # Generate training data (normal behavior baseline)
    print("\n[1/3] Generating training data (normal behavior baseline)...")
    training_data = data_generator.generate_normal_activity(num_records=500)
    print(f"Generated {len(training_data)} normal activity records")
    
    # Initialize and train detector
    print("\n[2/3] Training Isolation Forest model...")
    detector_instance = initialize_detector(training_data)
    print("Model training complete!")
    
    print("\n[3/3] API ready to accept requests")
    print("=" * 60)
    print("✓ Backend is running successfully!")
    print("=" * 60)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "TRACE - Behavioral Anomaly Detection",
        "status": "operational",
        "version": "1.0.0",
        "model_trained": detector_instance is not None and detector_instance.is_trained
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "model_status": "trained" if detector_instance and detector_instance.is_trained else "not_trained",
        "endpoints": ["/generate_data", "/detect", "/health"]
    }


@app.post("/generate_data")
async def generate_data(request: GenerateDataRequest = None):
    """
    Generate simulated user activity data
    
    Returns mixed dataset with both normal and anomalous activities
    """
    try:
        # Use default values if no request provided
        normal_count = request.normal_count if request else 20
        anomaly_count = request.anomaly_count if request else 3
        
        # Generate mixed activity data
        data = data_generator.generate_mixed_activity(
            normal_count=normal_count,
            anomaly_count=anomaly_count
        )
        
        # Convert to list of dictionaries
        records = data.to_dict('records')
        
        return {
            "status": "success",
            "count": len(records),
            "normal_count": normal_count,
            "anomaly_count": anomaly_count,
            "data": records
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Data generation failed: {str(e)}")


@app.post("/detect", response_model=DetectionResponse)
async def detect_anomalies(activities: List[Dict[str, Any]]):
    """
    Detect anomalies in user activity data
    
    Args:
        activities: List of activity records to analyze
    
    Returns:
        Detection results with anomaly scores and labels
    """
    try:
        # Check if model is trained
        if detector_instance is None or not detector_instance.is_trained:
            raise HTTPException(
                status_code=503,
                detail="Model not trained yet. Please wait for initialization."
            )
        
        # Convert input to DataFrame
        df = pd.DataFrame(activities)
        
        # Validate required columns
        required_cols = ['user_id', 'login_time', 'location', 
                        'transaction_amount', 'session_duration', 'action_frequency']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            raise HTTPException(
                status_code=400,
                detail=f"Missing required columns: {missing_cols}"
            )
        
        # Perform anomaly detection
        predictions = detector_instance.predict(df)
        
        # Get summary statistics
        summary = detector_instance.get_anomaly_summary(predictions)
        
        # Select relevant columns for response
        result_columns = [
            'user_id', 'login_time', 'location', 'transaction_amount',
            'session_duration', 'action_frequency', 'anomaly_score',
            'risk_score', 'label', 'prediction'
        ]
        
        results = predictions[result_columns].to_dict('records')
        
        return {
            "results": results,
            "summary": summary
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Detection failed: {str(e)}")


@app.post("/detect_single")
async def detect_single_activity(activity: ActivityRecord):
    """
    Detect anomaly in a single activity record
    
    Convenience endpoint for single-record detection
    """
    try:
        # Convert to list and call main detect endpoint
        activities = [activity.dict()]
        result = await detect_anomalies(activities)
        
        return {
            "status": "success",
            "activity": result["results"][0],
            "is_anomalous": result["results"][0]["label"] == "ANOMALOUS"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Detection failed: {str(e)}")


@app.get("/model_info")
async def get_model_info():
    """Get information about the trained model"""
    if detector_instance is None or not detector_instance.is_trained:
        return {
            "status": "not_trained",
            "message": "Model is not trained yet"
        }
    
    return {
        "status": "trained",
        "algorithm": "Isolation Forest",
        "features": detector_instance.feature_columns,
        "contamination": detector_instance.contamination,
        "locations_known": list(detector_instance.location_encoder.classes_)
    }


# Run the server
if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("Starting TRACE Backend Server")
    print("=" * 60)
    print("\nServer will be available at: http://localhost:8000")
    print("API documentation: http://localhost:8000/docs")
    print("\nPress CTRL+C to stop the server\n")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
