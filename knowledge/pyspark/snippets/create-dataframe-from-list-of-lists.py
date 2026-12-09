"""
Create DataFrame from List of Lists

Category: dataframe
Tags: createDataFrame, schema, basics
Status: collected

Creates a PySpark DataFrame from a Python list of lists with inferred column types.
"""

my_grocery_list = [
    ["Banana", 2, 1.74],
    ["Apple", 4, 2.04],
    ["Carrot", 1, 1.09],
    ["Cake", 1, 10.99],
]
df_grocery_list = spark.createDataFrame(
    my_grocery_list, ["Item", "Quantity", "Price"]
)
