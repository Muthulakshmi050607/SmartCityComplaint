import pandas as pd
import numpy as np
import joblib

from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

from src.preprocess import clean_text
from src.embed import embed


def train():
    df = pd.read_csv("data/raw/complaints.csv")
    df["clean"] = df["complaint_text"].apply(clean_text)

    X = np.asarray(embed(df["clean"].tolist()))
    y = df["department"].astype(str).to_numpy()

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    clf = LogisticRegression(max_iter=1000, C=1.0)
    clf.fit(X_train, y_train)

    preds = clf.predict(X_test)
    print(classification_report(y_test, preds))

    joblib.dump(clf, "models/dept_classifier.pkl")
    print("Department model saved!")


if __name__ == "__main__":
    train()