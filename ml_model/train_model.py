import pickle
from sklearn.ensemble import RandomForestClassifier

# Sample training data

X = [
[1,1,0,1],
[1,0,1,1],
[0,1,1,0],
[1,1,1,1],
[0,0,1,0],
[1,0,0,1]
]

# Disease labels

y = [
"Flu",
"Cold",
"Migraine",
"COVID",
"Healthy",
"Fever"
]

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X,y)

with open(
    "disease_model.pkl",
    "wb"
) as file:
    pickle.dump(model,file)

print("Model created successfully")