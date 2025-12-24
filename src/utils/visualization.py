"""
Advanced visualization tools
Implements visualization capabilities for the research and knowledge graph
"""

from typing import Dict, List, Any, Optional
import json
from datetime import datetime
import networkx as nx
import matplotlib.pyplot as plt
from graph_db import GraphDB, Node, Edge
from connection_mapper import ConnectionMapper
from unified_discovery import UnifiedDiscoverySystem
from observability import ResearchObserver, ActivityType


class GraphVisualizer:
    """System for visualizing the research and knowledge graph"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
        self.connection_mapper = ConnectionMapper(graph_db)
    
    def create_networkx_graph(self) -> nx.Graph:
        """Create a NetworkX graph from the internal graph database"""
        nx_graph = nx.Graph()
        
        # Add nodes
        for node_id, node in self.graph_db.nodes.items():
            nx_graph.add_node(node_id, 
                             type=node.type, 
                             content_preview=str(node.content)[:50],
                             confidence=node.metadata.get('confidence', 0.5))
        
        # Add edges
        for edge in self.graph_db.edges:
            nx_graph.add_edge(edge.source_id, edge.target_id,
                             relationship=edge.relationship,
                             metadata=edge.metadata)
        
        return nx_graph
    
    def visualize_graph(self, layout_algorithm: str = 'spring', 
                       node_types: List[str] = None,
                       figsize: tuple = (12, 8),
                       output_file: str = None) -> plt.Figure:
        """Create a visualization of the graph"""
        nx_graph = self.create_networkx_graph()
        
        # Filter nodes by type if specified
        if node_types:
            nodes_to_keep = [n_id for n_id, attrs in nx_graph.nodes(data=True) 
                            if attrs.get('type') in node_types]
            nx_graph = nx_graph.subgraph(nodes_to_keep)
        
        # Choose layout
        if layout_algorithm == 'spring':
            pos = nx.spring_layout(nx_graph, k=1, iterations=50)
        elif layout_algorithm == 'circular':
            pos = nx.circular_layout(nx_graph)
        elif layout_algorithm == 'kamada_kawai':
            pos = nx.kamada_kawai_layout(nx_graph)
        else:
            pos = nx.spring_layout(nx_graph)
        
        # Create figure
        fig, ax = plt.subplots(figsize=figsize)
        
        # Define colors for different node types
        node_colors = []
        node_labels = {}
        
        for node_id in nx_graph.nodes():
            node = self.graph_db.get_node(node_id)
            if node.type == 'research_material':
                node_colors.append('lightblue')
            elif node.type == 'knowledge':
                node_colors.append('lightgreen')
            elif node.type == 'wisdom':
                node_colors.append('lightyellow')
            elif node.type == 'finding':
                node_colors.append('lightcoral')
            elif node.type == 'provenance_record':
                node_colors.append('lightgray')
            else:
                node_colors.append('lightpink')
            
            # Create node labels (truncated content)
            node_labels[node_id] = f"{node.type[:3]}: {str(node.content)[:10]}..."
        
        # Draw the graph
        nx.draw_networkx_nodes(nx_graph, pos, node_color=node_colors, 
                              node_size=500, alpha=0.8)
        nx.draw_networkx_edges(nx_graph, pos, width=1, alpha=0.5)
        nx.draw_networkx_labels(nx_graph, pos, node_labels, font_size=8)
        
        # Add title
        plt.title(f'Research and Knowledge Graph Visualization\n'
                 f'Nodes: {len(nx_graph.nodes())}, Edges: {len(nx_graph.edges())}')
        
        # Adjust layout to prevent label cutoff
        plt.tight_layout()
        
        # Save if output file specified
        if output_file:
            plt.savefig(output_file, format='png', dpi=300, bbox_inches='tight')
        
        return fig
    
    def generate_graph_statistics(self) -> Dict[str, Any]:
        """Generate statistics about the graph structure"""
        nx_graph = self.create_networkx_graph()
        
        stats = {
            'node_count': nx_graph.number_of_nodes(),
            'edge_count': nx_graph.number_of_edges(),
            'density': nx.density(nx_graph),
            'node_types': {},
            'components': nx.number_connected_components(nx_graph),
            'avg_clustering': nx.average_clustering(nx_graph),
            'avg_shortest_path': None  # Will calculate only if graph is connected
        }
        
        # Count node types
        for node_id in nx_graph.nodes():
            node = self.graph_db.get_node(node_id)
            node_type = node.type
            stats['node_types'][node_type] = stats['node_types'].get(node_type, 0) + 1
        
        # Calculate average shortest path if the graph is connected
        if nx.is_connected(nx_graph):
            try:
                stats['avg_shortest_path'] = nx.average_shortest_path_length(nx_graph)
            except:
                # Graph might have disconnected components
                stats['avg_shortest_path'] = 'N/A (disconnected graph)'
        else:
            stats['avg_shortest_path'] = 'N/A (disconnected graph)'
        
        return stats
    
    def visualize_subgraph(self, center_node_id: str, radius: int = 2,
                          output_file: str = None) -> plt.Figure:
        """Visualize a subgraph centered around a specific node"""
        nx_graph = self.create_networkx_graph()
        
        # Find nodes within the specified radius
        subgraph_nodes = nx.ego_graph(nx_graph, center_node_id, radius=radius).nodes()
        subgraph = nx_graph.subgraph(subgraph_nodes)
        
        # Create visualization
        fig, ax = plt.subplots(figsize=(12, 8))
        
        pos = nx.spring_layout(subgraph, k=1.5, iterations=50)
        
        # Color the center node differently
        node_colors = []
        node_labels = {}
        
        for node_id in subgraph.nodes():
            node = self.graph_db.get_node(node_id)
            if node_id == center_node_id:
                node_colors.append('red')  # Highlight center node
            elif node.type == 'research_material':
                node_colors.append('lightblue')
            elif node.type == 'knowledge':
                node_colors.append('lightgreen')
            elif node.type == 'wisdom':
                node_colors.append('lightyellow')
            elif node.type == 'finding':
                node_colors.append('lightcoral')
            else:
                node_colors.append('lightpink')
            
            node_labels[node_id] = f"{node.type[:3]}: {str(node.content)[:15]}..."
        
        nx.draw_networkx_nodes(subgraph, pos, node_color=node_colors, 
                              node_size=700, alpha=0.8)
        nx.draw_networkx_edges(subgraph, pos, width=1.5, alpha=0.7)
        nx.draw_networkx_labels(subgraph, pos, node_labels, font_size=8)
        
        plt.title(f'Subgraph around node {center_node_id}\nRadius: {radius}')
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, format='png', dpi=300, bbox_inches='tight')
        
        return fig


class KnowledgeFlowVisualizer:
    """Visualizes the flow of information from research to knowledge to wisdom"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
    
    def create_flow_chart(self, figsize: tuple = (14, 8), 
                         output_file: str = None) -> plt.Figure:
        """Create a flow chart showing the progression from research to wisdom"""
        # Count nodes by type and stage
        research_count = len(self.graph_db.find_nodes_by_type('research_material'))
        finding_count = len(self.graph_db.find_nodes_by_type('finding'))
        knowledge_count = len(self.graph_db.find_nodes_by_type('knowledge'))
        wisdom_count = len(self.graph_db.find_nodes_by_type('wisdom'))
        
        # Create a figure with bars representing each stage
        fig, ax = plt.subplots(figsize=figsize)
        
        stages = ['Research', 'Findings', 'Knowledge', 'Wisdom']
        counts = [research_count, finding_count, knowledge_count, wisdom_count]
        colors = ['skyblue', 'lightgreen', 'gold', 'orange']
        
        bars = ax.bar(stages, counts, color=colors, alpha=0.7)
        
        # Add count labels on bars
        for bar, count in zip(bars, counts):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                   str(count), ha='center', va='bottom')
        
        ax.set_ylabel('Number of Nodes')
        ax.set_title('Knowledge Distillation Flow\nFrom Research to Wisdom')
        
        # Add grid for better readability
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        
        if output_file:
            plt.savefig(output_file, format='png', dpi=300, bbox_inches='tight')
        
        return fig
    
    def create_timeline(self, output_file: str = None) -> plt.Figure:
        """Create a timeline of knowledge creation"""
        # For this simplified version, we'll create a mock timeline
        # In a real implementation, we'd use actual creation timestamps
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Mock data - in a real system, this would use actual timestamps
        stages = ['Research', 'Integration', 'Distillation', 'Wisdom Extraction']
        times = [1, 2, 3, 4]  # Mock time points
        
        ax.plot(times, [1, 1, 1, 1], 'o-', color='blue', label='Research Materials')
        ax.plot(times, [0, 1, 1, 1], 'o-', color='green', label='Knowledge Nodes')  
        ax.plot(times, [0, 0, 1, 1], 'o-', color='orange', label='Wisdom Nodes')
        
        ax.set_xlabel('Time')
        ax.set_ylabel('Level of Abstraction')
        ax.set_title('Timeline of Knowledge Creation and Distillation')
        ax.set_xticks(times)
        ax.set_xticklabels(stages)
        ax.legend()
        ax.grid(True, linestyle='--', alpha=0.6)
        
        if output_file:
            plt.savefig(output_file, format='png', dpi=300, bbox_inches='tight')
        
        return fig


class InteractiveVisualizer:
    """Interactive visualization components for web interfaces"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
    
    def export_for_web(self, output_file: str = "graph_data.json") -> str:
        """Export graph data in a format suitable for web visualization"""
        graph_data = {
            'nodes': [],
            'edges': [],
            'metadata': {
                'export_date': datetime.now().isoformat(),
                'node_count': len(self.graph_db.nodes),
                'edge_count': len(self.graph_db.edges),
                'export_purpose': 'web_visualization'
            }
        }
        
        # Add nodes
        for node_id, node in self.graph_db.nodes.items():
            graph_data['nodes'].append({
                'id': node_id,
                'type': node.type,
                'content_preview': str(node.content)[:100],
                'confidence': node.metadata.get('confidence', 0.5),
                'title': node.metadata.get('title', ''),
                'url': node.metadata.get('url', ''),
                'created_at': node.metadata.get('created_at', ''),
                'validation_status': node.metadata.get('validation_status', 'unknown')
            })
        
        # Add edges
        for edge in self.graph_db.edges:
            graph_data['edges'].append({
                'source': edge.source_id,
                'target': edge.target_id,
                'relationship': edge.relationship,
                'metadata': edge.metadata
            })
        
        # Write to file
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(graph_data, f, indent=2)
        
        return output_file
    
    def generate_html_visualization(self, output_file: str = "graph_visualization.html") -> str:
        """Generate an HTML file with interactive graph visualization using D3.js"""
        html_content = """
<!DOCTYPE html>
<html>
<head>
    <title>Research and Knowledge Graph Visualization</title>
    <script src="https://d3js.org/d3.v7.min.js"></script>
    <style>
        .node { stroke: #fff; stroke-width: 1.5px; }
        .link { stroke: #999; stroke-opacity: 0.6; }
        .node-label { font-size: 10px; text-anchor: middle; }
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; }
        #graph-container { width: 100%; height: 80vh; border: 1px solid #ccc; }
    </style>
</head>
<body>
    <h1>Research and Knowledge Graph Visualization</h1>
    <div id="graph-container"></div>
    
    <script>
        // Load the graph data
        d3.json("graph_data.json").then(function(graph) {
            const width = document.getElementById('graph-container').clientWidth;
            const height = document.getElementById('graph-container').clientHeight;
            
            const svg = d3.select("#graph-container")
                .append("svg")
                .attr("width", width)
                .attr("height", height);
            
            // Define color scale for node types
            const color = d3.scaleOrdinal()
                .domain(["research_material", "finding", "knowledge", "wisdom", "provenance_record"])
                .range(["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"]);
            
            // Create the simulation
            const simulation = d3.forceSimulation(graph.nodes)
                .force("link", d3.forceLink(graph.edges).id(d => d.id).distance(100))
                .force("charge", d3.forceManyBody().strength(-300))
                .force("center", d3.forceCenter(width / 2, height / 2));
            
            // Add links
            const link = svg.append("g")
                .attr("class", "links")
                .selectAll("line")
                .data(graph.edges)
                .enter()
                .append("line")
                .attr("class", "link")
                .attr("stroke-width", 1);
            
            // Add nodes
            const node = svg.append("g")
                .attr("class", "nodes")
                .selectAll("circle")
                .data(graph.nodes)
                .enter()
                .append("circle")
                .attr("class", "node")
                .attr("r", 10)
                .attr("fill", d => color(d.type))
                .call(d3.drag()
                    .on("start", dragstarted)
                    .on("drag", dragged)
                    .on("end", dragended));
            
            // Add labels
            const labels = svg.append("g")
                .attr("class", "labels")
                .selectAll("text")
                .data(graph.nodes)
                .enter()
                .append("text")
                .attr("class", "node-label")
                .text(d => d.type.substring(0, 3))
                .attr("dy", 4);
            
            // Update positions on each tick
            simulation.on("tick", () => {
                link
                    .attr("x1", d => d.source.x)
                    .attr("y1", d => d.source.y)
                    .attr("x2", d => d.target.x)
                    .attr("y2", d => d.target.y);
                
                node
                    .attr("cx", d => d.x)
                    .attr("cy", d => d.y);
                
                labels
                    .attr("x", d => d.x)
                    .attr("y", d => d.y);
            });
            
            // Drag functions
            function dragstarted(event, d) {
                if (!event.active) simulation.alphaTarget(0.3).restart();
                d.fx = d.x;
                d.fy = d.y;
            }
            
            function dragged(event, d) {
                d.fx = event.x;
                d.fy = event.y;
            }
            
            function dragended(event, d) {
                if (!event.active) simulation.alphaTarget(0);
                d.fx = null;
                d.fy = null;
            }
        });
    </script>
</body>
</html>
        """
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return output_file


class VisualizationSystem:
    """Main system for all visualization capabilities"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        self.graph_visualizer = GraphVisualizer(graph_db)
        self.flow_visualizer = KnowledgeFlowVisualizer(graph_db)
        self.interactive_visualizer = InteractiveVisualizer(graph_db)
    
    def create_overview_visualization(self, output_prefix: str = "visualization") -> Dict[str, str]:
        """Create a comprehensive set of visualizations"""
        results = {}
        
        # Create main graph visualization
        graph_fig = self.graph_visualizer.visualize_graph(
            output_file=f"{output_prefix}_graph.png"
        )
        results['graph_visualization'] = f"{output_prefix}_graph.png"
        plt.close(graph_fig)  # Close the figure to free memory
        
        # Create flow chart
        flow_fig = self.flow_visualizer.create_flow_chart(
            output_file=f"{output_prefix}_flow.png"
        )
        results['flow_chart'] = f"{output_prefix}_flow.png"
        plt.close(flow_fig)
        
        # Create timeline
        timeline_fig = self.flow_visualizer.create_timeline(
            output_file=f"{output_prefix}_timeline.png"
        )
        results['timeline'] = f"{output_prefix}_timeline.png"
        plt.close(timeline_fig)
        
        # Export data for web visualization
        web_data_file = self.interactive_visualizer.export_for_web(
            output_file=f"{output_prefix}_data.json"
        )
        results['web_data'] = web_data_file
        
        # Create HTML visualization
        html_file = self.interactive_visualizer.generate_html_visualization(
            output_file=f"{output_prefix}_interactive.html"
        )
        results['interactive_visualization'] = html_file
        
        # Log the visualization creation
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,
                f"Created overview visualizations: {list(results.keys())}",
                metadata=results
            )
        
        return results
    
    def get_visualization_insights(self) -> Dict[str, Any]:
        """Get insights about the visualization capabilities"""
        graph_stats = self.graph_visualizer.generate_graph_statistics()
        
        return {
            'graph_statistics': graph_stats,
            'node_type_distribution': graph_stats['node_types'],
            'visualization_capabilities': {
                'static_graphs': True,
                'flow_charts': True,
                'timelines': True,
                'interactive_web_visualization': True,
                'export_formats': ['png', 'json', 'html']
            },
            'recommendations': self._get_visualization_recommendations(graph_stats)
        }
    
    def _get_visualization_recommendations(self, stats: Dict[str, Any]) -> List[str]:
        """Get recommendations for visualization based on graph statistics"""
        recommendations = []
        
        if stats['node_count'] < 50:
            recommendations.append("Graph is small enough for detailed node-by-node visualization")
        elif stats['node_count'] < 200:
            recommendations.append("Consider using subgraph visualizations to focus on specific areas")
        else:
            recommendations.append("Use aggregated visualizations or focus on specific node types")
        
        if stats['density'] < 0.1:
            recommendations.append("Graph is sparse; consider highlighting key pathways")
        elif stats['density'] > 0.5:
            recommendations.append("Graph is dense; consider filtering by node type or confidence")
        
        if stats['components'] > 1:
            recommendations.append("Graph has multiple disconnected components; visualize separately")
        
        return recommendations


# Example usage
if __name__ == "__main__":
    from graph_db import GraphDB
    from observability import ResearchObserver
    
    # Create a graph database instance
    graph = GraphDB()
    
    # Create observer
    observer = ResearchObserver(graph)
    
    # Add some sample nodes
    node1 = Node(
        node_type="research_material",
        content="Artificial intelligence is a branch of computer science that aims to create software or machines that exhibit human-like intelligence.",
        metadata={"url": "https://example.com/ai", "title": "AI Introduction", "confidence": 0.85}
    )
    node1_id = graph.add_node(node1)
    
    node2 = Node(
        node_type="finding",
        content="Machine learning algorithms can learn patterns from data without being explicitly programmed.",
        metadata={"confidence": 0.8, "source": "research_material_1"}
    )
    node2_id = graph.add_node(node2)
    
    node3 = Node(
        node_type="knowledge",
        content="Neural networks are powerful tools for pattern recognition in AI systems.",
        metadata={"confidence": 0.75, "extracted_from": node2_id}
    )
    node3_id = graph.add_node(node3)
    
    node4 = Node(
        node_type="wisdom",
        content="The development of AI requires careful consideration of ethical implications and bias in training data.",
        metadata={"confidence": 0.7, "extracted_from": node3_id}
    )
    node4_id = graph.add_node(node4)
    
    # Create edges
    graph.add_edge(Edge(node1_id, node2_id, "leads_to"))
    graph.add_edge(Edge(node2_id, node3_id, "distills_to"))
    graph.add_edge(Edge(node3_id, node4_id, "evolves_to"))
    
    # Create visualization system
    viz_system = VisualizationSystem(graph, observer)
    
    # Create overview visualizations
    viz_results = viz_system.create_overview_visualization("example_viz")
    print(f"Created visualizations: {list(viz_results.keys())}")
    
    # Get visualization insights
    insights = viz_system.get_visualization_insights()
    print(f"Visualization insights: {insights}")
    
    # Create a subgraph visualization around a specific node
    subgraph_fig = viz_system.graph_visualizer.visualize_subgraph(
        node3_id, radius=2, output_file="subgraph_viz.png"
    )
    plt.close(subgraph_fig)
    print("Created subgraph visualization")