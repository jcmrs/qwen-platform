"""
Connection mapping and cross-referencing capabilities
Implements advanced graph connections based on the "everything is a graph" axiom
"""

import re
from typing import Dict, List, Any, Tuple, Optional
from graph_db import GraphDB, Node, Edge
import networkx as nx
from collections import defaultdict
import math


class ConnectionMapper:
    """Advanced system for mapping connections between nodes in the research graph"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
        self.networkx_graph = nx.Graph()
    
    def build_connection_map(self) -> Dict[str, Any]:
        """Build a comprehensive connection map of the research graph"""
        connection_map = {
            'nodes': {},
            'edges': {},
            'centrality': {},
            'communities': [],
            'connection_density': 0.0
        }
        
        # Add all nodes to NetworkX graph
        for node_id, node in self.graph_db.nodes.items():
            self.networkx_graph.add_node(node_id, 
                                       type=node.type, 
                                       content_preview=str(node.content)[:100])
        
        # Add all edges to NetworkX graph
        for edge in self.graph_db.edges:
            self.networkx_graph.add_edge(edge.source_id, edge.target_id,
                                       relationship=edge.relationship,
                                       metadata=edge.metadata)
        
        # Calculate centrality measures
        if len(self.networkx_graph.nodes()) > 1:
            # Degree centrality
            degree_centrality = nx.degree_centrality(self.networkx_graph)
            connection_map['centrality']['degree'] = degree_centrality
            
            # Betweenness centrality (for smaller graphs only due to computational complexity)
            if len(self.networkx_graph.nodes()) <= 100:  # Only for smaller graphs
                betweenness_centrality = nx.betweenness_centrality(self.networkx_graph)
                connection_map['centrality']['betweenness'] = betweenness_centrality
            
            # Closeness centrality
            closeness_centrality = nx.closeness_centrality(self.networkx_graph)
            connection_map['centrality']['closeness'] = closeness_centrality
        
        # Detect communities
        communities = list(nx.community.greedy_modularity_communities(self.networkx_graph))
        connection_map['communities'] = [
            list(community) for community in communities
        ]
        
        # Calculate connection density
        n_nodes = len(self.networkx_graph.nodes())
        n_edges = len(self.networkx_graph.edges())
        if n_nodes > 1:
            max_possible_edges = n_nodes * (n_nodes - 1) / 2
            connection_map['connection_density'] = n_edges / max_possible_edges if max_possible_edges > 0 else 0
        
        return connection_map
    
    def find_pathways(self, start_node_id: str, end_node_id: str, 
                     max_hops: int = 5) -> List[List[str]]:
        """Find all pathways between two nodes"""
        try:
            # Use NetworkX to find all simple paths
            paths = list(nx.all_simple_paths(self.networkx_graph, 
                                           source=start_node_id, 
                                           target=end_node_id, 
                                           cutoff=max_hops))
            return paths
        except nx.NetworkXNoPath:
            return []
        except:
            # Fallback to a simple breadth-first search
            return self._simple_bfs_paths(start_node_id, end_node_id, max_hops)
    
    def _simple_bfs_paths(self, start: str, end: str, max_hops: int) -> List[List[str]]:
        """Simple breadth-first search for paths between nodes"""
        if start == end:
            return [[start]]
        
        queue = [[start]]
        paths = []
        
        while queue:
            path = queue.pop(0)
            current_node = path[-1]
            
            if len(path) > max_hops:
                continue
            
            # Get neighbors
            neighbors = self.graph_db.get_neighbors(current_node)
            for neighbor in neighbors:
                if neighbor.id not in path:  # Avoid cycles
                    new_path = path + [neighbor.id]
                    if neighbor.id == end:
                        paths.append(new_path)
                    else:
                        queue.append(new_path)
        
        return paths
    
    def identify_key_connectors(self, top_n: int = 10) -> List[Tuple[str, float]]:
        """Identify the most important connector nodes in the graph"""
        if not self.networkx_graph.nodes():
            return []
        
        # Calculate betweenness centrality for key connectors
        try:
            centrality = nx.betweenness_centrality(self.networkx_graph)
            sorted_nodes = sorted(centrality.items(), key=lambda x: x[1], reverse=True)
            return sorted_nodes[:top_n]
        except:
            # Fallback: use degree centrality
            centrality = nx.degree_centrality(self.networkx_graph)
            sorted_nodes = sorted(centrality.items(), key=lambda x: x[1], reverse=True)
            return sorted_nodes[:top_n]
    
    def find_similar_nodes(self, node_id: str, top_n: int = 5) -> List[Tuple[str, float]]:
        """Find nodes that are similar to the given node based on content and connections"""
        target_node = self.graph_db.get_node(node_id)
        if not target_node:
            return []
        
        similarities = []
        
        for other_node_id, other_node in self.graph_db.nodes.items():
            if other_node_id == node_id:
                continue
            
            # Calculate similarity based on content overlap
            content_sim = self._calculate_content_similarity(target_node, other_node)
            
            # Calculate similarity based on connection patterns
            connection_sim = self._calculate_connection_similarity(node_id, other_node_id)
            
            # Combine similarities (content: 60%, connections: 40%)
            combined_sim = (content_sim * 0.6) + (connection_sim * 0.4)
            
            similarities.append((other_node_id, combined_sim))
        
        # Sort by similarity and return top N
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_n]
    
    def _calculate_content_similarity(self, node1: Node, node2: Node) -> float:
        """Calculate similarity based on content overlap"""
        content1 = str(node1.content).lower()
        content2 = str(node2.content).lower()
        
        # Tokenize content
        tokens1 = set(re.findall(r'\b\w+\b', content1))
        tokens2 = set(re.findall(r'\b\w+\b', content2))
        
        # Calculate Jaccard similarity
        intersection = tokens1.intersection(tokens2)
        union = tokens1.union(tokens2)
        
        if len(union) == 0:
            return 0.0
        
        return len(intersection) / len(union)
    
    def _calculate_connection_similarity(self, node1_id: str, node2_id: str) -> float:
        """Calculate similarity based on connection patterns"""
        neighbors1 = set(n.id for n in self.graph_db.get_neighbors(node1_id))
        neighbors2 = set(n.id for n in self.graph_db.get_neighbors(node2_id))
        
        if not neighbors1 and not neighbors2:
            return 1.0  # Both have no neighbors, so they're similar in that way
        if not neighbors1 or not neighbors2:
            return 0.0  # One has neighbors, other doesn't
        
        # Calculate Jaccard similarity of neighbor sets
        intersection = neighbors1.intersection(neighbors2)
        union = neighbors1.union(neighbors2)
        
        return len(intersection) / len(union)
    
    def suggest_new_connections(self, node_id: str, top_n: int = 5) -> List[Dict[str, Any]]:
        """Suggest potential new connections for a node"""
        node = self.graph_db.get_node(node_id)
        if not node:
            return []
        
        # Find nodes that are similar but not directly connected
        similar_nodes = self.find_similar_nodes(node_id, top_n * 2)
        suggestions = []
        
        # Get current neighbors to exclude them from suggestions
        current_neighbors = {n.id for n in self.graph_db.get_neighbors(node_id)}
        
        for candidate_id, similarity in similar_nodes:
            if candidate_id not in current_neighbors:
                candidate_node = self.graph_db.get_node(candidate_id)
                suggestions.append({
                    'candidate_id': candidate_id,
                    'candidate_type': candidate_node.type,
                    'similarity_score': similarity,
                    'content_preview': str(candidate_node.content)[:100]
                })
        
        return sorted(suggestions, key=lambda x: x['similarity_score'], reverse=True)[:top_n]


class CrossReferenceAnalyzer:
    """Analyzer for cross-referencing information across multiple sources"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
        self.connection_mapper = ConnectionMapper(graph_db)
    
    def analyze_cross_references(self, topic: str = None) -> Dict[str, Any]:
        """Analyze cross-references in the graph, optionally focused on a topic"""
        analysis = {
            'total_cross_refs': 0,
            'verified_cross_refs': 0,
            'cross_ref_sources': [],
            'conflicting_info': [],
            'consensus_strength': 0.0
        }
        
        # Find all research materials
        materials = self.graph_db.find_nodes_by_type('research_material')
        
        # Group materials by topic/content similarity
        topic_groups = self._group_by_topic(materials)
        
        for topic_group in topic_groups.values():
            if len(topic_group) > 1:  # Only consider groups with multiple sources
                analysis['total_cross_refs'] += len(topic_group)
                
                # Check for consistency within the group
                consistency_score = self._check_consistency(topic_group)
                if consistency_score > 0.7:  # High consistency
                    analysis['verified_cross_refs'] += len(topic_group)
                
                # Add to cross_ref_sources
                for node in topic_group:
                    analysis['cross_ref_sources'].append({
                        'node_id': node.id,
                        'title': node.metadata.get('title', 'Untitled'),
                        'url': node.metadata.get('url', ''),
                        'trust_score': node.metadata.get('verification', {}).get('overall_trust_score', 0.5)
                    })
        
        # Calculate consensus strength
        if analysis['total_cross_refs'] > 0:
            analysis['consensus_strength'] = analysis['verified_cross_refs'] / analysis['total_cross_refs']
        
        return analysis
    
    def _group_by_topic(self, materials: List[Node]) -> Dict[str, List[Node]]:
        """Group materials by topic similarity"""
        groups = defaultdict(list)
        
        for material in materials:
            # Simple grouping by first few words of content as "topic"
            content_preview = str(material.content)[:50].lower()
            # Use the first 3-5 significant words as topic identifier
            words = re.findall(r'\b\w+\b', content_preview)[:5]
            topic_key = ' '.join(words[:3])  # Use first 3 words as topic key
            
            groups[topic_key].append(material)
        
        return groups
    
    def _check_consistency(self, materials: List[Node]) -> float:
        """Check consistency of information across materials"""
        if len(materials) < 2:
            return 1.0
        
        # Simple consistency check based on content overlap
        total_pairs = 0
        consistent_pairs = 0
        
        for i in range(len(materials)):
            for j in range(i + 1, len(materials)):
                similarity = self.connection_mapper._calculate_content_similarity(
                    materials[i], materials[j]
                )
                total_pairs += 1
                if similarity > 0.3:  # Consider consistent if >30% overlap
                    consistent_pairs += 1
        
        return consistent_pairs / total_pairs if total_pairs > 0 else 0.0
    
    def detect_conflicting_information(self) -> List[Dict[str, Any]]:
        """Detect potentially conflicting information in the graph"""
        conflicts = []
        
        # Find materials that are connected but have conflicting information
        materials = self.graph_db.find_nodes_by_type('research_material')
        
        for i in range(len(materials)):
            for j in range(i + 1, len(materials)):
                # Check if they're connected in some way
                # For now, just check if they're in the same community or have similar content
                
                content_sim = self.connection_mapper._calculate_content_similarity(
                    materials[i], materials[j]
                )
                
                # If they're similar in content but from different sources, check for conflicts
                if content_sim > 0.5:  # High similarity
                    # This is where we would implement more sophisticated conflict detection
                    # For now, just note high similarity between different sources
                    conflicts.append({
                        'material1_id': materials[i].id,
                        'material2_id': materials[j].id,
                        'similarity_score': content_sim,
                        'material1_source': materials[i].metadata.get('url', 'unknown'),
                        'material2_source': materials[j].metadata.get('url', 'unknown'),
                        'content_preview_1': str(materials[i].content)[:100],
                        'content_preview_2': str(materials[j].content)[:100]
                    })
        
        return conflicts


class KnowledgeGraphEnricher:
    """System for enriching the knowledge graph with new connections"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
        self.connection_mapper = ConnectionMapper(graph_db)
    
    def enrich_graph(self) -> Dict[str, Any]:
        """Enrich the graph by finding and adding new connections"""
        enrichment_report = {
            'connections_added': 0,
            'suggestions_processed': 0,
            'new_pathways_found': 0
        }
        
        # Process each node to find potential new connections
        for node_id in self.graph_db.nodes.keys():
            suggestions = self.connection_mapper.suggest_new_connections(node_id, top_n=3)
            
            for suggestion in suggestions:
                enrichment_report['suggestions_processed'] += 1
                
                # Add a connection between the nodes
                edge = Edge(
                    source_id=node_id,
                    target_id=suggestion['candidate_id'],
                    relationship='suggested_connection',
                    metadata={
                        'similarity_score': suggestion['similarity_score'],
                        'suggested_at': 'now',  # Would be actual timestamp
                        'confidence': suggestion['similarity_score']
                    }
                )
                
                if self.graph_db.add_edge(edge):
                    enrichment_report['connections_added'] += 1
        
        return enrichment_report


# Example usage
if __name__ == "__main__":
    from graph_db import GraphDB
    
    # Create a graph database instance
    graph = GraphDB()
    
    # Add some sample nodes
    node1 = Node(node_type="research_material", 
                content="Artificial intelligence is a branch of computer science that aims to create software or machines that exhibit human-like intelligence.",
                metadata={"url": "https://example.com/ai", "title": "AI Introduction"})
    node1_id = graph.add_node(node1)
    
    node2 = Node(node_type="research_material", 
                content="Machine learning is a subset of artificial intelligence that focuses on algorithms that can learn from data.",
                metadata={"url": "https://example.com/ml", "title": "ML Basics"})
    node2_id = graph.add_node(node2)
    
    node3 = Node(node_type="finding", 
                content="Neural networks are powerful tools for pattern recognition in AI systems.",
                metadata={"source": "research_paper_1"})
    node3_id = graph.add_node(node3)
    
    # Create a connection mapper
    mapper = ConnectionMapper(graph)
    
    # Build connection map
    conn_map = mapper.build_connection_map()
    print(f"Graph has {len(conn_map['communities'])} communities")
    print(f"Connection density: {conn_map['connection_density']:.2f}")
    
    # Find similar nodes to node1
    similar = mapper.find_similar_nodes(node1_id)
    print(f"Found {len(similar)} similar nodes to {node1_id}")
    
    # Suggest new connections for node1
    suggestions = mapper.suggest_new_connections(node1_id)
    print(f"Suggested {len(suggestions)} new connections for {node1_id}")
    
    # Create cross-reference analyzer
    analyzer = CrossReferenceAnalyzer(graph)
    cross_refs = analyzer.analyze_cross_references()
    print(f"Found {cross_refs['total_cross_refs']} cross references")
    
    # Enrich the graph
    enricher = KnowledgeGraphEnricher(graph)
    enrichment_report = enricher.enrich_graph()
    print(f"Added {enrichment_report['connections_added']} new connections")