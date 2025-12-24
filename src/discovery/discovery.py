"""
Discovery tools and progressive exploration mechanisms
Implements the "progressive discovery" concept from the axiom
"""

import re
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import time
from typing import List, Dict, Any, Optional
from graph_db import GraphDB, Node, Edge
import configparser
import os

# Load configuration
config = configparser.ConfigParser()
config.read('config.ini')

class DiscoveryEngine:
    """Core engine for progressive discovery and exploration"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
        self.discovery_depth = config.getint('research', 'discovery_depth', fallback=3)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Research-Knowledge-Distillation-System/1.0'
        })
    
    def discover_from_web(self, seed_url: str, max_pages: int = 10) -> List[Dict]:
        """Discover information starting from a web URL"""
        discovered_urls = []
        visited_urls = set()
        to_visit = [seed_url]
        
        while to_visit and len(discovered_urls) < max_pages:
            current_url = to_visit.pop(0)
            
            if current_url in visited_urls:
                continue
            
            visited_urls.add(current_url)
            
            try:
                response = self.session.get(current_url, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Extract text content
                    title = soup.title.string if soup.title else "No Title"
                    text_content = soup.get_text(strip=True, separator=' ')
                    
                    # Extract links for further discovery
                    links = soup.find_all('a', href=True)
                    for link in links:
                        absolute_url = urljoin(current_url, link['href'])
                        if self._is_valid_url(absolute_url) and absolute_url not in visited_urls:
                            to_visit.append(absolute_url)
                    
                    # Create node for this page
                    page_node = Node(
                        node_type='web_resource',
                        content=text_content[:1000],  # Truncate long content
                        metadata={
                            'url': current_url,
                            'title': title,
                            'discovered_at': time.time(),
                            'content_length': len(text_content)
                        }
                    )
                    node_id = self.graph_db.add_node(page_node)
                    
                    discovered_urls.append({
                        'url': current_url,
                        'title': title,
                        'node_id': node_id,
                        'content_length': len(text_content)
                    })
                    
                    print(f"Discovered: {title} - {current_url}")
                    
            except Exception as e:
                print(f"Error discovering {current_url}: {str(e)}")
            
            time.sleep(1)  # Be respectful to servers
        
        return discovered_urls
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if a URL is valid and should be processed"""
        try:
            result = urlparse(url)
            return all([result.scheme in ['http', 'https'], result.netloc])
        except:
            return False
    
    def discover_connections(self, node_id: str, search_term: str = None) -> List[str]:
        """Discover connections from a node based on content analysis"""
        source_node = self.graph_db.get_node(node_id)
        if not source_node:
            return []
        
        connections_found = []
        
        # Look for potential connections in the graph
        all_nodes = list(self.graph_db.nodes.values())
        
        for target_node in all_nodes:
            if target_node.id == node_id:
                continue  # Don't connect to self
            
            # Check for semantic connections
            connection_strength = self._calculate_connection_strength(
                source_node, target_node, search_term
            )
            
            if connection_strength > 0.5:  # Threshold for significant connection
                # Create edge between nodes
                edge = Edge(
                    source_id=node_id,
                    target_id=target_node.id,
                    relationship='semantically_related',
                    metadata={
                        'strength': connection_strength,
                        'discovered_at': time.time(),
                        'type': 'semantic'
                    }
                )
                
                if self.graph_db.add_edge(edge):
                    connections_found.append(target_node.id)
        
        return connections_found
    
    def _calculate_connection_strength(self, node1: Node, node2: Node, search_term: str = None) -> float:
        """Calculate the strength of connection between two nodes"""
        # Simple text-based similarity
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
        
        base_similarity = len(intersection) / len(union)
        
        # Boost if search term is relevant to both
        if search_term:
            search_term_lower = search_term.lower()
            if search_term_lower in content1 and search_term_lower in content2:
                base_similarity *= 1.5  # Boost for search term relevance
        
        # Normalize to 0-1 range
        return min(base_similarity, 1.0)
    
    def progressive_discovery(self, start_node_id: str, depth: int = None) -> Dict:
        """Perform progressive discovery starting from a node"""
        if depth is None:
            depth = self.discovery_depth
        
        discovery_path = {
            'start_node': start_node_id,
            'depth': depth,
            'discovered_nodes': [],
            'discovered_edges': [],
            'path': []
        }
        
        current_level_nodes = [start_node_id]
        visited_nodes = {start_node_id}
        
        for current_depth in range(depth):
            next_level_nodes = []
            
            for node_id in current_level_nodes:
                # Get neighbors of current node
                neighbors = self.graph_db.get_neighbors(node_id)
                
                for neighbor in neighbors:
                    if neighbor.id not in visited_nodes:
                        visited_nodes.add(neighbor.id)
                        next_level_nodes.append(neighbor.id)
                        
                        # Record this discovery
                        discovery_path['discovered_nodes'].append(neighbor.id)
                        discovery_path['path'].append({
                            'from': node_id,
                            'to': neighbor.id,
                            'depth': current_depth + 1
                        })
            
            current_level_nodes = next_level_nodes
            
            if not current_level_nodes:
                # No more nodes to explore at this depth
                break
        
        return discovery_path
    
    def discover_from_file(self, file_path: str) -> Optional[Node]:
        """Discover information from a local file"""
        if not os.path.exists(file_path):
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # Create node for the file content
            file_node = Node(
                node_type='document',
                content=content[:5000],  # Truncate very long documents
                metadata={
                    'file_path': file_path,
                    'file_size': len(content),
                    'file_type': os.path.splitext(file_path)[1],
                    'discovered_at': time.time()
                }
            )
            
            node_id = self.graph_db.add_node(file_node)
            return file_node
            
        except Exception as e:
            print(f"Error reading file {file_path}: {str(e)}")
            return None


class ResearchAssistant:
    """Assistant that helps with research tasks using discovery mechanisms"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
        self.discovery_engine = DiscoveryEngine(graph_db)
    
    def research_topic(self, topic: str, seed_urls: List[str] = None) -> Dict:
        """Perform comprehensive research on a topic"""
        results = {
            'topic': topic,
            'discovered_materials': [],
            'findings': [],
            'connections': []
        }
        
        # If seed URLs provided, start discovery from there
        if seed_urls:
            for url in seed_urls:
                discovered = self.discovery_engine.discover_from_web(url, max_pages=5)
                results['discovered_materials'].extend(discovered)
        
        # Search for existing materials in the graph that relate to the topic
        topic_nodes = self.graph_db.find_nodes_by_content(topic)
        
        for node in topic_nodes:
            # Discover connections from this node
            connected_nodes = self.discovery_engine.discover_connections(node.id, topic)
            results['connections'].extend(connected_nodes)
        
        return results


# Example usage
if __name__ == "__main__":
    # Create a graph database instance
    graph = GraphDB()
    
    # Create a discovery engine
    discovery = DiscoveryEngine(graph)
    
    # Example: Discover from a web resource
    # results = discovery.discover_from_web("https://en.wikipedia.org/wiki/Artificial_intelligence", max_pages=3)
    # print(f"Discovered {len(results)} resources")
    
    # Example: Create some nodes and discover connections
    node1 = Node(node_type="topic", content="Artificial Intelligence and machine learning algorithms")
    node1_id = graph.add_node(node1)
    
    node2 = Node(node_type="topic", content="Machine learning algorithms and neural networks")
    node2_id = graph.add_node(node2)
    
    node3 = Node(node_type="topic", content="Quantum computing basics")
    node3_id = graph.add_node(node3)
    
    # Discover connections
    connections = discovery.discover_connections(node1_id, "machine learning")
    print(f"Found {len(connections)} connections from node {node1_id}")
    
    # Perform progressive discovery
    path = discovery.progressive_discovery(node1_id, depth=2)
    print(f"Progressive discovery path: {path}")