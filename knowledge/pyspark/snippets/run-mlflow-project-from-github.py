"""
Run MLflow Project from GitHub

Category: workflows
Tags: mlflow, projects, reproducibility, github
Status: collected

Executes a remote MLflow project with custom hyperparameter overrides.
"""

import mlflow

mlflow.run(
    "https://github.com/databricks/LearningSparkV2/#mlflow-project-example",
    parameters={"max_depth": 5, "num_trees": 100},
)
