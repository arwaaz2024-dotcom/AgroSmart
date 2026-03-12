"""
Prediction module for generating crop and fertilizer recommendations
Loads trained model and provides inference API
"""

import joblib
import os
from typing import Dict, Any
import json


class AgroSmartPredictor:
    """
    Main prediction engine for crop and fertilizer recommendations
    """
    
    def __init__(self, model_path):
        """
        Initialize predictor with trained model
        
        Args:
            model_path (str): Path to saved model file
        """
        self.model_path = model_path
        self.model = None
        self.preprocessor = None
        self._load_model()
    
    def _load_model(self):
        """Load trained model and preprocessor"""
        try:
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(f"Model not found at {self.model_path}")
            
            self.model = joblib.load(self.model_path)
            
            preprocessor_path = self.model_path.replace('.pkl', '_preprocessor.pkl')
            self.preprocessor = joblib.load(preprocessor_path)
            
            print(f"✓ Model loaded successfully from {self.model_path}")
            
        except Exception as e:
            raise Exception(f"Error loading model: {str(e)}")
    
    def predict(self, soil_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate crop and fertilizer recommendations based on soil parameters
        
        Args:
            soil_params (dict): Dictionary containing:
                - Nitrogen: int/float (0-200)
                - Phosphorus: int/float (0-200)
                - Potassium: int/float (0-200)
                - Temperature: int/float (-10 to 50)
                - Humidity: int/float (0-100)
                - pH: int/float (4-9)
                - SoilType: str (Clay, Loam, Sandy)
        
        Returns:
            dict: Structured recommendations including crop, fertilizer, cost, yield
        """
        try:
            # Validate and preprocess input
            processed_data = self.preprocessor.preprocess_inference_data(soil_params)
            
            # Predict crop
            crop_encoded = self.model.predict(processed_data)[0]
            crop_name = self.preprocessor.get_crop_label(crop_encoded)
            
            # Generate recommendations
            from utils.fertilizer_rules import FertilizerRecommender
            from utils.cost_estimator import CostEstimator
            
            fertilizer_recommender = FertilizerRecommender()
            cost_estimator = CostEstimator()
            
            # Get fertilizer recommendation
            fertilizer_rec = fertilizer_recommender.get_recommendation(
                crop_name,
                soil_params['Nitrogen'],
                soil_params['Phosphorus'],
                soil_params['Potassium']
            )
            
            # Get organic option
            organic_option = fertilizer_recommender.get_organic_alternative(crop_name)
            
            # Calculate cost
            cost_info = cost_estimator.estimate_cost(
                crop_name,
                fertilizer_rec['npk_ratio'],
                is_organic=False
            )
            
            organic_cost = cost_estimator.estimate_cost(
                crop_name,
                fertilizer_rec['npk_ratio'],
                is_organic=True
            )
            
            # Estimate yield increase
            yield_increase = self._estimate_yield_increase(
                soil_params['pH'],
                soil_params['Humidity'],
                crop_name
            )
            
            # Assess soil health
            soil_health = self._assess_soil_health(
                soil_params['pH'],
                soil_params['Humidity'],
                soil_params['Nitrogen'],
                soil_params['Phosphorus'],
                soil_params['Potassium']
            )
            
            # Construct response
            response = {
                "success": True,
                "recommended_crop": crop_name,
                "fertilizer": {
                    "chemical": {
                        "npk_ratio": fertilizer_rec['npk_ratio'],
                        "description": fertilizer_rec['description'],
                        "quantity_kg_per_hectare": fertilizer_rec['quantity'],
                        "cost_per_unit": cost_info['cost_per_unit'],
                        "estimated_total_cost": cost_info['total_cost']
                    },
                    "organic": {
                        "recommendation": organic_option['name'],
                        "description": organic_option['description'],
                        "quantity_kg_per_hectare": organic_option['quantity'],
                        "cost_per_unit": organic_cost['cost_per_unit'],
                        "estimated_total_cost": organic_cost['total_cost'],
                        "benefits": organic_option['benefits']
                    }
                },
                "estimated_yield_increase": f"{yield_increase}%",
                "soil_health_status": {
                    "overall_status": soil_health['status'],
                    "ph_level": f"{soil_params['pH']} ({soil_health['ph_assessment']})",
                    "moisture_level": f"{soil_params['Humidity']}% ({soil_health['moisture_assessment']})",
                    "nutrient_balance": soil_health['nutrient_balance'],
                    "recommendations": soil_health['recommendations']
                },
                "input_parameters": soil_params
            }
            
            return response
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to generate recommendations. Please verify input parameters."
            }
    
    def _estimate_yield_increase(self, ph, humidity, crop_name):
        """
        Estimate yield increase based on soil conditions
        
        Args:
            ph (float): Soil pH
            humidity (float): Soil humidity percentage
            crop_name (str): Name of crop
            
        Returns:
            float: Estimated yield increase percentage
        """
        base_yield = 20
        
        # pH adjustment
        if 6.0 <= ph <= 7.5:
            ph_bonus = 15
        elif 5.5 <= ph < 6.0 or 7.5 < ph <= 8.0:
            ph_bonus = 10
        else:
            ph_bonus = 5
        
        # Humidity adjustment
        if 60 <= humidity <= 80:
            humidity_bonus = 10
        elif 50 <= humidity < 60 or 80 < humidity <= 90:
            humidity_bonus = 5
        else:
            humidity_bonus = 0
        
        return base_yield + ph_bonus + humidity_bonus
    
    def _assess_soil_health(self, ph, humidity, n, p, k):
        """
        Assess overall soil health
        
        Args:
            ph (float): Soil pH
            humidity (float): Soil humidity
            n (float): Nitrogen level
            p (float): Phosphorus level
            k (float): Potassium level
            
        Returns:
            dict: Soil health assessment
        """
        # pH Assessment
        if 6.0 <= ph <= 7.5:
            ph_assessment = "Optimal"
            ph_score = 100
        elif 5.5 <= ph < 6.0 or 7.5 < ph <= 8.0:
            ph_assessment = "Acceptable"
            ph_score = 75
        else:
            ph_assessment = "Needs Correction"
            ph_score = 50
        
        # Moisture Assessment
        if 60 <= humidity <= 80:
            moisture_assessment = "Optimal"
            moisture_score = 100
        elif 50 <= humidity < 60 or 80 < humidity <= 90:
            moisture_assessment = "Acceptable"
            moisture_score = 75
        else:
            moisture_assessment = "Needs Adjustment"
            moisture_score = 50
        
        # Nutrient Balance
        total_npk = n + p + k
        if total_npk > 150:
            npk_status = "High"
            npk_score = 80
        elif total_npk > 100:
            npk_status = "Balanced"
            npk_score = 100
        else:
            npk_status = "Low"
            npk_score = 60
        
        # Overall status
        average_score = (ph_score + moisture_score + npk_score) / 3
        
        if average_score >= 85:
            overall_status = "Excellent"
        elif average_score >= 70:
            overall_status = "Good"
        elif average_score >= 50:
            overall_status = "Fair"
        else:
            overall_status = "Poor"
        
        # Recommendations
        recommendations = []
        if ph_score < 75:
            recommendations.append("Adjust soil pH using limestone or sulfur")
        if moisture_score < 75:
            recommendations.append("Improve irrigation or drainage")
        if npk_score < 100:
            recommendations.append("Apply recommended fertilizer to balance nutrients")
        
        if not recommendations:
            recommendations.append("Maintain current soil management practices")
        
        return {
            "status": overall_status,
            "ph_assessment": ph_assessment,
            "moisture_assessment": moisture_assessment,
            "nutrient_balance": npk_status,
            "recommendations": recommendations
        }