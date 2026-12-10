"""
Parallel Scikit-Learn GridSearchCV on Spark

Category: performance
Tags: scikit-learn, joblibspark, GridSearchCV, tuning
Status: collected

Registers the Spark joblib backend to distribute scikit-learn GridSearchCV cross-validation.
"""

from joblibspark import register_spark
from joblib import parallel_backend
from sklearn.model_selection import GridSearchCV

register_spark()
gscv = GridSearchCV(rf, param_grid, cv=3)
with parallel_backend("spark", n_jobs=3):
    gscv.fit(X_train, y_train)
