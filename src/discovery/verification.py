"""
Source integration and verification system
Implements verification mechanisms for research materials
"""

import hashlib
import json
import re
import requests
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from urllib.parse import urlparse
from graph_db import GraphDB, Node, Edge
import configparser

# Load configuration
config = configparser.ConfigParser()
config.read('config.ini')

class SourceVerifier:
    """System for verifying the authenticity and reliability of sources"""
    
    def __init__(self):
        self.trusted_domains = set([
            'edu', 'gov', 'org',  # Educational, government, organization domains
            'wikipedia.org', 'britannica.com',  # Reference sites
            'arxiv.org', 'pubmed.ncbi.nlm.nih.gov',  # Academic sources
        ])
        self.known_fact_checkers = [
            'snopes.com', 'factcheck.org', 'politifact.com'
        ]
        self.verification_cache = {}
    
    def verify_source(self, source_url: str, content: str = None) -> Dict[str, Any]:
        """Verify a source and return confidence score and metadata"""
        cache_key = hashlib.md5(f"{source_url}:{content or ''}".encode()).hexdigest()
        
        if cache_key in self.verification_cache:
            return self.verification_cache[cache_key]
        
        verification_result = {
            'url': source_url,
            'domain_trust_score': 0.0,
            'content_trust_score': 0.0,
            'overall_trust_score': 0.0,
            'is_reliable': False,
            'verification_details': {},
            'verified_at': datetime.now().isoformat()
        }
        
        # Check domain trust
        domain_trust = self._check_domain_trust(source_url)
        verification_result['domain_trust_score'] = domain_trust
        
        # Check content trust if provided
        if content:
            content_trust = self._check_content_trust(content, source_url)
            verification_result['content_trust_score'] = content_trust
        else:
            content_trust = 0.5  # Default if no content provided
        
        # Calculate overall trust
        overall_trust = (domain_trust * 0.6) + (content_trust * 0.4)
        verification_result['overall_trust_score'] = overall_trust
        verification_result['is_reliable'] = overall_trust >= 0.7
        
        # Add verification details
        verification_result['verification_details'] = {
            'domain': self._get_domain(source_url),
            'is_trusted_domain': domain_trust >= 0.8,
            'content_analysis': self._analyze_content(content) if content else {}
        }
        
        # Cache result
        self.verification_cache[cache_key] = verification_result
        return verification_result
    
    def _get_domain(self, url: str) -> str:
        """Extract domain from URL"""
        try:
            parsed = urlparse(url)
            return parsed.netloc.lower()
        except:
            return url.lower()
    
    def _check_domain_trust(self, url: str) -> float:
        """Check trust level of domain"""
        domain = self._get_domain(url)
        
        # Check for trusted domains
        for trusted in self.trusted_domains:
            if domain.endswith(trusted):
                return 0.9  # High trust
        
        # Check for known fact checkers
        for checker in self.known_fact_checkers:
            if domain.endswith(checker):
                return 0.85  # High trust for fact checkers
        
        # Check for common untrustworthy patterns
        if any(pattern in domain for pattern in ['clickbait', 'rumor', 'unverified']):
            return 0.1  # Low trust
        
        # Default score based on domain type
        if domain.endswith('.edu') or domain.endswith('.gov') or domain.endswith('.org'):
            return 0.8  # High trust for .edu/.gov/.org
        elif domain.endswith('.com'):
            return 0.5  # Medium trust for .com
        else:
            return 0.3  # Lower trust for other domains
    
    def _check_content_trust(self, content: str, url: str = None) -> float:
        """Check trust level of content"""
        content_analysis = self._analyze_content(content)
        
        # Start with base score
        trust_score = 0.5
        
        # Adjust based on content characteristics
        if content_analysis.get('has_citations', False):
            trust_score += 0.2  # Citations increase trust
        
        if content_analysis.get('has_references', False):
            trust_score += 0.15  # References increase trust
        
        if content_analysis.get('emotional_language_ratio', 0) > 0.3:
            trust_score -= 0.2  # High emotional language decreases trust
        
        if content_analysis.get('factual_claims_ratio', 0) < 0.3:
            trust_score -= 0.1  # Low factual content decreases trust
        
        # Ensure score is within bounds
        return max(0.0, min(1.0, trust_score))
    
    def _analyze_content(self, content: str) -> Dict[str, Any]:
        """Analyze content for trust indicators"""
        analysis = {
            'word_count': len(content.split()),
            'has_citations': bool(re.search(r'\[\d+\]|\(.*[0-9]{4}.*\)', content)),
            'has_references': 'references' in content.lower() or 'bibliography' in content.lower(),
            'emotional_language_ratio': self._calculate_emotional_language_ratio(content),
            'factual_claims_ratio': self._calculate_factual_claims_ratio(content),
            'has_external_links': bool(re.search(r'https?://', content))
        }
        return analysis
    
    def _calculate_emotional_language_ratio(self, content: str) -> float:
        """Calculate ratio of emotional language in content"""
        emotional_words = [
            'amazing', 'shocking', 'unbelievable', 'incredible', 'unprecedented',
            'shocking', 'incredible', 'fantastic', 'terrible', 'horrible', 'wonderful',
            'disgusting', 'incredible', 'unbelievable', 'phenomenal', 'extraordinary'
        ]
        
        words = content.lower().split()
        emotional_count = sum(1 for word in words if word in emotional_words)
        
        return emotional_count / len(words) if words else 0
    
    def _calculate_factual_claims_ratio(self, content: str) -> float:
        """Calculate ratio of factual claims in content"""
        # Look for numbers, dates, statistics, etc. as indicators of factual content
        factual_indicators = [
            r'\d{4}',  # 4-digit years
            r'\d+%',   # Percentages
            r'\d+\.\d+',  # Decimal numbers
            r'\$\d+',  # Dollar amounts
        ]
        
        factual_count = 0
        for pattern in factual_indicators:
            factual_count += len(re.findall(pattern, content))
        
        # Estimate based on sentence structure too
        sentences = content.split('.')
        factual_sentences = 0
        
        for sentence in sentences:
            # Look for sentences that seem factual
            if any(indicator in sentence.lower() for indicator in 
                   ['according to', 'studies show', 'research indicates', 'data shows']):
                factual_sentences += 1
        
        total_indicators = factual_count + factual_sentences
        words = content.split()
        
        return min(1.0, total_indicators / max(1, len(words) / 10))  # Normalize


class SourceIntegrator:
    """System for integrating sources into the research graph with verification"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
        self.verifier = SourceVerifier()
        self.auto_verify = config.getboolean('research', 'auto_verify_sources', fallback=True)
    
    def integrate_source(self, source_data: Dict[str, Any]) -> Optional[str]:
        """Integrate a source into the research graph with verification"""
        source_type = source_data.get('type', 'web_resource')
        content = source_data.get('content', '')
        source_url = source_data.get('url', '')
        title = source_data.get('title', 'Untitled')
        
        # Verify the source if auto-verification is enabled
        verification_result = None
        if self.auto_verify and source_url:
            verification_result = self.verifier.verify_source(source_url, content)
        
        # Create node with verification metadata
        node_metadata = {
            'source_type': source_type,
            'title': title,
            'url': source_url,
            'integrated_at': datetime.now().isoformat(),
            'content_length': len(content)
        }
        
        if verification_result:
            node_metadata['verification'] = verification_result
        
        node = Node(
            node_type='research_material',
            content=content,
            metadata=node_metadata
        )
        
        node_id = self.graph_db.add_node(node)
        
        # If verification failed or is low confidence, mark with warning
        if verification_result and not verification_result.get('is_reliable', True):
            warning_node = Node(
                node_type='verification_warning',
                content=f"Low confidence source: {source_url}",
                metadata={
                    'source_node_id': node_id,
                    'trust_score': verification_result.get('overall_trust_score', 0),
                    'warning_created': datetime.now().isoformat()
                }
            )
            warning_node_id = self.graph_db.add_node(warning_node)
            
            # Connect the warning to the source
            self.graph_db.add_edge(Edge(
                source_id=node_id,
                target_id=warning_node_id,
                relationship='has_warning'
            ))
        
        return node_id
    
    def integrate_multiple_sources(self, sources: List[Dict[str, Any]]) -> List[str]:
        """Integrate multiple sources at once"""
        integrated_ids = []
        
        for source_data in sources:
            source_id = self.integrate_source(source_data)
            if source_id:
                integrated_ids.append(source_id)
        
        return integrated_ids
    
    def verify_existing_node(self, node_id: str) -> bool:
        """Verify an existing node in the graph"""
        node = self.graph_db.get_node(node_id)
        if not node or node.type != 'research_material':
            return False
        
        # Extract source information from node metadata
        source_url = node.metadata.get('url')
        if not source_url:
            return False
        
        # Verify the source
        verification_result = self.verifier.verify_source(source_url, node.content)
        
        # Update node metadata with verification
        node.metadata['verification'] = verification_result
        node.metadata['last_verified'] = datetime.now().isoformat()
        
        # If verification failed, add warning
        if not verification_result.get('is_reliable', True):
            warning_node = Node(
                node_type='verification_warning',
                content=f"Low confidence source: {source_url}",
                metadata={
                    'source_node_id': node_id,
                    'trust_score': verification_result.get('overall_trust_score', 0),
                    'warning_created': datetime.now().isoformat()
                }
            )
            warning_node_id = self.graph_db.add_node(warning_node)
            
            # Connect the warning to the source
            self.graph_db.add_edge(Edge(
                source_id=node_id,
                target_id=warning_node_id,
                relationship='has_warning'
            ))
        
        return True


class CrossReferenceSystem:
    """System for cross-referencing and validating information across sources"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
        self.verifier = SourceVerifier()
    
    def find_cross_references(self, node_id: str) -> List[Dict[str, Any]]:
        """Find cross-references to a node from other sources"""
        target_node = self.graph_db.get_node(node_id)
        if not target_node:
            return []
        
        cross_refs = []
        
        # Look for other nodes that might reference this one
        all_nodes = list(self.graph_db.nodes.values())
        
        for node in all_nodes:
            if node.id == node_id:
                continue  # Skip self
            
            # Check if this node references the target node
            if self._has_reference(node.content, target_node.content):
                cross_refs.append({
                    'referencing_node_id': node.id,
                    'referencing_node_type': node.type,
                    'confidence': self._calculate_reference_confidence(node, target_node),
                    'relationship_type': 'references'
                })
        
        return cross_refs
    
    def _has_reference(self, content1: str, content2: str) -> bool:
        """Check if content1 references content2"""
        # Simple implementation - check for shared key phrases
        content1_lower = content1.lower()
        content2_lower = content2.lower()
        
        # Extract key phrases (for now, just use common words)
        words1 = set(content1_lower.split()[:50])  # First 50 words as sample
        words2 = set(content2_lower.split()[:50])
        
        # Check for significant overlap
        common_words = words1.intersection(words2)
        if len(common_words) > 3:  # At least 3 common words
            return True
        
        # Check for URL references
        if 'http' in content1_lower and content2_lower in content1_lower:
            return True
        
        return False
    
    def _calculate_reference_confidence(self, ref_node: Node, target_node: Node) -> float:
        """Calculate confidence in the reference relationship"""
        # Start with source trust
        ref_trust = 0.5
        target_trust = 0.5
        
        # Get verification scores if available
        if 'verification' in ref_node.metadata:
            ref_trust = ref_node.metadata['verification'].get('overall_trust_score', 0.5)
        
        if 'verification' in target_node.metadata:
            target_trust = target_node.metadata['verification'].get('overall_trust_score', 0.5)
        
        # Average the trust scores
        return (ref_trust + target_trust) / 2


# Example usage
if __name__ == "__main__":
    from graph_db import GraphDB
    import re  # Import re for the emotional language function
    
    # Create a graph database instance
    graph = GraphDB()
    
    # Create a source integrator
    integrator = SourceIntegrator(graph)
    
    # Example: Integrate a source
    source_data = {
        'type': 'web_resource',
        'title': 'AI Research Overview',
        'url': 'https://en.wikipedia.org/wiki/Artificial_intelligence',
        'content': 'Artificial intelligence (AI) is intelligence demonstrated by machines, in contrast to the natural intelligence displayed by humans and animals...'
    }
    
    node_id = integrator.integrate_source(source_data)
    print(f"Integrated source with ID: {node_id}")
    
    # Example: Create another source and find cross-references
    source_data2 = {
        'type': 'web_resource', 
        'title': 'Machine Learning Basics',
        'url': 'https://example.com/ml',
        'content': 'Machine learning is a subset of artificial intelligence that focuses on algorithms...'
    }
    
    node_id2 = integrator.integrate_source(source_data2)
    print(f"Integrated second source with ID: {node_id2}")
    
    # Create cross-reference system
    xref_system = CrossReferenceSystem(graph)
    cross_refs = xref_system.find_cross_references(node_id)
    print(f"Found {len(cross_refs)} cross-references to node {node_id}")