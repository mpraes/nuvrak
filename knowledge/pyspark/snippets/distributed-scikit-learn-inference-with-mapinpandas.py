"""
Distributed Scikit-Learn Inference with mapInPandas

Category: performance
Tags: mlflow, scikit-learn, mapInPandas, inference
Status: collected

Loads a scikit-learn model once per partition batch and scores a Spark DataFrame via mapInPandas.
"""

import mlflow.sklearn
import pandas as pd

def predict(iterator):
    model_path = f"runs:/{run_id}/random-forest-model"
    model = mlflow.sklearn.load_model(model_path)
    for features in iterator:
        yield pd.DataFrame(model.predict(features))

df.mapInPandas(predict, "prediction double").show(3)
