# ml_model.py
import numpy as np
from sklearn.linear_model import LinearRegression

def predict_next_week(expense_data):
    """
    Predict next week's expense based on past expense data
    Example: [2000, 2500, 2200, 2700]
    """
    try:
        if len(expense_data) < 2:
            return "Not enough data for prediction."

        X = np.arange(len(expense_data)).reshape(-1, 1)
        y = np.array(expense_data).reshape(-1, 1)

        model = LinearRegression()
        model.fit(X, y)
        next_week = np.array([[len(expense_data)]])
        prediction = model.predict(next_week)
        return round(float(prediction[0][0]), 2)
    except Exception as e:
        return f"Error: {str(e)}"


# quick test
if __name__ == "__main__":
    data = [2000, 2500, 2300, 2700]
    print("Predicted next week expense:", predict_next_week(data))
