"""
MLlib SQLTransformer in Pipeline

Category: transformations
Tags: mllib, sqltransformer, feature-engineering
Status: collected

Applies a SQL query directly to __THIS__ as a reusable MLlib Pipeline stage.
"""

from pyspark.ml.feature import SQLTransformer

sql_trans = SQLTransformer(
    statement="SELECT dept, SUM(salary) AS sum_of_salary FROM __THIS__ GROUP BY dept"
)
sql_trans.transform(df).show()
