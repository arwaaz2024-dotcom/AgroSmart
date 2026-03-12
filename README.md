# AgroSmart - Fertilizer Recommendation System (MVP)

An AI-powered agricultural web application that analyzes soil and environmental parameters to recommend suitable crops and fertilizers.

## Features

✅ **Crop Prediction**: ML-based classification of best-suited crops  
✅ **Fertilizer Recommendations**: NPK ratio calculations based on soil conditions  
✅ **Organic Alternatives**: Recommendations for organic fertilizers with benefits  
✅ **Cost Estimation**: Calculates chemical and organic fertilizer costs  
✅ **Yield Projection**: Estimates potential yield increase  
✅ **Soil Health Assessment**: Provides comprehensive soil health indicators  
✅ **REST API**: Production-ready Flask API with multiple endpoints  
✅ **Batch Processing**: Support for multiple soil sample predictions  

## Project Structure

```
agrosmart/
├── data/
│   └── soil_dataset.csv           # Training dataset
├── model/
│   ├── train_model.py             # Model training script
│   ├── predictor.py               # Prediction engine
│   ├── data_preprocessor.py       # Data preprocessing
│   └── saved_model.pkl            # Trained model
├── utils/
│   ├── fertilizer_rules.py        # Rule-based recommendations
│   └── cost_estimator.py          # Cost calculation engine
├── api/
│   └── app.py                     # Flask REST API
├── requirements.txt               # Python dependencies
├── main.py                        # Setup & execution script
├── .env                           # Configuration
└── README.md                      # Documentation
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Setup Instructions

1. **Clone the repository**
```bash
git clone <repository-url>
cd agrosmart
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run setup script**
```bash
python main.py
```

This will:
- Create project directories
- Train the ML model
- Save the trained model
- Run test predictions

## Usage

### Option 1: Using the Main Script

```bash
python main.py
```

### Option 2: Starting the Flask API Server

```bash
python api/app.py
```

The API will be available at `http://localhost:5000`

## API Endpoints

### 1. **Home / Information**
```
GET /
```
Returns API information and available endpoints.

### 2. **Health Check**
```
GET /api/health
```
Check API and model status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-03-12T10:30:00",
  "model_status": "loaded"
}
```

### 3. **Get Supported Crops**
```
GET /api/crops
```

**Response:**
```json
{
  "success": true,
  "supported_crops": ["Wheat", "Rice", "Maize"],
  "count": 3
}
```

### 4. **Validate Input Parameters**
```
POST /api/validate
```

**Request Body:**
```json
{
  "Nitrogen": 50,
  "Phosphorus": 40,
  "Potassium": 40,
  "Temperature": 20,
  "Humidity": 70,
  "pH": 6.5,
  "SoilType": "Clay"
}
```

**Response (Success):**
```json
{
  "success": true,
  "message": "Input validation passed",
  "data": { /* input data */ }
}
```

### 5. **Get Recommendations** ⭐ Main Endpoint
```
POST /api/recommend
```

**Request Body:**
```json
{
  "Nitrogen": 50,
  "Phosphorus": 40,
  "Potassium": 40,
  "Temperature": 20,
  "Humidity": 70,
  "pH": 6.5,
  "SoilType": "Clay"
}
```

**Response (Success):**
```json
{
  "success": true,
  "recommended_crop": "Wheat",
  "fertilizer": {
    "chemical": {
      "npk_ratio": "20:10:10",
      "description": "High nitrogen for grain filling",
      "quantity_kg_per_hectare": 150,
      "cost_per_unit": 0.60,
      "estimated_total_cost": 100.00
    },
    "organic": {
      "recommendation": "Compost + Bone Meal",
      "description": "Well-decomposed compost with bone meal",
      "quantity_kg_per_hectare": 200,
      "cost_per_unit": 0.30,
      "estimated_total_cost": 75.00,
      "benefits": [
        "Improves soil structure",
        "Enhances microbial activity"
      ]
    }
  },
  "estimated_yield_increase": "35%",
  "soil_health_status": {
    "overall_status": "Good",
    "ph_level": "6.5 (Optimal)",
    "moisture_level": "70% (Optimal)",
    "nutrient_balance": "Balanced",
    "recommendations": [
      "Maintain current soil management practices"
    ]
  },
  "input_parameters": { /* echoed input */ }
}
```

### 6. **Batch Recommendations**
```
POST /api/batch-recommend
```

**Request Body:**
```json
{
  "samples": [
    { /* soil parameters 1 */ },
    { /* soil parameters 2 */ },
    { /* soil parameters 3 */ }
  ]
}
```

**Response:**
```json
{
  "success": true,
  "total_samples": 3,
  "successful": 3,
  "failed": 0,
  "results": [ /* array of results */ ]
}
```

## Input Parameters Reference

| Parameter | Type | Range | Unit | Description |
|-----------|------|-------|------|-------------|
| Nitrogen | float | 0-200 | ppm | Soil nitrogen content |
| Phosphorus | float | 0-200 | ppm | Soil phosphorus content |
| Potassium | float | 0-200 | ppm | Soil potassium content |
| Temperature | float | -10 to 50 | °C | Ambient temperature |
| Humidity | float | 0-100 | % | Soil moisture percentage |
| pH | float | 4-9 | - | Soil pH level |
| SoilType | string | Clay, Loam, Sandy | - | Type of soil |

## Model Architecture

### Machine Learning Model
- **Algorithm**: Random Forest Classifier
- **Features**: 7 (N, P, K, Temperature, Humidity, pH, SoilType)
- **Target**: Crop type
- **Trees**: 100
- **Max Depth**: 15

### Data Preprocessing
1. Missing value imputation
2. Categorical encoding (Label Encoder)
3. Feature scaling (StandardScaler)

## Examples

### Using Python Requests

```python
import requests
import json

API_URL = "http://localhost:5000/api/recommend"

payload = {
    "Nitrogen": 50,
    "Phosphorus": 40,
    "Potassium": 40,
    "Temperature": 20,
    "Humidity": 70,
    "pH": 6.5,
    "SoilType": "Clay"
}

response = requests.post(API_URL, json=payload)
recommendations = response.json()

print(f"Recommended Crop: {recommendations['recommended_crop']}")
print(f"Fertilizer Cost: ${recommendations['fertilizer']['chemical']['estimated_total_cost']}")
print(f"Soil Health: {recommendations['soil_health_status']['overall_status']}")
```

### Using cURL

```bash
curl -X POST http://localhost:5000/api/recommend \
  -H "Content-Type: application/json" \
  -d '{
    "Nitrogen": 50,
    "Phosphorus": 40,
    "Potassium": 40,
    "Temperature": 20,
    "Humidity": 70,
    "pH": 6.5,
    "SoilType": "Clay"
  }'
```

## Error