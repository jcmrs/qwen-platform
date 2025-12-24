"""
Automated connection discovery and suggestion systems
Implements intelligent discovery and suggestion of connections in the research graph
"""

from typing import Dict, List, Any, Tuple, Optional
from datetime import datetime
import math
from graph_db import GraphDB, Node, Edge
from connection_mapper import ConnectionMapper
from discovery import DiscoveryEngine
from observability import ResearchObserver, ActivityType


class ConnectionScorer:
    """Scores potential connections between nodes based on multiple factors"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
    
    def score_connection(self, node1_id: str, node2_id: str, relationship_type: str = "related") -> float:
        """Score the potential connection between two nodes"""
        node1 = self.graph_db.get_node(node1_id)
        node2 = self.graph_db.get_node(node2_id)
        
        if not node1 or not node2:
            return 0.0
        
        # Calculate multiple scoring factors
        content_similarity = self._calculate_content_similarity(node1, node2)
        type_compatibility = self._calculate_type_compatibility(node1, node2)
        path_relatedness = self._calculate_path_relatedness(node1_id, node2_id)
        temporal_closeness = self._calculate_temporal_closeness(node1, node2)
        
        # Weighted combination of factors
        # Adjust weights based on relationship type
        if relationship_type == "semantic":
            weights = [0.5, 0.2, 0.2, 0.1]  # Content similarity most important
        elif relationship_type == "causal":
            weights = [0.3, 0.3, 0.3, 0.1]  # More balanced
        else:
            weights = [0.4, 0.2, 0.3, 0.1]  # General purpose
        
        score = (
            content_similarity * weights[0] +
            type_compatibility * weights[1] +
            path_relatedness * weights[2] +
            temporal_closeness * weights[3]
        )
        
        return min(1.0, max(0.0, score))
    
    def _calculate_content_similarity(self, node1: Node, node2: Node) -> float:
        """Calculate similarity based on content"""
        content1 = str(node1.content).lower()
        content2 = str(node2.content).lower()
        
        # Tokenize content
        tokens1 = set(content1.split())
        tokens2 = set(content2.split())
        
        # Calculate Jaccard similarity
        intersection = tokens1.intersection(tokens2)
        union = tokens1.union(tokens2)
        
        if len(union) == 0:
            return 0.0
        
        return len(intersection) / len(union)
    
    def _calculate_type_compatibility(self, node1: Node, node2: Node) -> float:
        """Calculate compatibility based on node types"""
        # Define type compatibility matrix
        type_compat = {
            ('research_material', 'finding'): 0.8,
            ('finding', 'knowledge'): 0.9,
            ('knowledge', 'wisdom'): 0.85,
            ('research_material', 'knowledge'): 0.7,
            ('research_material', 'wisdom'): 0.6,
            ('finding', 'wisdom'): 0.75,
        }
        
        # Check if there's a specific compatibility defined
        compat_key1 = (node1.type, node2.type)
        compat_key2 = (node2.type, node1.type)
        
        if compat_key1 in type_compat:
            return type_compat[compat_key1]
        elif compat_key2 in type_compat:
            return type_compat[compat_key2]
        elif node1.type == node2.type:
            # Same type nodes have medium compatibility
            return 0.5
        else:
            # Different types, no specific compatibility defined
            return 0.3
    
    def _calculate_path_relatedness(self, node1_id: str, node2_id: str) -> float:
        """Calculate relatedness based on existing paths in the graph"""
        # Use the connection mapper to find if there are paths between nodes
        # For this simplified version, just check if they have common neighbors
        neighbors1 = {n.id for n in self.graph_db.get_neighbors(node1_id)}
        neighbors2 = {n.id for n in self.graph_db.get_neighbors(node2_id)}
        
        if not neighbors1 and not neighbors2:
            return 0.0
        if not neighbors1 or not neighbors2:
            return 0.1
        
        # Calculate Jaccard similarity of neighbor sets
        intersection = neighbors1.intersection(neighbors2)
        union = neighbors1.union(neighbors2)
        
        return len(intersection) / len(union)
    
    def _calculate_temporal_closeness(self, node1: Node, node2: Node) -> float:
        """Calculate closeness based on creation/modification time"""
        # For this simplified version, we'll assume all nodes are temporally close
        # In a real system, we'd use actual timestamps from metadata
        return 0.5


class AutomatedConnectionDiscovery:
    """System for automatically discovering potential connections in the graph"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        self.connection_scorer = ConnectionScorer(graph_db)
        self.discovery_history = []
    
    def discover_potential_connections(self, node_id: str = None, 
                                     threshold: float = 0.5,
                                     max_suggestions: int = 10) -> List[Dict[str, Any]]:
        """Discover potential connections for a node or for the entire graph"""
        if node_id:
            # Discover connections for a specific node
            return self._discover_for_node(node_id, threshold, max_suggestions)
        else:
            # Discover connections for the entire graph
            return self._discover_for_graph(threshold, max_suggestions)
    
    def _discover_for_node(self, node_id: str, threshold: float, max_suggestions: int) -> List[Dict[str, Any]]:
        """Discover connections for a specific node"""
        suggestions = []
        
        target_node = self.graph_db.get_node(node_id)
        if not target_node:
            return []
        
        # Check against all other nodes in the graph
        for other_id, other_node in self.graph_db.nodes.items():
            if other_id == node_id:
                continue  # Skip self
            
            # Score the potential connection
            score = self.connection_scorer.score_connection(node_id, other_id)
            
            if score >= threshold:
                suggestions.append({
                    'source_id': node_id,
                    'target_id': other_id,
                    'score': score,
                    'source_type': target_node.type,
                    'target_type': other_node.type,
                    'content_preview': str(other_node.content)[:100]
                })
        
        # Sort by score and limit results
        suggestions.sort(key=lambda x: x['score'], reverse=True)
        return suggestions[:max_suggestions]
    
    def _discover_for_graph(self, threshold: float, max_suggestions: int) -> List[Dict[str, Any]]:
        """Discover connections across the entire graph"""
        suggestions = []
        
        # For each node, find potential connections
        for node_id in self.graph_db.nodes.keys():
            node_suggestions = self._discover_for_node(node_id, threshold, max_suggestions)
            suggestions.extend(node_suggestions)
        
        # Remove duplicates and sort by score
        unique_suggestions = {}
        for suggestion in suggestions:
            key = (suggestion['source_id'], suggestion['target_id'])
            if key not in unique_suggestions or unique_suggestions[key]['score'] < suggestion['score']:
                unique_suggestions[key] = suggestion
        
        sorted_suggestions = sorted(unique_suggestions.values(), key=lambda x: x['score'], reverse=True)
        return sorted_suggestions[:max_suggestions]
    
    def discover_contextual_connections(self, context_nodes: List[str], 
                                     threshold: float = 0.6,
                                     max_suggestions: int = 10) -> List[Dict[str, Any]]:
        """Discover connections relevant to a specific context"""
        suggestions = []
        
        # Calculate context relevance for each node in the graph
        context_relevance = {}
        for node_id in self.graph_db.nodes.keys():
            relevance_score = 0
            for context_node_id in context_nodes:
                if node_id != context_node_id:
                    # Calculate relevance based on connection to context nodes
                    score = self.connection_scorer.score_connection(context_node_id, node_id)
                    relevance_score = max(relevance_score, score)
            
            context_relevance[node_id] = relevance_score
        
        # Find connections between context-relevant nodes
        for node1_id, relevance1 in context_relevance.items():
            if relevance1 < 0.3:  # Only consider nodes with some relevance
                continue
            
            for node2_id, relevance2 in context_relevance.items():
                if node1_id == node2_id or relevance2 < 0.3:
                    continue
                
                # Score the connection between these context-relevant nodes
                connection_score = self.connection_scorer.score_connection(node1_id, node2_id)
                
                # Adjust by context relevance
                final_score = connection_score * (relevance1 + relevance2) / 2
                
                if final_score >= threshold:
                    suggestions.append({
                        'source_id': node1_id,
                        'target_id': node2_id,
                        'score': final_score,
                        'context_relevance_source': relevance1,
                        'context_relevance_target': relevance2
                    })
        
        # Sort by score and limit results
        suggestions.sort(key=lambda x: x['score'], reverse=True)
        return suggestions[:max_suggestions]


class ConnectionSuggestionEngine:
    """Advanced engine for suggesting connections with learning capabilities"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        self.connection_discovery = AutomatedConnectionDiscovery(graph_db, observer)
        self.accepted_suggestions = []  # Track which suggestions were accepted
        self.rejected_suggestions = []  # Track which suggestions were rejected
        self.suggestion_feedback = {}   # Store feedback on suggestions
    
    def generate_smart_suggestions(self, focus_node_id: str = None, 
                                 context_nodes: List[str] = None,
                                 relationship_type: str = "related",
                                 threshold: float = 0.6,
                                 max_suggestions: int = 10) -> List[Dict[str, Any]]:
        """Generate intelligent connection suggestions"""
        
        if context_nodes:
            # Generate contextual suggestions
            suggestions = self.connection_discovery.discover_contextual_connections(
                context_nodes, threshold * 0.8, max_suggestions
            )
        elif focus_node_id:
            # Generate suggestions for a specific node
            suggestions = self.connection_discovery.discover_potential_connections(
                focus_node_id, threshold, max_suggestions
            )
        else:
            # Generate general suggestions
            suggestions = self.connection_discovery.discover_potential_connections(
                None, threshold, max_suggestions
            )
        
        # Enhance suggestions with additional information
        enhanced_suggestions = []
        for suggestion in suggestions:
            source_node = self.graph_db.get_node(suggestion['source_id'])
            target_node = self.graph_db.get_node(suggestion['target_id'])
            
            enhanced = suggestion.copy()
            enhanced.update({
                'source_content_preview': str(source_node.content)[:80] if source_node else '',
                'target_content_preview': str(target_node.content)[:80] if target_node else '',
                'source_metadata': source_node.metadata if source_node else {},
                'target_metadata': target_node.metadata if target_node else {},
                'relationship_type': relationship_type,
                'suggestion_timestamp': datetime.now().isoformat()
            })
            
            # Adjust score based on historical feedback
            historical_factor = self._get_historical_factor(suggestion['source_id'], suggestion['target_id'])
            enhanced['adjusted_score'] = suggestion['score'] * historical_factor
            
            enhanced_suggestions.append(enhanced)
        
        # Sort by adjusted score
        enhanced_suggestions.sort(key=lambda x: x['adjusted_score'], reverse=True)
        return enhanced_suggestions
    
    def _get_historical_factor(self, source_id: str, target_id: str) -> float:
        """Get a factor based on historical feedback for this connection pair"""
        # In a real system, this would check if similar connections were accepted/rejected
        # For now, return 1.0 (no adjustment)
        return 1.0
    
    def accept_suggestion(self, suggestion: Dict[str, Any], relationship: str = "related") -> bool:
        """Accept a suggestion and create the connection in the graph"""
        source_id = suggestion['source_id']
        target_id = suggestion['target_id']
        
        # Verify nodes exist
        if not self.graph_db.get_node(source_id) or not self.graph_db.get_node(target_id):
            return False
        
        # Create the edge
        edge = Edge(
            source_id=source_id,
            target_id=target_id,
            relationship=relationship,
            metadata={
                'suggested_by': 'connection_suggestion_engine',
                'suggestion_score': suggestion.get('score', 0.5),
                'accepted_at': datetime.now().isoformat(),
                'relationship_type': suggestion.get('relationship_type', 'related')
            }
        )
        
        success = self.graph_db.add_edge(edge)
        
        if success:
            # Record the accepted suggestion
            self.accepted_suggestions.append({
                'suggestion': suggestion,
                'created_edge': edge.to_dict() if hasattr(edge, 'to_dict') else str(edge),
                'accepted_at': datetime.now().isoformat()
            })
            
            # Log the connection creation
            if self.observer:
                self.observer.log_activity(
                    ActivityType.DISTILLATION,
                    f"Accepted connection suggestion: {source_id} -> {target_id}",
                    node_ids=[source_id, target_id],
                    metadata={'relationship': relationship, 'score': suggestion.get('score')}
                )
        
        return success
    
    def reject_suggestion(self, suggestion: Dict[str, Any], reason: str = "low_relevance") -> bool:
        """Reject a suggestion and record the feedback"""
        # Record the rejected suggestion
        self.rejected_suggestions.append({
            'suggestion': suggestion,
            'reason': reason,
            'rejected_at': datetime.now().isoformat()
        })
        
        # Store feedback for learning
        suggestion_key = (suggestion['source_id'], suggestion['target_id'])
        self.suggestion_feedback[suggestion_key] = {
            'rejected': True,
            'reason': reason,
            'timestamp': datetime.now().isoformat()
        }
        
        # Log the rejection
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,
                f"Rejected connection suggestion: {suggestion['source_id']} -> {suggestion['target_id']}",
                node_ids=[suggestion['source_id'], suggestion['target_id']],
                metadata={'reason': reason, 'score': suggestion.get('score')}
            )
        
        return True
    
    def get_suggestion_statistics(self) -> Dict[str, Any]:
        """Get statistics about suggestions"""
        total_accepted = len(self.accepted_suggestions)
        total_rejected = len(self.rejected_suggestions)
        total_interactions = total_accepted + total_rejected
        
        acceptance_rate = total_accepted / total_interactions if total_interactions > 0 else 0
        
        return {
            'total_accepted': total_accepted,
            'total_rejected': total_rejected,
            'total_interactions': total_interactions,
            'acceptance_rate': acceptance_rate,
            'last_accepted': self.accepted_suggestions[-1]['accepted_at'] if self.accepted_suggestions else None,
            'last_rejected': self.rejected_suggestions[-1]['rejected_at'] if self.rejected_suggestions else None
        }


class IntelligentConnectionSystem:
    """Main system for intelligent connection discovery and suggestions"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        self.suggestion_engine = ConnectionSuggestionEngine(graph_db, observer)
        self.connection_mapper = ConnectionMapper(graph_db)
        
        # Maintain a cache of recent suggestions to avoid duplicates
        self.recent_suggestions = {}
        self.cache_duration = 3600  # 1 hour in seconds
    
    def suggest_connections_for_topic(self, topic: str, max_suggestions: int = 10) -> List[Dict[str, Any]]:
        """Suggest connections for a specific topic"""
        # Find nodes related to the topic
        topic_nodes = self.graph_db.find_nodes_by_content(topic)
        topic_node_ids = [node.id for node in topic_nodes]
        
        if not topic_node_ids:
            return []
        
        # Generate suggestions based on topic context
        return self.suggestion_engine.generate_smart_suggestions(
            context_nodes=topic_node_ids,
            threshold=0.5,
            max_suggestions=max_suggestions
        )
    
    def suggest_connections_for_node(self, node_id: str, max_suggestions: int = 5) -> List[Dict[str, Any]]:
        """Suggest connections for a specific node"""
        return self.suggestion_engine.generate_smart_suggestions(
            focus_node_id=node_id,
            threshold=0.6,
            max_suggestions=max_suggestions
        )
    
    def suggest_connections_for_graph(self, max_suggestions: int = 20) -> List[Dict[str, Any]]:
        """Suggest connections across the entire graph"""
        return self.suggestion_engine.generate_smart_suggestions(
            threshold=0.7,  # Higher threshold for graph-wide suggestions
            max_suggestions=max_suggestions
        )
    
    def auto_connect_similar_nodes(self, similarity_threshold: float = 0.7, 
                                 max_connections: int = 100) -> Dict[str, Any]:
        """Automatically connect similar nodes in the graph"""
        connections_made = 0
        suggestions_considered = 0
        
        # Get all suggestions above the threshold
        all_suggestions = self.suggestion_engine.generate_smart_suggestions(
            threshold=similarity_threshold,
            max_suggestions=max_connections * 2  # Get more than we need to account for filtering
        )
        
        results = {
            'connections_attempted': 0,
            'connections_successful': 0,
            'connections_skipped': 0,
            'suggestions_considered': len(all_suggestions)
        }
        
        for suggestion in all_suggestions[:max_connections]:
            # Check if edge already exists
            edge_exists = False
            for edge in self.graph_db.edges:
                if (edge.source_id == suggestion['source_id'] and edge.target_id == suggestion['target_id']) or \
                   (edge.source_id == suggestion['target_id'] and edge.target_id == suggestion['source_id']):
                    edge_exists = True
                    results['connections_skipped'] += 1
                    break
            
            if not edge_exists:
                results['connections_attempted'] += 1
                success = self.suggestion_engine.accept_suggestion(suggestion)
                if success:
                    results['connections_successful'] += 1
        
        # Log the auto-connection activity
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,
                f"Auto-connected nodes: {results['connections_successful']} successful out of {results['connections_attempted']} attempts",
                metadata=results
            )
        
        return results
    
    def get_connection_insights(self) -> Dict[str, Any]:
        """Get insights about connections in the graph"""
        insights = {
            'graph_density': 0.0,
            'most_connected_nodes': [],
            'connection_types': {},
            'suggestion_stats': self.suggestion_engine.get_suggestion_statistics()
        }
        
        # Calculate graph density
        n_nodes = len(self.graph_db.nodes)
        n_edges = len(self.graph_db.edges)
        if n_nodes > 1:
            max_possible_edges = n_nodes * (n_nodes - 1) / 2
            insights['graph_density'] = n_edges / max_possible_edges if max_possible_edges > 0 else 0
        
        # Find most connected nodes
        connection_counts = {}
        for edge in self.graph_db.edges:
            connection_counts[edge.source_id] = connection_counts.get(edge.source_id, 0) + 1
            connection_counts[edge.target_id] = connection_counts.get(edge.target_id, 0) + 1
        
        sorted_connections = sorted(connection_counts.items(), key=lambda x: x[1], reverse=True)
        insights['most_connected_nodes'] = sorted_connections[:10]  # Top 10
        
        # Count connection types
        for edge in self.graph_db.edges:
            rel_type = edge.relationship
            insights['connection_types'][rel_type] = insights['connection_types'].get(rel_type, 0) + 1
        
        return insights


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
        metadata={"url": "https://example.com/ai", "title": "AI Introduction"}
    )
    node1_id = graph.add_node(node1)
    
    node2 = Node(
        node_type="research_material",
        content="Machine learning is a subset of artificial intelligence that focuses on algorithms that can learn from data.",
        metadata={"url": "https://example.com/ml", "title": "ML Basics"}
    )
    node2_id = graph.add_node(node2)
    
    node3 = Node(
        node_type="finding",
        content="Neural networks are powerful tools for pattern recognition in AI systems.",
        metadata={"source": "research_paper_1"}
    )
    node3_id = graph.add_node(node3)
    
    # Create intelligent connection system
    connection_system = IntelligentConnectionSystem(graph, observer)
    
    # Suggest connections for the first node
    suggestions = connection_system.suggest_connections_for_node(node1_id)
    print(f"Found {len(suggestions)} suggestions for node {node1_id}")
    
    # Accept the first suggestion if it exists
    if suggestions:
        print(f"Accepting suggestion: {suggestions[0]['source_id']} -> {suggestions[0]['target_id']}")
        success = connection_system.suggestion_engine.accept_suggestion(suggestions[0])
        print(f"Suggestion accepted: {success}")
    
    # Suggest connections for a topic
    topic_suggestions = connection_system.suggest_connections_for_topic("artificial intelligence")
    print(f"Found {len(topic_suggestions)} topic-based suggestions")
    
    # Get connection insights
    insights = connection_system.get_connection_insights()
    print(f"Graph density: {insights['graph_density']:.2f}")
    print(f"Connection types: {insights['connection_types']}")
    print(f"Suggestion stats: {insights['suggestion_stats']}")
    
    # Auto-connect similar nodes
    auto_results = connection_system.auto_connect_similar_nodes(similarity_threshold=0.3)
    print(f"Auto-connection results: {auto_results}")