"""
Rule-based fertilizer recommendation engine
Provides NPK ratios and recommendations based on crop type and soil conditions
"""

from typing import Dict, Any


class FertilizerRecommender:
    """
    Generates fertilizer recommendations based on crop and soil conditions
    """
    
    # NPK recommendations by crop (N:P:K ratios and quantities)
    CROP_RECOMMENDATIONS = {
        'Wheat': {
            'npk_ratio': '20:10:10',
            'quantity': 150,
            'description': 'High nitrogen for grain filling and plant growth',
            'application_timing': 'Split application: 50% at sowing, 50% at tillering'
        },
        'Rice': {
            'npk_ratio': '60:30:30',
            'quantity': 120,
            'description': 'Balanced NPK for panicle formation and grain development',
            'application_timing': 'Basal application with 2-3 split doses'
        },
        'Maize': {
            'npk_ratio': '15:15:15',
            'quantity': 140,
            'description': 'Balanced nutrition for ear formation and grain quality',
            'application_timing': '50% at planting, 50% at V6 stage'
        }
    }
    
    # Organic alternatives
    ORGANIC_ALTERNATIVES = {
        'Wheat': {
            'name': 'Compost + Bone Meal',
            'description': 'Well-decomposed compost with bone meal for phosphorus',
            'quantity': 200,
            'benefits': ['Improves soil structure', 'Enhances microbial activity', 'Long-term nutrient release']
        },
        'Rice': {
            'name': 'Vermicompost + Seaweed Extract',
            'description': 'Enriched vermicompost with liquid seaweed for micronutrients',
            'quantity': 180,
            'benefits': ['Increases water retention', 'Boosts immunity', 'Improves yield quality']
        },
        'Maize': {
            'name': 'Farm Manure + Neem Cake',
            'description': 'Organic manure with neem cake for natural pest control',
            'quantity': 190,
            'benefits': ['Controls soil-borne pests', 'Enriches organic matter', 'Sustainable farming']
        }
    }
    
    # NPK adjustment factors based on soil levels
    NPK_ADJUSTMENTS = {
        'high': {'N': 0.7, 'P': 0.7, 'K': 0.7},      # Reduce if already high
        'medium': {'N': 1.0, 'P': 1.0, 'K': 1.0},    # Standard dose
        'low': {'N': 1.3, 'P': 1.3, 'K': 1.3}        # Increase if deficient
    }
    
    def get_recommendation(self, crop: str, nitrogen: float, 
                          phosphorus: float, potassium: float) -> Dict[str, Any]:
        """
        Get fertilizer recommendation for a crop
        
        Args:
            crop (str): Crop name
            nitrogen (float): Current soil nitrogen level
            phosphorus (float): Current soil phosphorus level
            potassium (float): Current soil potassium level
            
        Returns:
            dict: Fertilizer recommendation with NPK ratio and quantity
        """
        if crop not in self.CROP_RECOMMENDATIONS:
            # Default recommendation if crop not in database
            return {
                'npk_ratio': '10:10:10',
                'quantity': 100,
                'description': 'Balanced fertilizer recommendation',
                'application_timing': 'Apply in 2-3 split doses'
            }
        
        recommendation = self.CROP_RECOMMENDATIONS[crop].copy()
        
        # Adjust quantities based on current soil levels
        adjustment_factor = self._get_adjustment_factor(nitrogen, phosphorus, potassium)
        recommendation['quantity'] = int(recommendation['quantity'] * adjustment_factor)
        
        return recommendation
    
    def _get_adjustment_factor(self, n: float, p: float, k: float) -> float:
        """
        Calculate adjustment factor based on soil nutrient levels
        
        Args:
            n (float): Nitrogen level
            p (float): Phosphorus level
            k (float): Potassium level
            
        Returns:
            float: Adjustment factor for fertilizer quantity
        """
        avg_npk = (n + p + k) / 3
        
        if avg_npk >= 100:
            return 0.8  # Already sufficient, reduce dose
        elif avg_npk >= 60:
            return 1.0  # Standard dose
        else:
            return 1.2  # Increase dose for deficient soils
    
    def get_organic_alternative(self, crop: str) -> Dict[str, Any]:
        """
        Get organic fertilizer alternative for a crop
        
        Args:
            crop (str): Crop name
            
        Returns:
            dict: Organic fertilizer recommendation
        """
        if crop not in self.ORGANIC_ALTERNATIVES:
            return {
                'name': 'Well-decomposed Compost',
                'description': 'General-purpose organic amendment',
                'quantity': 150,
                'benefits': ['Improves soil structure', 'Sustainable', 'Long-term fertility']
            }
        
        return self.ORGANIC_ALTERNATIVES[crop].copy()
    
    def get_deficiency_recommendations(self, crop: str, 
                                       nitrogen: float, 
                                       phosphorus: float, 
                                       potassium: float) -> Dict[str, str]:
        """
        Identify nutrient deficiencies and provide specific recommendations
        
        Args:
            crop (str): Crop name
            nitrogen (float): Nitrogen level
            phosphorus (float): Phosphorus level
            potassium (float): Potassium level
            
        Returns:
            dict: Specific recommendations for deficient nutrients
        """
        deficiencies = {}
        
        if nitrogen < 40:
            deficiencies['Nitrogen'] = 'Use urea or ammonium sulfate for quick absorption'
        elif nitrogen < 60:
            deficiencies['Nitrogen'] = 'Consider foliar spray of nitrogen to prevent deficiency'
        
        if phosphorus < 20:
            deficiencies['Phosphorus'] = 'Apply diammonium phosphate (DAP) or single superphosphate'
        elif phosphorus < 35:
            deficiencies['Phosphorus'] = 'Increase phosphorus dose at sowing time'
        
        if potassium < 20:
            deficiencies['Potassium'] = 'Use muriate of potash or sulfate of potash'
        elif potassium < 30:
            deficiencies['Potassium'] = 'Consider split application of potassium'
        
        if not deficiencies:
            deficiencies['Overall'] = 'No significant nutrient deficiencies detected'
        
        return deficiencies