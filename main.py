from fastapi import FastAPI, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Pipeline(BaseModel):
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}

@app.post('/pipelines/parse')
def parse_pipeline(pipeline: Pipeline):
    nodes = pipeline.nodes
    edges = pipeline.edges
    
    num_nodes = len(nodes)
    num_edges = len(edges)
    
    # DAG check
    adj = {node['id']: [] for node in nodes}
    for edge in edges:
        if edge['source'] in adj:
            adj[edge['source']].append(edge['target'])
            
    visited = set()
    rec_stack = set()
    
    def is_cyclic(node):
        visited.add(node)
        rec_stack.add(node)
        for neighbor in adj.get(node, []):
            if neighbor not in visited:
                if is_cyclic(neighbor): return True
            elif neighbor in rec_stack: return True
        rec_stack.remove(node)
        return False
    
    is_dag = not any(is_cyclic(node['id']) for node in nodes if node['id'] not in visited)
    
    return {'num_nodes': num_nodes, 'num_edges': num_edges, 'is_dag': is_dag}




