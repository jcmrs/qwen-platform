"""
Unified search and discovery across all components
Implements comprehensive search capabilities spanning research, distillation, and all system components
"""

from typing import Dict, List, Any, Optional, Union
from datetime import datetime
import re
from enum import Enum
from graph_db import GraphDB, Node, Edge
from discovery import DiscoveryEngine
from connection_mapper import ConnectionMapper
from knowledge_distillation import KnowledgeDistiller
from wisdom_extraction import WisdomExtractorSystem
from quality_control import QualityControlSystem
from provenance import ProvenanceManager
from connection_suggestions import IntelligentConnectionSystem
from observability import ResearchObserver, ActivityType


class SearchScope(Enum):
    """Scope of search across different system components"""
    RESEARCH_MATERIALS = "research_materials"
    KNOWLEDGE_NODES = "knowledge_nodes"
    WISDOM_NODES = "wisdom_nodes"
    CONNECTIONS = "connections"
    PROVENANCE = "provenance"
    ALL = "all"


class SearchResult:
    """Represents a result from unified search"""
    
    def __init__(self, result_type: str, node_id: str, content: str, 
                 score: float, metadata: Dict[str, Any] = None):
        self.result_type = result_type  # e.g., 'node', 'connection', 'provenance'
        self.node_id = node_id
        self.content = content
        self.score = score
        self.metadata = metadata or {}
        self.search_timestamp = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'result_type': self.result_type,
            'node_id': self.node_id,
            'content': self.content,
            'score': self.score,
            'metadata': self.metadata,
            'search_timestamp': self.search_timestamp.isoformat()
        }


class UnifiedSearchEngine:
    """Main engine for unified search across all system components"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        
        # Initialize component-specific searchers
        self.discovery_engine = DiscoveryEngine(graph_db)
        self.connection_mapper = ConnectionMapper(graph_db)
        self.knowledge_distiller = KnowledgeDistiller(graph_db, observer)
        self.wisdom_extractor = WisdomExtractorSystem(graph_db, observer)
        self.quality_control = QualityControlSystem(graph_db, observer)
        self.provenance_manager = ProvenanceManager(graph_db, observer)
        self.connection_system = IntelligentConnectionSystem(graph_db, observer)
        
        # Search configuration
        self.search_config = {
            'fuzzy_threshold': 0.7,
            'max_results': 50,
            'default_scope': SearchScope.ALL
        }
    
    def search(self, query: str, scope: SearchScope = SearchScope.ALL, 
              max_results: int = None) -> List[SearchResult]:
        """Perform unified search across all components"""
        if max_results is None:
            max_results = self.search_config['max_results']
        
        # Log the search activity
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,
                f"Unified search for query: '{query}' in scope: {scope.value}",
                metadata={'query': query, 'scope': scope.value, 'max_results': max_results}
            )
        
        all_results = []
        
        # Search based on scope
        if scope in [SearchScope.RESEARCH_MATERIALS, SearchScope.ALL]:
            all_results.extend(self._search_nodes_by_type(['research_material'], query))
        
        if scope in [SearchScope.KNOWLEDGE_NODES, SearchScope.ALL]:
            all_results.extend(self._search_nodes_by_type(['knowledge', 'synthesized_knowledge'], query))
        
        if scope in [SearchScope.WISDOM_NODES, SearchScope.ALL]:
            all_results.extend(self._search_nodes_by_type(['wisdom', 'cross_wisdom', 'contextualized_wisdom'], query))
        
        if scope in [SearchScope.CONNECTIONS, SearchScope.ALL]:
            all_results.extend(self._search_connections(query))
        
        if scope in [SearchScope.PROVENANCE, SearchScope.ALL]:
            all_results.extend(self._search_provenance(query))
        
        # Sort by score and limit results
        all_results.sort(key=lambda x: x.score, reverse=True)
        return all_results[:max_results]
    
    def _search_nodes_by_type(self, node_types: List[str], query: str) -> List[SearchResult]:
        """Search for nodes of specific types"""
        results = []
        
        for node_id, node in self.graph_db.nodes.items():
            if node.type in node_types:
                score = self._calculate_content_similarity(str(node.content), query)
                
                if score > self.search_config['fuzzy_threshold']:
                    result = SearchResult(
                        result_type='node',
                        node_id=node_id,
                        content=str(node.content)[:200],  # Truncate for display
                        score=score,
                        metadata={
                            'node_type': node.type,
                            'title': node.metadata.get('title', ''),
                            'url': node.metadata.get('url', ''),
                            'confidence': node.metadata.get('confidence', 0.5)
                        }
                    )
                    results.append(result)
        
        return results
    
    def _search_connections(self, query: str) -> List[SearchResult]:
        """Search for connections based on relationship types or metadata"""
        results = []
        
        for i, edge in enumerate(self.graph_db.edges):
            # Score based on relationship type and metadata
            relationship_score = 0.0
            if query.lower() in edge.relationship.lower():
                relationship_score = 0.9  # High score for matching relationship
            
            # Check metadata for query terms
            metadata_score = 0.0
            for key, value in edge.metadata.items():
                if query.lower() in str(key).lower() or query.lower() in str(value).lower():
                    metadata_score = 0.7
                    break
            
            final_score = max(relationship_score, metadata_score)
            
            if final_score > self.search_config['fuzzy_threshold']:
                result = SearchResult(
                    result_type='connection',
                    node_id=f"connection_{i}",
                    content=f"{edge.source_id} --[{edge.relationship}]--> {edge.target_id}",
                    score=final_score,
                    metadata={
                        'source_id': edge.source_id,
                        'target_id': edge.target_id,
                        'relationship': edge.relationship,
                        'edge_metadata': edge.metadata
                    }
                )
                results.append(result)
        
        return results
    
    def _search_provenance(self, query: str) -> List[SearchResult]:
        """Search for provenance records"""
        # This would search through provenance records
        # For now, we'll implement a simplified version
        results = []
        
        # In a real implementation, this would search through provenance records
        # For now, we'll just return empty results
        return results
    
    def _calculate_content_similarity(self, content: str, query: str) -> float:
        """Calculate similarity between content and query"""
        content_lower = content.lower()
        query_lower = query.lower()
        
        # Exact match
        if query_lower in content_lower:
            return 1.0
        
        # Token-based similarity
        content_tokens = set(re.findall(r'\b\w+\b', content_lower))
        query_tokens = set(re.findall(r'\b\w+\b', query_lower))
        
        if not query_tokens:
            return 0.0
        
        # Calculate Jaccard similarity
        intersection = content_tokens.intersection(query_tokens)
        union = content_tokens.union(query_tokens)
        
        if len(union) == 0:
            return 0.0
        
        jaccard_similarity = len(intersection) / len(union)
        
        # Boost for more complete matches
        if len(intersection) == len(query_tokens):
            # All query tokens found in content
            return min(1.0, jaccard_similarity * 1.5)
        
        return jaccard_similarity
    
    def search_by_context(self, context_requirements: Dict[str, Any], 
                         max_results: int = None) -> List[SearchResult]:
        """Search for content relevant to specific context requirements"""
        if max_results is None:
            max_results = self.search_config['max_results']
        
        # Build query from context requirements
        context_query_parts = []
        if 'domain' in context_requirements:
            context_query_parts.append(context_requirements['domain'])
        if 'scenario' in context_requirements:
            context_query_parts.append(context_requirements['scenario'])
        if 'audience' in context_requirements:
            context_query_parts.append(context_requirements['audience'])
        
        context_query = ' '.join(context_query_parts)
        
        # Search for nodes that match the context
        results = []
        
        for node_id, node in self.graph_db.nodes.items():
            # Score based on context relevance
            context_score = self._calculate_context_relevance(node, context_requirements)
            
            if context_score > 0.3:  # Threshold for context relevance
                result = SearchResult(
                    result_type='node',
                    node_id=node_id,
                    content=str(node.content)[:200],
                    score=context_score,
                    metadata={
                        'node_type': node.type,
                        'context_score': context_score,
                        'applicable_contexts': node.metadata.get('applicable_contexts', []),
                        'confidence': node.metadata.get('confidence', 0.5)
                    }
                )
                results.append(result)
        
        # Sort by context score and limit results
        results.sort(key=lambda x: x.score, reverse=True)
        return results[:max_results]
    
    def _calculate_context_relevance(self, node: Node, context_requirements: Dict[str, Any]) -> float:
        """Calculate how relevant a node is to given context requirements"""
        score = 0.0
        
        # Check if node has applicable contexts that match requirements
        node_contexts = node.metadata.get('applicable_contexts', [])
        required_context = context_requirements.get('domain', '').lower()
        
        if required_context and required_context in [ctx.lower() for ctx in node_contexts]:
            score += 0.5
        
        # Check content for context-related terms
        content = str(node.content).lower()
        for key, value in context_requirements.items():
            if isinstance(value, str) and value.lower() in content:
                score += 0.2
        
        # Cap at 1.0
        return min(1.0, score)
    
    def search_by_quality(self, min_quality: float = 0.7, 
                         node_types: List[str] = None) -> List[SearchResult]:
        """Search for high-quality nodes based on confidence scores"""
        if node_types is None:
            node_types = ['research_material', 'knowledge', 'wisdom']
        
        results = []
        
        for node_id, node in self.graph_db.nodes.items():
            if node.type in node_types:
                confidence = node.metadata.get('confidence', 0.5)
                
                if confidence >= min_quality:
                    result = SearchResult(
                        result_type='node',
                        node_id=node_id,
                        content=str(node.content)[:200],
                        score=confidence,
                        metadata={
                            'node_type': node.type,
                            'confidence': confidence,
                            'validation_status': node.metadata.get('validation_status', 'unknown'),
                            'title': node.metadata.get('title', ''),
                            'url': node.metadata.get('url', '')
                        }
                    )
                    results.append(result)
        
        # Sort by confidence score
        results.sort(key=lambda x: x.score, reverse=True)
        return results


class DiscoveryAssistant:
    """Assistant for intelligent discovery based on unified search results"""
    
    def __init__(self, search_engine: UnifiedSearchEngine, 
                 discovery_engine: DiscoveryEngine,
                 graph_db: GraphDB):
        self.search_engine = search_engine
        self.discovery_engine = discovery_engine
        self.graph_db = graph_db
    
    def discover_related_content(self, seed_node_id: str, depth: int = 2, 
                               max_new_nodes: int = 10) -> List[Dict[str, Any]]:
        """Discover related content starting from a seed node"""
        discovered = []
        
        # Get the seed node
        seed_node = self.graph_db.get_node(seed_node_id)
        if not seed_node:
            return []
        
        # Use the content of the seed node to discover related content
        seed_content = str(seed_node.content)
        
        # Perform progressive discovery
        discovery_path = self.discovery_engine.progressive_discovery(seed_node_id, depth)
        
        # Get related nodes from the discovery path
        for path_item in discovery_path.get('path', []):
            target_node = self.graph_db.get_node(path_item['to'])
            if target_node:
                discovered.append({
                    'node_id': target_node.id,
                    'content_preview': str(target_node.content)[:100],
                    'depth': path_item['depth'],
                    'relationship': 'discovered_via_progressive_search'
                })
        
        return discovered[:max_new_nodes]
    
    def suggest_new_sources(self, topic: str) -> List[Dict[str, Any]]:
        """Suggest new sources based on existing knowledge"""
        # Search for existing content related to the topic
        search_results = self.search_engine.search(topic, max_results=20)
        
        # Analyze the results to suggest new sources
        source_suggestions = []
        
        # Extract potential source domains from existing results
        domains_found = set()
        for result in search_results:
            if 'url' in result.metadata:
                import urllib.parse
                parsed = urllib.parse.urlparse(result.metadata['url'])
                domains_found.add(parsed.netloc)
        
        # Suggest new domains that might have related content
        for domain in domains_found:
            source_suggestions.append({
                'type': 'domain',
                'identifier': domain,
                'suggestion_reason': f'Domain found in related content for "{topic}"',
                'confidence': 0.7
            })
        
        return source_suggestions


class UnifiedDiscoverySystem:
    """Main system for unified search and discovery across all components"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        
        # Initialize the search engine
        self.search_engine = UnifiedSearchEngine(graph_db, observer)
        
        # Initialize the discovery assistant
        self.discovery_assistant = DiscoveryAssistant(
            self.search_engine,
            DiscoveryEngine(graph_db),
            graph_db
        )
        
        # Initialize other components
        self.connection_system = IntelligentConnectionSystem(graph_db, observer)
        self.knowledge_distiller = KnowledgeDistiller(graph_db, observer)
        self.wisdom_extractor = WisdomExtractorSystem(graph_db, observer)
    
    def comprehensive_search(self, query: str, 
                           context_requirements: Dict[str, Any] = None,
                           quality_threshold: float = 0.5,
                           max_results: int = 20) -> Dict[str, Any]:
        """Perform comprehensive search with multiple filters and context"""
        # Basic search
        basic_results = self.search_engine.search(query, max_results=max_results * 2)
        
        # Filter by quality if threshold specified
        if quality_threshold > 0:
            basic_results = [r for r in basic_results if r.score >= quality_threshold]
        
        # Apply context filtering if provided
        if context_requirements:
            context_results = self.search_engine.search_by_context(
                context_requirements, max_results * 2
            )
            # Combine and deduplicate results
            all_results = {r.node_id: r for r in basic_results + context_results}
            final_results = list(all_results.values())
        else:
            final_results = basic_results
        
        # Sort and limit
        final_results.sort(key=lambda x: x.score, reverse=True)
        final_results = final_results[:max_results]
        
        # Enhance results with additional information
        enhanced_results = []
        for result in final_results:
            enhanced = result.to_dict()
            
            # Add connection information
            if result.result_type == 'node':
                node = self.graph_db.get_node(result.node_id)
                if node:
                    neighbors = self.graph_db.get_neighbors(result.node_id)
                    enhanced['neighbor_count'] = len(neighbors)
                    enhanced['connection_types'] = list(set(n.type for n in neighbors))
            
            enhanced_results.append(enhanced)
        
        # Log the comprehensive search
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,
                f"Comprehensive search for query: '{query}' with {len(enhanced_results)} results",
                node_ids=[r['node_id'] for r in enhanced_results if r['result_type'] == 'node'],
                metadata={
                    'query': query,
                    'context_requirements': context_requirements,
                    'quality_threshold': quality_threshold,
                    'result_count': len(enhanced_results)
                }
            )
        
        return {
            'query': query,
            'context_requirements': context_requirements,
            'quality_threshold': quality_threshold,
            'results': enhanced_results,
            'total_found': len(final_results),
            'search_timestamp': datetime.now().isoformat()
        }
    
    def discover_and_connect(self, query: str, 
                           max_new_nodes: int = 5,
                           connection_threshold: float = 0.6) -> Dict[str, Any]:
        """Discover new content and automatically connect it to relevant nodes"""
        # Search for existing relevant content
        existing_results = self.search_engine.search(query, max_results=10)
        
        # Discover new related content
        new_discoveries = []
        for result in existing_results[:3]:  # Focus on top 3 results
            if result.result_type == 'node':
                discoveries = self.discovery_assistant.discover_related_content(
                    result.node_id, max_new_nodes=max_new_nodes
                )
                new_discoveries.extend(discoveries)
        
        # Suggest connections between new and existing content
        connection_suggestions = []
        for discovery in new_discoveries:
            for result in existing_results:
                if result.result_type == 'node':
                    # Calculate potential connection score
                    score = self.connection_system.suggestion_engine.connection_discovery.connection_scorer.score_connection(
                        discovery['node_id'], result.node_id
                    )
                    
                    if score >= connection_threshold:
                        connection_suggestions.append({
                            'source_id': discovery['node_id'],
                            'target_id': result.node_id,
                            'score': score,
                            'suggestion_type': 'discovery_to_existing'
                        })
        
        # Create the connections
        connections_made = 0
        for suggestion in connection_suggestions:
            # Create edge in the graph
            edge = Edge(
                source_id=suggestion['source_id'],
                target_id=suggestion['target_id'],
                relationship='discovered_related',
                metadata={
                    'discovery_score': suggestion['score'],
                    'created_by': 'unified_discovery_system',
                    'creation_method': 'discover_and_connect'
                }
            )
            if self.graph_db.add_edge(edge):
                connections_made += 1
        
        return {
            'new_discoveries': new_discoveries,
            'connection_suggestions': connection_suggestions,
            'connections_made': connections_made,
            'discovery_query': query
        }
    
    def get_discovery_insights(self) -> Dict[str, Any]:
        """Get insights about the discovery and search capabilities"""
        return {
            'total_nodes_searchable': len(self.graph_db.nodes),
            'total_edges_searchable': len(self.graph_db.edges),
            'node_types': list(set(node.type for node in self.graph_db.nodes.values())),
            'connection_types': list(set(edge.relationship for edge in self.graph_db.edges)),
            'search_capabilities': {
                'scopes_supported': [scope.value for scope in SearchScope],
                'quality_filtering': True,
                'contextual_search': True,
                'fuzzy_matching': True
            }
        }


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
        node_type="knowledge",
        content="Machine learning algorithms can learn patterns from data without being explicitly programmed.",
        metadata={"confidence": 0.8, "extracted_from": node1_id}
    )
    node2_id = graph.add_node(node2)
    
    node3 = Node(
        node_type="wisdom",
        content="The development of AI requires careful consideration of ethical implications and bias in training data.",
        metadata={"confidence": 0.75, "extracted_from": node2_id}
    )
    node3_id = graph.add_node(node3)
    
    # Create unified discovery system
    discovery_system = UnifiedDiscoverySystem(graph, observer)
    
    # Perform comprehensive search
    search_results = discovery_system.comprehensive_search(
        query="artificial intelligence",
        quality_threshold=0.7,
        max_results=10
    )
    
    print(f"Found {search_results['total_found']} results for 'artificial intelligence'")
    
    # Discover and connect related content
    discovery_results = discovery_system.discover_and_connect(
        query="machine learning",
        max_new_nodes=3,
        connection_threshold=0.5
    )
    
    print(f"Made {discovery_results['connections_made']} new connections")
    
    # Get discovery insights
    insights = discovery_system.get_discovery_insights()
    print(f"Discovery system insights: {insights}")
    
    # Search by context
    context_results = discovery_system.search_engine.search_by_context({
        'domain': 'technology',
        'scenario': 'AI development'
    })
    
    print(f"Found {len(context_results)} context-relevant results")