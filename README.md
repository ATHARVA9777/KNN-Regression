# **KNN-Regression**

# House Price Estimator with KNN Regression
 
This project predicts house prices with a K-Nearest Neighbors (KNN) regression model and serves the predictions through a Flask web app. Describe a home with sliders and buttons, and the app estimates its price from the 9 most similar houses in the training data.
 
## How it works
 
1. The notebook loads the [Home Value Insights](https://www.kaggle.com/datasets/prokshitha/home-value-insights) dataset from Kaggle (1,000 houses).
2. It splits the data into 800 houses for training and 200 for testing.
3. It trains `KNeighborsRegressor(n_neighbors=9)` and saves it as `knnregression.pkl`.
4. The Flask app loads the saved model and returns a price for the details you enter.
 
On the test set the model has an **R² score of about 0.984**.
 
## Inputs
 
| Feature | Range in the app |
|---|---|
| Living area (sq ft) | 500 to 5,000 |
| Bedrooms | 1 to 5 |
| Bathrooms | 1 to 3 |
| Year built | 1950 to 2022 |
| Lot size (acres) | 0.5 to 5.0 |
| Garage size (cars) | 0 to 2 |
| Neighbourhood quality | 1 to 10 |
 
## Project files
 
| File | Purpose |
|---|---|
| `knnregression.ipynb` | Data exploration, training and evaluation |
| `knnregression.pkl` | Trained model |
| `app.py` | Flask backend and React front end |
| `requirements.txt` | Python dependencies |
 
## Run it locally
 
```bash
git clone https://github.com/ATHARVA9777/KNN-Regression.git
cd KNN-Regression
pip install -r requirements.txt
python app.py
```
 
Then open http://127.0.0.1:5001. The page needs an internet connection to load React and fonts.
 
The model was saved with scikit-learn 1.10.0, so use that version to avoid compatibility warnings.
 
## API
 
`POST /predict` accepts JSON:
 
```json
{
  "Square_Footage": 2500,
  "Num_Bedrooms": 3,
  "Num_Bathrooms": 2,
  "Year_Built": 1995,
  "Lot_Size": 2.5,
  "Garage_Size": 1,
  "Neighborhood_Quality": 6
}
```
 
It returns `{"price": ...}`, or `{"error": "..."}` with status 400 for missing or out-of-range values.
 
## Limitation and next step
 
The features are not scaled, so living area dominates the distance calculation and the other inputs have little effect on the estimate. Adding `StandardScaler` in a scikit-learn pipeline, then retraining and re-evaluating, is the recommended next step.
 
