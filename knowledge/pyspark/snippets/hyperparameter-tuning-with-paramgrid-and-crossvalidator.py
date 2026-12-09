"""
Hyperparameter Tuning with ParamGrid and CrossValidator

Category: transformations
Tags: mllib, cross-validation, param-grid, tuning
Status: collected

Builds a hyperparameter grid and runs K-fold cross-validation to select the best pipeline model.
"""

from pyspark.ml.tuning import ParamGridBuilder, CrossValidator

grid_search = ParamGridBuilder().addGrid(lr.elasticNetParam, [0.0, 1.0]).build()
cv = CrossValidator(
    estimator=food_pipeline,
    estimatorParamMaps=grid_search,
    evaluator=evaluator,
    numFolds=3,
    seed=13,
    collectSubModels=True,
)
cv_model = cv.fit(train)
best_model = cv_model.bestModel
