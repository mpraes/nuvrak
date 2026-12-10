"""
GraphFrames Connected Components

Category: aggregations
Tags: graphframes, connected-components, graphs
Status: collected

Computes connected components in a GraphFrame and counts vertices per component.
"""

connected_components = graph.connectedComponents()
connected_components.groupBy("component").count().orderBy("count", ascending=False).show()
