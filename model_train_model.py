"""
Machine learning model training module for crop prediction
Trains a Random Forest classifier on soil parameters
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib
import os
from data_preprocessor import DataPreprocessor


class ModelTrainer:
    """
    Trains and evaluates the crop prediction model
    """
    
    def __init__(self):
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=15,
            random_state=42,
            n_jobs=-1
        )
        self.preprocessor = DataPreprocessor()
        self.history = {}
    
    def train(self, dataset_path):
        """
        Load dataset, preprocess, and train the model
        
        Args:
            dataset_path (str): Path to training dataset CSV file
        """
        print("=" * 50)
        print("AgroSmart Model Training Pipeline")
        print("=" * 50)
        
        # Load dataset
        print("\n1. Loading dataset...")
        df = self.preprocessor.load_dataset(dataset_path)
        
        # Preprocess data
        print("\n2. Preprocessing data...")
        X, y, feature_names = self.preprocessor.preprocess_training_data(df)
        
        # Train-test split
        print("\n3. Splitting data...")
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        print(f"✓ Training set: {X_train.shape[0]} samples")
        print(f"✓ Test set: {X_test.shape[0]} samples")
        
        # Train model
        print("\n4. Training model...")
        self.model.fit(X_train, y_train)
        print("✓ Model training complete")
        
        # Evaluate model
        print("\n5. Evaluating model...")
        y_pred_train = self.model.predict(X_train)
        y_pred_test = self.model.predict(X_test)
        
        metrics = {
            'train_accuracy': accuracy_score(y_train, y_pred_train),
            'test_accuracy': accuracy_score(y_test, y_pred_test),
            'precision': precision_score(y_test, y_pred_test, average='weighted', zero_division=0),
            'recall': recall_score(y_test, y_pred_test, average='weighted', zero_division=0),
            'f1': f1_score(y_test, y_pred_test, average='weighted', zero_division=0)
        }
        
        self.history = metrics
        
        print(f"✓ Training Accuracy: {metrics['train_accuracy']:.4f}")
        print(f"✓ Test Accuracy: {metrics['test_accuracy']:.4f}")
        print(f"✓ Precision: {metrics['precision']:.4f}")
        print(f"✓ Recall: {metrics['recall']:.4f}")
        print(f"✓ F1 Score: {metrics['f1']:.4f}")
        
        # Feature importance
        print("\n6. Feature Importance:")
        importances = self.model.feature_importances_
        for name, importance in sorted(zip(feature_names, importances), 
                                      key=lambda x: x[1], reverse=True):
            print(f"   {name}: {importance:.4f}")
        
        return self.history
    
    def save_model(self, model_path):
        """
        Save trained model and preprocessor to disk
        
        Args:
            model_path (str): Path to save model file
        """
        try:
            os.makedirs(os.path.dirname(model_path), exist_ok=True)
            
            # Save model
            joblib.dump(self.model, model_path)
            print(f"✓ Model saved: {model_path}")
            
            # Save preprocessor
            preprocessor_path = model_path.replace('.pkl', '_preprocessor.pkl')
            joblib.dump(self.preprocessor, preprocessor_path)
            print(f"✓ Preprocessor saved: {preprocessor_path}")
            
        except Exception as e:
            raise Exception(f"Error saving model: {str(e)}")
    
    def load_model(self, model_path):
        """
        Load pre-trained model from disk
        
        Args:
            model_path (str): Path to model file
        """
        try:
            self.model = joblib.load(model_path)
            
            preprocessor_path = model_path.replace('.pkl', '_preprocessor.pkl')
            self.preprocessor = joblib.load(preprocessor_path)
            
            print(f"✓ Model loaded: {model_path}")
            
        except Exception as e:
            raise Exception(f"Error loading model: {str(e)}")


if __name__ == "__main__":
    # Example usage
    trainer = ModelTrainer()
    
    # Train model
    dataset_path = "../data/soil_dataset.csv"
    trainer.train(dataset_path)
    
    # Save model
    model_path = "./saved_model.pkl"
    trainer.save_model(model_path)