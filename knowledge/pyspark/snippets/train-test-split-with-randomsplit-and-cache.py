"""
Train Test Split with randomSplit and Cache

Category: performance
Tags: mllib, randomSplit, cache, training
Status: collected

Splits a DataFrame into training and test sets with a seed, caches train, and fits a pipeline.
"""

train, test = food.randomSplit([0.7, 0.3], 13)
train.cache()
food_pipeline_model = food_pipeline.fit(train)
results = food_pipeline_model.transform(test)
