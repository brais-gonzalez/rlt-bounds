from sqlalchemy import create_engine
import pandas as pd
import json
import os
import subprocess
import networkx as nx
import networkx.algorithms.community as nx_comm
import networkx.algorithms.approximation as nx_app
import networkx.algorithms.centrality as nx_cen
import igraph as ig
import numpy as np
from itertools import chain
import math
from progress.bar import IncrementalBar

problems = [] # A list with the names of the problems to compute their features

bar = IncrementalBar("Computing  features", max=len(problems))
for prob in problems:
    print(prob)
    problem = prob + ".nl"
    subprocess.run("./raposa ../nl/" + problem + " -maxtime=600 -getinfo=" + problem.replace(".nl",".json"), shell=True)

    with open(problem.replace(".nl",".json"),'r') as info:
        data = json.load(info)

    for type in ['intersection', 'alternative']:
        with open(problem.replace('.nl', '-' + type + '.graph'),'rb') as file:
            G = nx.read_adjlist(file)
            g = ig.Graph.from_networkx(G)
                
            data.update({type+'_graph_density': nx.density(G)})
            data.update({type+'_graph_transitivity': nx.transitivity(G)})
            if not nx.is_empty(G):
                partition=nx_comm.greedy_modularity_communities(G)
                data.update({type+'_greedy_max_modularity': nx_comm.modularity(G,partition)})
            else:
                data.update({type+'_greedy_max_modularity': 0})
            data.update({type+'_graph_treewidth': nx_app.treewidth_min_fill_in(G)[0]})

            nodes=np.array(G.nodes())
            if (type=="intersection"):
                nodes=nodes.astype(int)
            nodesOrder=np.argsort(nodes)
            n=G.number_of_nodes()
            
            # Degree centrality (equal for all graphs)
            aux=nx_cen.degree_centrality(G)
            aux2=[]
            for i in nodesOrder:
                aux2.append(aux[str(nodes[i])])
            data.update({type+'_nodes_degree_centrality': aux2})

            # Betweenness centrality (equal for all graphs)
            aux=nx_cen.betweenness_centrality(G)
            aux2=[]
            for i in nodesOrder:
                aux2.append(aux[str(nodes[i])])
            data.update({type+'_nodes_betweenness_centrality': aux2})
           
            # Closeness centrality (different for non-connected graphs)
            # Connected graphs
            if nx.is_connected(G):
                res=nx_cen.closeness_centrality(G)
            # Non-connected graphs
            else:
                subgraphs = [G.subgraph(c).copy() for c in nx.connected_components(G)]
                measure = [nx_cen.closeness_centrality(subG) for subG in subgraphs]
                cons = [subG.number_of_nodes()/n for subG in subgraphs]
                for i in range(len(cons)):
                    for key in measure[i]:
                        measure[i][key] *= cons[i]
                res={}
                for i in measure:
                    res.update(i)
            finalRes=[]
            for i in nodesOrder:
                finalRes.append(res[str(nodes[i])])
            data.update({type+'_nodes_closeness_centrality': finalRes})
           
            # Eigenvector centrality (different for non-connected graphs)
            # Connected graphs
            if nx.is_connected(G):
                res=nx_cen.eigenvector_centrality(G, max_iter=10000000)
            # Non-connected graphs
            else:
                subgraphs = [G.subgraph(c).copy() for c in nx.connected_components(G)]
                measure = [nx_cen.eigenvector_centrality(subG, max_iter=10000000) for subG in subgraphs]
                cons = [subG.number_of_nodes()/n for subG in subgraphs]
                for i in range(len(cons)):
                    for key in measure[i]:
                        measure[i][key] *= cons[i]
                res={}
                for i in measure:
                    res.update(i)
            finalRes=[]
            for i in nodesOrder:
                finalRes.append(res[str(nodes[i])])
            data.update({type+'_nodes_eigenvector_centrality': finalRes})
            
            # igraph
            nodes=np.array(G.nodes())
            if (type=="intersection"):
                nodes=nodes.astype(int)
            nodesOrder=np.argsort(nodes)
            n=g.vcount()
            
            # Degree centrality (equal for all graphs)
            if n>1:
                aux=(pd.Series(g.degree())/(n-1)).tolist()
            else:
                aux=g.degree()
            aux2=[]
            for i in nodesOrder:
                aux2.append(aux[i])
            data.update({type+'_igraph_nodes_degree_centrality': aux2})
            
            # Betweenness centrality (equal for all graphs)
            if n>2:
                aux=(pd.Series(g.betweenness())*2/((n-1)*(n-2))).tolist()
            else:
                aux=g.betweenness()
            aux2=[]
            for i in nodesOrder:
                aux2.append(aux[i])
            data.update({type+'_igraph_nodes_betweenness_centrality': aux2})
            
            # Closeness centrality (different for non-connected graphs)
            # Connected graphs
            if g.is_connected():
                res=g.closeness()
                res = [0 if math.isnan(x) else x for x in res]
            # Non-connected graphs
            else:
                subgraphs = g.connected_components().subgraphs()
                res = [(pd.Series(subg.closeness())*subg.vcount()/n).tolist() for subg in subgraphs]
                res = list(chain(*res))
                res = [0 if math.isnan(x) else x for x in res]
            finalRes=[]
            for i in nodesOrder:
                finalRes.append(res[i])
            data.update({type+'_igraph_nodes_closeness_centrality': finalRes})
           
            # Eigenvector centrality (different for non-connected graphs)
            # Connected graphs
            if g.is_connected():
                res=g.eigenvector_centrality(scale=False)
                res = [0 if math.isnan(x) else x for x in res]
            # Non-connected graphs
            else:
                subgraphs = g.connected_components().subgraphs()
                res = [(pd.Series(subg.eigenvector_centrality(scale=False))*subg.vcount()/n).tolist() for subg in subgraphs]
                res = list(chain(*res))
                res = [0 if math.isnan(x) else x for x in res]
            finalRes=[]
            for i in nodesOrder:
                finalRes.append(res[i])
            data.update({type+'_igraph_nodes_eigenvector_centrality': finalRes})
                
    with open(problem.replace(".nl",".json"),'w') as info:
        json.dump(data, info, indent=4, ensure_ascii=False)
    os.remove(problem.replace('.nl', '-intersection.graph'))
    os.remove(problem.replace('.nl', '-alternative.graph'))

    bar.next()
bar.finish()

