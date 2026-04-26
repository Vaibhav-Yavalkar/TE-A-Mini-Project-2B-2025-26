import pandas as pd
df = pd.read_csv('SageMaker_Flight_Prediction/Dataset/test.csv')
print("Columns in Dataset/test.csv:", df.columns.tolist())
