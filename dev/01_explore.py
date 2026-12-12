import pandas as pd

df = pd.read_excel("data/survey_raw.xlsx")
print(df.shape)

for col in df.columns:
    print(col)

print(df.iloc[:, 6].value_counts())   # "I fear AI." column
print(df["What is your age group?"].value_counts())
