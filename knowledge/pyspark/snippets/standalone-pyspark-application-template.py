"""
Standalone PySpark Application Template

Category: dataframe
Tags: spark-submit, sparkconf, sparkcontext, template
Status: collected

Standard driver script skeleton with SparkConf and SparkContext for spark-submit execution.
"""

from pyspark import SparkConf, SparkContext

APP_NAME = "My Spark Application"

def main(sc):
    pass

if __name__ == "__main__":
    conf = SparkConf().setAppName(APP_NAME).setMaster("local[*]")
    sc = SparkContext(conf=conf)
    main(sc)
