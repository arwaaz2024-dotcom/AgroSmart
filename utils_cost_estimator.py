"""
Cost estimation module for fertilizer recommendations
Calculates costs based on crop, fertilizer type, and quantity
"""

from typing import Dict, Any


class CostEstimator:
    """
    Estimates fertilizer costs for recommendations
    """
    
    # Base prices per kg (in USD) - 2024 market rates
    FERTILIZER_PRICES = {
        'Urea': 0.35,
        'DAP': 0.50,
        'MOP': 0.45,
        'SSP': 0.30,
        'NPK_15_15_15': 0.55,
        'NPK_20_10_10': 0.60,
        'NPK_10_26_26': 0.65
    }
    
    # Organic fertilizer prices
    ORGANIC_PRICES = {
        'Compost': 0.20,
        'Vermicompost': 0.40,
        'Bone_Meal': 0.60,
        'Neem_Cake': 0.35,
        'Farm_Manure': 0.15,
        'Seaweed_Extract': 0.80
    }
    
    # Application cost (labor + equipment)
    APPLICATION_COSTS = {
        'chemical': 10,  # USD per hectare
        'organic': 15    # USD per hectare
    }
    
    def estimate_cost(self, crop: str, npk_ratio: str, 
                     quantity_kg: float = None, is_organic: bool = False) -> Dict[str, Any]:
        """
        Estimate total fertilizer cost
        
        Args:
            crop (str): Crop name
            npk_ratio (str): NPK ratio (e.g., '20:10:10')
            quantity_kg (float): Quantity in kg per hectare
            is_organic (bool): Whether to estimate organic fertilizer cost
            
        Returns:
            dict: Cost breakdown including unit price and total cost
        """
        if quantity_kg is None:
            quantity_kg = self._get_default_quantity(crop)
        
        if is_organic:
            return self._estimate_organic_cost(crop, quantity_kg)
        else:
            return self._estimate_chemical_cost(npk_ratio, quantity_kg)
    
    def _estimate_chemical_cost(self, npk_ratio: str, quantity: float) -> Dict[str, Any]:
        """
        Estimate chemical fertilizer cost
        
        Args:
            npk_ratio (str): NPK ratio
            quantity (float): Quantity in kg
            
        Returns:
            dict: Cost details
        """
        # Get fertilizer price key
        price_key = f'NPK_{npk_ratio.replace(":", "_")}'
        
        if price_key not in self.FERTILIZER_PRICES:
            # Use average price if specific ratio not found
            unit_price = 0.50
        else:
            unit_price = self.FERTILIZER_PRICES[price_key]
        
        material_cost = unit_price * quantity
        application_cost = self.APPLICATION_COSTS['chemical']
        total_cost = material_cost + application_cost
        
        return {
            'fertilizer_type': 'Chemical',
            'npk_ratio': npk_ratio,
            'quantity_kg': quantity,
            'cost_per_unit': round(unit_price, 2),
            'material_cost': round(material_cost, 2),
            'application_cost': application_cost,
            'total_cost': round(total_cost, 2),
            'cost_per_ton': round((total_cost / quantity) * 1000, 2) if quantity > 0 else 0
        }
    
    def _estimate_organic_cost(self, crop: str, quantity: float) -> Dict[str, Any]:
        """
        Estimate organic fertilizer cost
        
        Args:
            crop (str): Crop name
            quantity (float): Quantity in kg
            
        Returns:
            dict: Cost details
        """
        # Use average organic fertilizer price
        avg_organic_price = sum(self.ORGANIC_PRICES.values()) / len(self.ORGANIC_PRICES)
        unit_price = avg_organic_price
        
        material_cost = unit_price * quantity
        application_cost = self.APPLICATION_COSTS['organic']
        total_cost = material_cost + application_cost
        
        return {
            'fertilizer_type': 'Organic',
            'crop': crop,
            'quantity_kg': quantity,
            'cost_per_unit': round(unit_price, 2),
            'material_cost': round(material_cost, 2),
            'application_cost': application_cost,
            'total_cost': round(total_cost, 2),
            'cost_per_ton': round((total_cost / quantity) * 1000, 2) if quantity > 0 else 0
        }
    
    def _get_default_quantity(self, crop: str) -> float:
        """
        Get default quantity for crop
        
        Args:
            crop (str): Crop name
            
        Returns:
            float: Default quantity in kg per hectare
        """
        defaults = {
            'Wheat': 150,
            'Rice': 120,
            'Maize': 140
        }
        return defaults.get(crop, 130)
    
    def compare_costs(self, crop: str, npk_ratio: str) -> Dict[str, Any]:
        """
        Compare chemical vs organic fertilizer costs
        
        Args:
            crop (str): Crop name
            npk_ratio (str): NPK ratio
            
        Returns:
            dict: Comparison of chemical and organic costs
        """
        quantity = self._get_default_quantity(crop)
        
        chemical_cost = self._estimate_chemical_cost(npk_ratio, quantity)
        organic_cost = self._estimate_organic_cost(crop, quantity)
        
        price_difference = organic_cost['total_cost'] - chemical_cost['total_cost']
        percentage_difference = (price_difference / chemical_cost['total_cost']) * 100
        
        return {
            'chemical': chemical_cost,
            'organic': organic_cost,
            'price_difference': round(price_difference, 2),
            'percentage_difference': round(percentage_difference, 2),
            'more_expensive': 'Organic' if price_difference > 0 else 'Chemical',
            'recommendation': self._cost_recommendation(percentage_difference)
        }
    
    def _cost_recommendation(self, percentage_diff: float) -> str:
        """
        Provide recommendation based on cost difference
        
        Args:
            percentage_diff (float): Percentage difference
            
        Returns:
            str: Recommendation
        """
        if abs(percentage_diff) < 10:
            return "Chemical and organic costs are comparable"
        elif percentage_diff < 0:
            return "Chemical fertilizer is more cost-effective"
        else:
            return "Organic fertilizer premium is worth the environmental benefits"