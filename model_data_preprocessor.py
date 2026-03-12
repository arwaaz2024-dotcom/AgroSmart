"""
Data preprocessing module for AgroSmart Fertilizer Recommendation System
Handles loading, cleaning, encoding, and scaling of agricultural data
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
import os


class DataPreprocessor:
    """
    Preprocesses soil and environmental data for ML model training and inference
    """
    
    def __init__(self):
        self.label_encoders = {}
        self.scaler = StandardScaler()
        self.feature_columns = None
        self.feature_names = None
        
    def load_dataset(self, filepath):
        """
        Load dataset from CSV file
        
        Args:
            filepath (str): Path to CSV file
            
        Returns:
            pd.DataFrame: Loaded dataset
        """
        try:
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"Dataset not found at {filepath}")
            
            df = pd.read_csv(filepath)
            print(f"✓ Dataset loaded successfully. Shape: {df.shape}")
            return df
            
        except Exception as e:
            raise Exception(f"Error loading dataset: {str(e)}")
    
    def preprocess_training_data(self, df):
        """
        Preprocess data for model training
        
        Args:
            df (pd.DataFrame): Raw dataset
            
        Returns:
            tuple: (X_processed, y, feature_names)
        """
        # Create a copy to avoid modifying original
        data = df.copy()
        
        # Handle missing values
        print("Handling missing values...")
        for col in data.columns:
            if data[col].isnull().sum() > 0:
                if data[col].dtype == 'object':
                    data[col].fillna(data[col].mode()[0], inplace=True)
                else:
                    data[col].fillna(data[col].mean(), inplace=True)
        
        # Separate features and target
        X = data.drop('Crop', axis=1)
        y = data['Crop']
        
        # Encode categorical features
        print("Encoding categorical features...")
        X_encoded = X.copy()
        
        for col in X_encoded.columns:
            if X_encoded[col].dtype == 'object':
                if col not in self.label_encoders:
                    self.label_encoders[col] = LabelEncoder()
                    X_encoded[col] = self.label_encoders[col].fit_transform(X_encoded[col])
                else:
                    X_encoded[col] = self.label_encoders[col].transform(X_encoded[col])
        
        # Encode target variable
        if 'Crop' not in self.label_encoders:
            self.label_encoders['Crop'] = LabelEncoder()
            y_encoded = self.label_encoders['Crop'].fit_transform(y)
        else:
            y_encoded = self.label_encoders['Crop'].transform(y)
        
        # Scale features
        print("Scaling features...")
        X_scaled = self.scaler.fit_transform(X_encoded)
        X_scaled_df = pd.DataFrame(X_scaled, columns=X_encoded.columns)
        
        self.feature_columns = X_encoded.columns.tolist()
        self.feature_names = self.feature_columns
        
        print(f"✓ Data preprocessing complete. Features: {self.feature_names}")
        
        return X_scaled_df, y_encoded, self.feature_names
    
    def preprocess_inference_data(self, input_dict):
        """
        Preprocess input data for model inference
        
        Args:
            input_dict (dict): Dictionary with input features
            
        Returns:
            np.ndarray: Preprocessed features ready for prediction
        """
        try:
            # Validate input
            required_features = ['Nitrogen', 'Phosphorus', 'Potassium', 
                                'Temperature', 'Humidity', 'pH', 'SoilType']
            
            for feature in required_features:
                if feature not in input_dict:
                    raise ValueError(f"Missing required feature: {feature}")
            
            # Create DataFrame for consistent processing
            df = pd.DataFrame([input_dict])
            
            # Validate numeric ranges
            numeric_cols = ['Nitrogen', 'Phosphorus', 'Potassium', 
                           'Temperature', 'Humidity', 'pH']
            
            for col in numeric_cols:
                if not isinstance(df[col].iloc[0], (int, float)):
                    raise ValueError(f"{col} must be numeric")
                
                if col == 'pH' and not (4 <= df[col].iloc[0] <= 9):
                    raise ValueError(f"pH must be between 4 and 9, got {df[col].iloc[0]}")
                elif col == 'Humidity' and not (0 <= df[col].iloc[0] <= 100):
                    raise ValueError(f"Humidity must be between 0 and 100, got {df[col].iloc[0]}")
                elif col in ['Nitrogen', 'Phosphorus', 'Potassium'] and df[col].iloc[0] < 0:
                    raise ValueError(f"{col} cannot be negative")
                elif col == 'Temperature' and not (-10 <= df[col].iloc[0] <= 50):
                    raise ValueError(f"Temperature must be between -10 and 50°C")
            
            # Encode categorical feature
            if df['SoilType'].iloc[0] not in self.label_encoders['SoilType'].classes_:
                raise ValueError(f"Unknown soil type: {df['SoilType'].iloc[0]}")
            
            df['SoilType'] = self.label_encoders['SoilType'].transform(df['SoilType'])
            
            # Scale features
            X_scaled = self.scaler.transform(df)
            
            return X_scaled
            
        except Exception as e:
            raise Exception(f"Error preprocessing input data: {str(e)}")
    
    def get_crop_label(self, encoded_label):
        """
        Convert encoded label back to crop name
        
        Args:
            encoded_label (int): Encoded crop label
            
        Returns:
            str: Crop name
        """
        return self.label_encoders['Crop'].inverse_transform([encoded_label])[0]