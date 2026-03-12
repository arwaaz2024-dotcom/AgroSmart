"""
Flask REST API for AgroSmart Fertilizer Recommendation System
Provides endpoints for crop and fertilizer recommendations
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from model.predictor import AgroSmartPredictor

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize predictor
MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'model', 'saved_model.pkl')

try:
    predictor = AgroSmartPredictor(MODEL_PATH)
    model_loaded = True
except Exception as e:
    print(f"Warning: Could not load model - {str(e)}")
    model_loaded = False
    predictor = None


@app.route('/', methods=['GET'])
def home():
    """Home endpoint - API information"""
    return jsonify({
        'service': 'AgroSmart Fertilizer Recommendation System',
        'version': '1.0.0',
        'status': 'Model Loaded' if model_loaded else 'Model Not Loaded',
        'endpoints': {
            'POST /api/recommend': 'Get crop and fertilizer recommendations',
            'GET /api/health': 'Check API health status',
            'GET /api/crops': 'List supported crops',
            'POST /api/validate': 'Validate input parameters'
        }
    }), 200


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'model_status': 'loaded' if model_loaded else 'not_loaded'
    }), 200


@app.route('/api/crops', methods=['GET'])
def get_supported_crops():
    """Get list of supported crops"""
    supported_crops = ['Wheat', 'Rice', 'Maize']
    
    return jsonify({
        'success': True,
        'supported_crops': supported_crops,
        'count': len(supported_crops)
    }), 200


@app.route('/api/validate', methods=['POST'])
def validate_input():
    """
    Validate input parameters without making prediction
    
    Expected JSON:
    {
        "Nitrogen": 50,
        "Phosphorus": 40,
        "Potassium": 40,
        "Temperature": 20,
        "Humidity": 70,
        "pH": 6.5,
        "SoilType": "Clay"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No JSON data provided'
            }), 400
        
        # Validate required fields
        required_fields = ['Nitrogen', 'Phosphorus', 'Potassium', 
                          'Temperature', 'Humidity', 'pH', 'SoilType']
        
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({
                'success': False,
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Validate value ranges
        validation_rules = {
            'Nitrogen': (0, 200, 'Nitrogen must be between 0-200'),
            'Phosphorus': (0, 200, 'Phosphorus must be between 0-200'),
            'Potassium': (0, 200, 'Potassium must be between 0-200'),
            'Temperature': (-10, 50, 'Temperature must be between -10 to 50°C'),
            'Humidity': (0, 100, 'Humidity must be between 0-100%'),
            'pH': (4, 9, 'pH must be between 4-9')
        }
        
        errors = []
        for field, (min_val, max_val, message) in validation_rules.items():
            try:
                value = float(data[field])
                if not (min_val <= value <= max_val):
                    errors.append(message)
            except (ValueError, TypeError):
                errors.append(f'{field} must be numeric')
        
        # Validate soil type
        valid_soil_types = ['Clay', 'Loam', 'Sandy']
        if data['SoilType'] not in valid_soil_types:
            errors.append(f"SoilType must be one of: {', '.join(valid_soil_types)}")
        
        if errors:
            return jsonify({
                'success': False,
                'errors': errors
            }), 400
        
        return jsonify({
            'success': True,
            'message': 'Input validation passed',
            'data': data
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/recommend', methods=['POST'])
def get_recommendation():
    """
    Main endpoint for crop and fertilizer recommendations
    
    Expected JSON:
    {
        "Nitrogen": 50,
        "Phosphorus": 40,
        "Potassium": 40,
        "Temperature": 20,
        "Humidity": 70,
        "pH": 6.5,
        "SoilType": "Clay"
    }
    """
    try:
        # Check if model is loaded
        if not model_loaded or predictor is None:
            return jsonify({
                'success': False,
                'error': 'Prediction model not loaded',
                'message': 'Please train and save the model before making predictions'
            }), 503
        
        # Get JSON data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No JSON data provided',
                'expected_fields': {
                    'Nitrogen': 'int/float (0-200)',
                    'Phosphorus': 'int/float (0-200)',
                    'Potassium': 'int/float (0-200)',
                    'Temperature': 'int/float (-10 to 50)',
                    'Humidity': 'int/float (0-100)',
                    'pH': 'int/float (4-9)',
                    'SoilType': 'str (Clay, Loam, Sandy)'
                }
            }), 400
        
        # Convert string numbers to float/int
        try:
            data['Nitrogen'] = float(data.get('Nitrogen', 0))
            data['Phosphorus'] = float(data.get('Phosphorus', 0))
            data['Potassium'] = float(data.get('Potassium', 0))
            data['Temperature'] = float(data.get('Temperature', 0))
            data['Humidity'] = float(data.get('Humidity', 0))
            data['pH'] = float(data.get('pH', 0))
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'error': 'Numeric fields must contain valid numbers'
            }), 400
        
        # Get prediction
        recommendation = predictor.predict(data)
        
        return jsonify(recommendation), 200 if recommendation['success'] else 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'message': 'An unexpected error occurred during prediction'
        }), 500


@app.route('/api/batch-recommend', methods=['POST'])
def batch_recommend():
    """
    Batch recommendations for multiple soil samples
    
    Expected JSON:
    {
        "samples": [
            { soil_parameters_1 },
            { soil_parameters_2 },
            ...
        ]
    }
    """
    try:
        if not model_loaded or predictor is None:
            return jsonify({
                'success': False,
                'error': 'Prediction model not loaded'
            }), 503
        
        data = request.get_json()
        samples = data.get('samples', [])
        
        if not samples or not isinstance(samples, list):
            return jsonify({
                'success': False,
                'error': 'Please provide a list of samples'
            }), 400
        
        results = []
        errors = []
        
        for idx, sample in enumerate(samples):
            try:
                result = predictor.predict(sample)
                results.append({
                    'sample_id': idx,
                    'result': result
                })
            except Exception as e:
                errors.append({
                    'sample_id': idx,
                    'error': str(e)
                })
        
        return jsonify({
            'success': len(errors) == 0,
            'total_samples': len(samples),
            'successful': len(results),
            'failed': len(errors),
            'results': results,
            'errors': errors if errors else None
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found',
        'message': 'Please check the API documentation for valid endpoints'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'success': False,
        'error': 'Internal server error',
        'message': 'An unexpected error occurred'
    }), 500


if __name__ == '__main__':
    print("=" * 60)
    print("AgroSmart Fertilizer Recommendation System API")
    print("=" * 60)
    print(f"Model Status: {'✓ Loaded' if model_loaded else '✗ Not Loaded'}")
    print("Starting Flask server on http://localhost:5000")
    print("=" * 60)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=True
    )