"""
API for the Research and Knowledge Distillation System
Provides endpoints for information, memory, and graph operations
"""

from flask import Flask, request, jsonify
import configparser
import os
from ..graph.graph_db import GraphDB, Node, Edge
import uuid

# Load configuration
from ..config.config_manager import get_config
config = get_config().config  # Access the raw ConfigParser object

app = Flask(__name__)

# Initialize the graph database
graph_db = GraphDB()

# API Routes

@app.route('/api/nodes', methods=['POST'])
def create_node():
    """Create a new node in the graph"""
    data = request.json
    node_type = data.get('type', 'information')
    content = data.get('content')
    metadata = data.get('metadata', {})

    node = Node(node_type=node_type, content=content, metadata=metadata)
    node_id = graph_db.add_node(node)

    return jsonify({
        'id': node_id,
        'type': node_type,
        'content': content,
        'metadata': metadata
    }), 201


@app.route('/api/nodes/<node_id>', methods=['GET'])
def get_node(node_id):
    """Get a node by ID"""
    node = graph_db.get_node(node_id)
    if not node:
        return jsonify({'error': 'Node not found'}), 404

    return jsonify(node.to_dict())


@app.route('/api/nodes', methods=['GET'])
def list_nodes():
    """List all nodes or filter by type"""
    node_type = request.args.get('type')

    if node_type:
        nodes = graph_db.find_nodes_by_type(node_type)
    else:
        nodes = list(graph_db.nodes.values())

    return jsonify([node.to_dict() for node in nodes])


@app.route('/api/nodes/<node_id>/neighbors', methods=['GET'])
def get_neighbors(node_id):
    """Get neighboring nodes"""
    direction = request.args.get('direction', 'both')
    neighbors = graph_db.get_neighbors(node_id, direction)

    return jsonify([neighbor.to_dict() for neighbor in neighbors])


@app.route('/api/edges', methods=['POST'])
def create_edge():
    """Create a new edge in the graph"""
    data = request.json
    source_id = data.get('source_id')
    target_id = data.get('target_id')
    relationship = data.get('relationship', 'related')
    metadata = data.get('metadata', {})

    # Verify nodes exist
    if not graph_db.get_node(source_id) or not graph_db.get_node(target_id):
        return jsonify({'error': 'Source or target node not found'}), 404

    edge = Edge(source_id, target_id, relationship, metadata)
    success = graph_db.add_edge(edge)

    if not success:
        return jsonify({'error': 'Failed to create edge'}), 500

    return jsonify({
        'source_id': source_id,
        'target_id': target_id,
        'relationship': relationship,
        'metadata': metadata
    }), 201


@app.route('/api/search', methods=['GET', 'POST'])
def search_nodes():
    """Search for nodes containing specific terms"""
    if request.method == 'GET':
        search_term = request.args.get('q', '')
    else:  # POST
        data = request.json
        search_term = data.get('query', '')

    if not search_term:
        return jsonify({'error': 'Search term required'}), 400

    results = graph_db.find_nodes_by_content(search_term)
    return jsonify([node.to_dict() for node in results])


@app.route('/api/graph/export', methods=['GET'])
def export_graph():
    """Export the entire graph as JSON"""
    return graph_db.to_json()


@app.route('/api/graph/import', methods=['POST'])
def import_graph():
    """Import a graph from JSON"""
    data = request.json
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    # This would require a method to load from JSON string
    # For now, we'll just acknowledge the endpoint exists
    return jsonify({'message': 'Import endpoint ready'})


@app.route('/api/info', methods=['GET'])
def get_system_info():
    """Get system information and statistics"""
    return jsonify({
        'system': config.get('system', 'name', fallback='Research and Knowledge Distillation System'),
        'version': config.get('system', 'version', fallback='0.1.0'),
        'graph_stats': {
            'node_count': len(graph_db.nodes),
            'edge_count': len(graph_db.edges)
        },
        'modules': config.get('modules', 'active_modules', fallback='').split(',')
    })


# Research Phase API Endpoints
@app.route('/api/research/materials', methods=['POST'])
def add_research_material():
    """Add a research material to the system"""
    data = request.json
    content = data.get('content')
    source = data.get('source', 'unknown')

    node = Node(
        node_type='research_material',
        content=content,
        metadata={'source': source, 'added_at': str(graph_db.nodes)}  # Would be actual timestamp
    )
    node_id = graph_db.add_node(node)

    return jsonify({
        'id': node_id,
        'type': 'research_material',
        'content': content,
        'metadata': node.metadata
    }), 201


@app.route('/api/research/findings', methods=['POST'])
def add_finding():
    """Add a research finding to the system"""
    data = request.json
    content = data.get('content')
    related_materials = data.get('related_materials', [])

    node = Node(
        node_type='finding',
        content=content,
        metadata={'related_materials': related_materials}
    )
    node_id = graph_db.add_node(node)

    # Create edges from related materials to this finding
    for material_id in related_materials:
        edge = Edge(material_id, node_id, 'leads_to')
        graph_db.add_edge(edge)

    return jsonify({
        'id': node_id,
        'type': 'finding',
        'content': content,
        'metadata': node.metadata
    }), 201


# Distillation Phase API Endpoints
@app.route('/api/distillation/knowledge', methods=['POST'])
def add_knowledge():
    """Add distilled knowledge to the system"""
    data = request.json
    content = data.get('content')
    source_findings = data.get('source_findings', [])

    node = Node(
        node_type='knowledge',
        content=content,
        metadata={'source_findings': source_findings}
    )
    node_id = graph_db.add_node(node)

    # Create edges from source findings to this knowledge
    for finding_id in source_findings:
        edge = Edge(finding_id, node_id, 'distills_to')
        graph_db.add_edge(edge)

    return jsonify({
        'id': node_id,
        'type': 'knowledge',
        'content': content,
        'metadata': node.metadata
    }), 201


@app.route('/api/distillation/wisdom', methods=['POST'])
def add_wisdom():
    """Add distilled wisdom to the system"""
    data = request.json
    content = data.get('content')
    related_knowledge = data.get('related_knowledge', [])

    node = Node(
        node_type='wisdom',
        content=content,
        metadata={'related_knowledge': related_knowledge}
    )
    node_id = graph_db.add_node(node)

    # Create edges from related knowledge to this wisdom
    for knowledge_id in related_knowledge:
        edge = Edge(knowledge_id, node_id, 'evolves_to')
        graph_db.add_edge(edge)

    return jsonify({
        'id': node_id,
        'type': 'wisdom',
        'content': content,
        'metadata': node.metadata
    }), 201


def run_api_server(host='localhost', port=8080):
    """Run the API server with specified host and port"""
    app.run(
        host=host,
        port=port,
        debug=True
    )


if __name__ == '__main__':
    run_api_server(
        host=config.get('integration', 'api_host', fallback='localhost'),
        port=config.getint('integration', 'api_port', fallback=8080)
    )