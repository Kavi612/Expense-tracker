import pandas as pd

def load_expenses():
    try:
        return pd.read_csv("data/expenses.csv")
    except FileNotFoundError:
        return pd.DataFrame()
