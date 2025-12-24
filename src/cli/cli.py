"""
Command-line interface for the Research and Knowledge Distillation System
Provides tools for research (Phase A) and distillation (Phase B)
"""

import argparse
import configparser
import json
import os
from datetime import datetime
from ..graph.graph_db import GraphDB, Node
import requests

# Load configuration
from ..config.config_manager import get_config
config_obj = get_config()
config = config_obj.config  # Access the raw ConfigParser object

API_BASE_URL = f"http://localhost:{config.get('integration', 'api_port', fallback='8080')}/api"

def add_research_material(content, source="manual"):
    """Add a research material via API"""
    payload = {
        'content': content,
        'source': source
    }

    response = requests.post(f"{API_BASE_URL}/research/materials", json=payload)
    if response.status_code == 201:
        result = response.json()
        print(f"Added research material with ID: {result['id']}")
        return result['id']
    else:
        print(f"Error adding research material: {response.text}")
        return None

def add_finding(content, related_materials=None):
    """Add a research finding via API"""
    payload = {
        'content': content,
        'related_materials': related_materials or []
    }

    response = requests.post(f"{API_BASE_URL}/research/findings", json=payload)
    if response.status_code == 201:
        result = response.json()
        print(f"Added finding with ID: {result['id']}")
        return result['id']
    else:
        print(f"Error adding finding: {response.text}")
        return None

def add_knowledge(content, source_findings=None):
    """Add distilled knowledge via API"""
    payload = {
        'content': content,
        'source_findings': source_findings or []
    }

    response = requests.post(f"{API_BASE_URL}/distillation/knowledge", json=payload)
    if response.status_code == 201:
        result = response.json()
        print(f"Added knowledge with ID: {result['id']}")
        return result['id']
    else:
        print(f"Error adding knowledge: {response.text}")
        return None

def add_wisdom(content, related_knowledge=None):
    """Add distilled wisdom via API"""
    payload = {
        'content': content,
        'related_knowledge': related_knowledge or []
    }

    response = requests.post(f"{API_BASE_URL}/distillation/wisdom", json=payload)
    if response.status_code == 201:
        result = response.json()
        print(f"Added wisdom with ID: {result['id']}")
        return result['id']
    else:
        print(f"Error adding wisdom: {response.text}")
        return None

def search_content(query):
    """Search for content in the graph"""
    response = requests.post(f"{API_BASE_URL}/search", json={'query': query})
    if response.status_code == 200:
        results = response.json()
        print(f"Found {len(results)} results for query '{query}':")
        for result in results:
            print(f"  - {result['id']}: {result['type']} - {str(result['content'])[:100]}...")
    else:
        print(f"Error searching: {response.text}")

def list_nodes(node_type=None):
    """List nodes, optionally filtered by type"""
    url = f"{API_BASE_URL}/nodes"
    if node_type:
        url += f"?type={node_type}"

    response = requests.get(url)
    if response.status_code == 200:
        results = response.json()
        print(f"Found {len(results)} nodes of type '{node_type or 'all'}':")
        for result in results:
            print(f"  - {result['id']}: {result['type']} - {str(result['content'])[:100]}...")
    else:
        print(f"Error listing nodes: {response.text}")

def get_node_details(node_id):
    """Get details for a specific node"""
    response = requests.get(f"{API_BASE_URL}/nodes/{node_id}")
    if response.status_code == 200:
        result = response.json()
        print(f"Node {result['id']} ({result['type']}):")
        print(f"  Content: {result['content']}")
        print(f"  Metadata: {result['metadata']}")
        print(f"  Created: {result['created_at']}")
        print(f"  Updated: {result['updated_at']}")
    else:
        print(f"Error getting node details: {response.text}")

def get_neighbors(node_id):
    """Get neighbors of a specific node"""
    response = requests.get(f"{API_BASE_URL}/nodes/{node_id}/neighbors")
    if response.status_code == 200:
        results = response.json()
        print(f"Node {node_id} has {len(results)} neighbors:")
        for result in results:
            print(f"  - {result['id']}: {result['type']} - {str(result['content'])[:100]}...")
    else:
        print(f"Error getting neighbors: {response.text}")

def main():
    parser = argparse.ArgumentParser(description='Research and Knowledge Distillation System CLI')
    parser.add_argument('--config', default='config.ini', help='Configuration file path')

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Research commands
    research_parser = subparsers.add_parser('research', help='Research phase operations')
    research_subparsers = research_parser.add_subparsers(dest='research_cmd')

    add_material_parser = research_subparsers.add_parser('add-material', help='Add research material')
    add_material_parser.add_argument('--content', required=True, help='Content of the material')
    add_material_parser.add_argument('--source', default='manual', help='Source of the material')

    add_finding_parser = research_subparsers.add_parser('add-finding', help='Add research finding')
    add_finding_parser.add_argument('--content', required=True, help='Content of the finding')
    add_finding_parser.add_argument('--materials', nargs='*', help='Related material IDs')

    # Distillation commands
    distill_parser = subparsers.add_parser('distill', help='Distillation phase operations')
    distill_subparsers = distill_parser.add_subparsers(dest='distill_cmd')

    add_knowledge_parser = distill_subparsers.add_parser('add-knowledge', help='Add knowledge')
    add_knowledge_parser.add_argument('--content', required=True, help='Content of the knowledge')
    add_knowledge_parser.add_argument('--findings', nargs='*', help='Source finding IDs')

    add_wisdom_parser = distill_subparsers.add_parser('add-wisdom', help='Add wisdom')
    add_wisdom_parser.add_argument('--content', required=True, help='Content of the wisdom')
    add_wisdom_parser.add_argument('--knowledge', nargs='*', help='Related knowledge IDs')

    # Query commands
    query_parser = subparsers.add_parser('query', help='Query operations')
    query_subparsers = query_parser.add_subparsers(dest='query_cmd')

    search_parser = query_subparsers.add_parser('search', help='Search content')
    search_parser.add_argument('--query', required=True, help='Search query')

    list_parser = query_subparsers.add_parser('list', help='List nodes')
    list_parser.add_argument('--type', help='Filter by node type')

    get_parser = query_subparsers.add_parser('get', help='Get node details')
    get_parser.add_argument('--id', required=True, help='Node ID')

    neighbors_parser = query_subparsers.add_parser('neighbors', help='Get node neighbors')
    neighbors_parser.add_argument('--id', required=True, help='Node ID')

    args = parser.parse_args()

    if args.command == 'research':
        if args.research_cmd == 'add-material':
            add_research_material(args.content, args.source)
        elif args.research_cmd == 'add-finding':
            add_finding(args.content, args.materials)

    elif args.command == 'distill':
        if args.distill_cmd == 'add-knowledge':
            add_knowledge(args.content, args.findings)
        elif args.distill_cmd == 'add-wisdom':
            add_wisdom(args.content, args.knowledge)

    elif args.command == 'query':
        if args.query_cmd == 'search':
            search_content(args.query)
        elif args.query_cmd == 'list':
            list_nodes(args.type)
        elif args.query_cmd == 'get':
            get_node_details(args.id)
        elif args.query_cmd == 'neighbors':
            get_neighbors(args.id)

if __name__ == '__main__':
    main()