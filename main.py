"""
Main execution script for AgroSmart system setup
Trains the model and generates predictions
"""

import os
import sys
from pathlib import Path

# Add modules to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'model'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'utils'))

from model.train_model import ModelTrainer
from model.predictor import AgroSmartPredictor


def setup_directories():
    """Create necessary directories"""
    directories = ['data', 'model', 'utils', 'api']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✓ Directory created/verified: {directory}/")


def train_and_save_model():
    """Train the ML model and save it"""
    print("\n" + "=" * 60)
    print("STEP 1: MODEL TRAINING")
    print("=" * 60)
    
    trainer = ModelTrainer()
    dataset_path = "data/soil_dataset.csv"
    
    # Train model
    metrics = trainer.train(dataset_path)
    
    # Save model
    model_path = "model/saved_model.pkl"
    trainer.save_model(model_path)
    
    print(f"\n✓ Model training complete!")
    print(f"  Accuracy: {metrics['test_accuracy']:.4f}")
    
    return model_path


def test_predictions(model_path):
    """Test the prediction system with sample data"""
    print("\n" + "=" * 60)
    print("STEP 2: TESTING PREDICTIONS")
    print("=" * 60)
    
    predictor = AgroSmartPredictor(model_path)
    
    # Test samples
    test_samples = [
        {
            "Nitrogen": 50,
            "Phosphorus": 40,
            "Potassium": 40,
            "Temperature": 20,
            "Humidity": 70,
            "pH": 6.5,
            "SoilType": "Clay"
        },
        {
            "Nitrogen": 60,
            "Phosphorus": 50,
            "Potassium": 50,
            "Temperature": 22,
            "Humidity": 65,
            "pH": 7.0,
            "SoilType": "Loam"
        },
        {
            "Nitrogen": 45,
            "Phosphorus": 35,
            "Potassium": 35,
            "Temperature": 25,
            "Humidity": 80,
            "pH": 6.8,
            "SoilType": "Sandy"
        }
    ]
    
    print("\nRunning predictions on test samples...\n")
    
    for idx, sample in enumerate(test_samples, 1):
        print(f"Sample {idx}:")
        print(f"  Input: {sample}")
        
        result = predictor.predict(sample)
        
        if result['success']:
            print(f"  ✓ Recommendation: {result['recommended_crop']}")
            print(f"  ✓ Fertilizer: {result['fertilizer']['chemical']['npk_ratio']}")
            print(f"  ✓ Cost: ${result['fertilizer']['chemical']['estimated_total_cost']}")
            print(f"  ✓ Yield Increase: {result['estimated_yield_increase']}")
            print(f"  ✓ Soil Health: {result['soil_health_status']['overall_status']}")
        else:
            print(f"  ✗ Error: {result['error']}")
        
        print()


def main():
    """Main execution function"""
    print("\n")
    print("╔════════════════════════════════════════════════════════════╗")
    print("║     AgroSmart - Fertilizer Recommendation System (MVP)     ║")
    print("║                    Setup & Configuration                   ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    try:
        # Setup directories
        print("\nSetting up project structure...")
        setup_directories()
        
        # Train model
        model_path = train_and_save_model()
        
        # Test predictions
        test_predictions(model_path)
        
        # Summary
        print("\n" + "=" * 60)
        print("SETUP COMPLETE")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Start the Flask API server:")
        print("   $ python api/app.py")
        print("\n2. Test the API with curl or Postman:")
        print("   POST http://localhost:5000/api/recommend")
        print("\nExample request body:")
        example_request = """{
    "Nitrogen": 50,
    "Phosphorus": 40,
    "Potassium": 40,
    "Temperature": 20,
    "Humidity": 70,
    "pH": 6.5,
    "SoilType": "Clay"
}"""
        print(example_request)
        print("\n" + "=" * 60 + "\n")
        
    except Exception as e:
        print(f"\n✗ Error during setup: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()