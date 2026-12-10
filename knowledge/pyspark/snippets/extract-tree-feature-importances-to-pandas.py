"""
Extract Tree Feature Importances to Pandas

Category: dataframe
Tags: mllib, feature-importance, decision-tree, pandas
Status: collected

Pairs VectorAssembler input columns with tree model featureImportances sorted descending.
"""

import pandas as pd

featureImp = pd.DataFrame(
    list(zip(vecAssembler.getInputCols(), dtModel.featureImportances)),
    columns=["feature", "importance"],
)
featureImp.sort_values(by="importance", ascending=False)
