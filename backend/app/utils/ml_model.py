import pandas as pd
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data_path = os.path.join(BASE_DIR, "..", "data", "dataset.csv")
data_path = os.path.abspath(data_path)
data = pd.read_csv(data_path)

le_occ = LabelEncoder()
le_cloth = LabelEncoder()

data['occasion'] = le_occ.fit_transform(data['occasion'])
data['cloth'] = le_cloth.fit_transform(data['cloth'])

X = data[['temperature', 'humidity', 'occasion']]
y = data['cloth']

model = RandomForestClassifier()
model.fit(X, y)

def predict_cloth(temp, humidity, occasion):
    # occ_encoded = le_occ.transform([occasion])[0]
    if occasion not in le_occ.classes_:
      occasion = "Casual"   # fallback
    occ_encoded = le_occ.transform([occasion])[0]
    pred = model.predict([[temp, humidity, occ_encoded]])
    return le_cloth.inverse_transform(pred)[0]