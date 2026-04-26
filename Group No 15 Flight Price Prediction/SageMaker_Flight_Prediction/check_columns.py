import pandas as pd
df = pd.read_csv('SageMaker_Flight_Prediction/train.csv')
print("Columns in train.csv:", df.columns.tolist())
