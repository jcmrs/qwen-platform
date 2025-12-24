"""
Knowledge distillation processes
Implements the transformation of raw information into distilled knowledge
"""

import re
from typing import Dict, List, Any, Tuple, Optional
from graph_db import GraphDB, Node, Edge
from verification import SourceVerifier
from connection_mapper import CrossReferenceAnalyzer
from observability import ResearchObserver, ActivityType


class KnowledgeExtractor:
    """Extracts key information from research materials to form knowledge"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
        self.verifier = SourceVerifier()
        self.cross_ref_analyzer = CrossReferenceAnalyzer(graph_db)
    
    def extract_knowledge(self, source_node_ids: List[str]) -> List[Node]:
        """Extract knowledge from source nodes"""
        knowledge_nodes = []
        
        for node_id in source_node_ids:
            source_node = self.graph_db.get_node(node_id)
            if not source_node:
                continue
            
            # Extract key information from the source
            extracted_info = self._extract_key_information(source_node)
            
            if extracted_info:
                # Create knowledge node
                knowledge_node = Node(
                    node_type='knowledge',
                    content=extracted_info['content'],
                    metadata={
                        'extracted_from': node_id,
                        'extraction_method': 'key_info_extraction',
                        'confidence': extracted_info['confidence'],
                        'entities': extracted_info['entities'],
                        'relationships': extracted_info['relationships'],
                        'source_trust': source_node.metadata.get('verification', {}).get('overall_trust_score', 0.5)
                    }
                )
                
                knowledge_nodes.append(knowledge_node)
        
        return knowledge_nodes
    
    def _extract_key_information(self, node: Node) -> Optional[Dict[str, Any]]:
        """Extract key information from a node's content"""
        content = str(node.content)
        
        # Extract entities (people, places, organizations, etc.)
        entities = self._extract_entities(content)
        
        # Extract relationships between entities
        relationships = self._extract_relationships(content, entities)
        
        # Extract key concepts and facts
        key_facts = self._extract_key_facts(content)
        
        # Combine into distilled knowledge
        if key_facts:
            # Calculate confidence based on source verification and content analysis
            source_trust = node.metadata.get('verification', {}).get('overall_trust_score', 0.5)
            content_confidence = self._calculate_content_confidence(content, key_facts)
            confidence = min(1.0, (source_trust + content_confidence) / 2)
            
            return {
                'content': ' '.join(key_facts),
                'entities': entities,
                'relationships': relationships,
                'confidence': confidence
            }
        
        return None
    
    def _extract_entities(self, content: str) -> List[Dict[str, str]]:
        """Extract named entities from content"""
        entities = []
        
        # Simple pattern-based extraction (in practice, would use NLP libraries)
        # Extract capitalized words that might be entities
        words = content.split()
        potential_entities = []
        
        for i, word in enumerate(words):
            # Look for capitalized words that might be entities
            if word[0].isupper() and len(word) > 2 and word.lower() not in ['the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'had', 'her', 'was', 'one', 'our', 'out', 'day', 'get', 'has', 'him', 'his', 'how', 'its', 'may', 'new', 'now', 'old', 'see', 'two', 'who', 'boy', 'did', 'man', 'men', 'run', 'too', 'yes']:
                # Check if it's followed by another capitalized word (potential multi-word entity)
                if i < len(words) - 1 and words[i+1][0].isupper():
                    potential_entities.append(f"{word} {words[i+1]}")
                else:
                    potential_entities.append(word)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_entities = []
        for entity in potential_entities:
            if entity not in seen:
                seen.add(entity)
                unique_entities.append({
                    'name': entity,
                    'type': self._classify_entity_type(entity)
                })
        
        return unique_entities[:20]  # Limit to top 20 entities
    
    def _classify_entity_type(self, entity: str) -> str:
        """Classify the type of an entity"""
        entity_lower = entity.lower()
        
        # Simple classification based on common patterns
        person_indicators = ['jr', 'sr', 'dr', 'prof', 'mr', 'mrs', 'ms', 'president', 'ceo']
        if any(indicator in entity_lower for indicator in person_indicators):
            return 'person'
        
        if entity_lower in ['company', 'corporation', 'inc', 'llc', 'ltd', 'group']:
            return 'organization'
        
        # Check for common country names
        countries = ['united states', 'china', 'india', 'japan', 'germany', 'united kingdom', 'france', 'brazil', 'italy', 'canada']
        if entity_lower in countries or any(country in entity_lower for country in countries):
            return 'location'
        
        # Default to 'concept' for now
        return 'concept'
    
    def _extract_relationships(self, content: str, entities: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """Extract relationships between entities"""
        relationships = []
        
        # Simple co-occurrence based relationship extraction
        entity_names = [entity['name'] for entity in entities]
        
        for i, entity1 in enumerate(entity_names):
            for entity2 in entity_names[i+1:]:
                if entity1 != entity2 and (entity1 in content and entity2 in content):
                    # Calculate distance between entities in text as a simple relationship measure
                    pos1 = content.lower().find(entity1.lower())
                    pos2 = content.lower().find(entity2.lower())
                    
                    if pos1 != -1 and pos2 != -1:
                        distance = abs(pos1 - pos2)
                        if distance < 200:  # Only consider close entities as related
                            relationships.append({
                                'entity1': entity1,
                                'entity2': entity2,
                                'type': 'co_occurrence',
                                'distance': distance
                            })
        
        return relationships
    
    def _extract_key_facts(self, content: str) -> List[str]:
        """Extract key facts from content"""
        # Look for sentences that contain facts (numbers, dates, etc.)
        sentences = re.split(r'[.!?]+', content)
        key_facts = []
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 10:  # Skip very short sentences
                # Look for sentences with numbers, dates, or other indicators of facts
                if re.search(r'\d{4}|\d+%', sentence) or ' according to ' in sentence.lower():
                    key_facts.append(sentence)
        
        return key_facts[:10]  # Limit to top 10 facts
    
    def _calculate_content_confidence(self, content: str, key_facts: List[str]) -> float:
        """Calculate confidence in the content based on various factors"""
        confidence = 0.5  # Base confidence
        
        # Boost for more key facts
        confidence += min(0.3, len(key_facts) * 0.05)
        
        # Boost for longer content (more comprehensive)
        word_count = len(content.split())
        if word_count > 500:
            confidence += 0.1
        elif word_count > 200:
            confidence += 0.05
        
        # Adjust for emotional language
        emotional_ratio = self._calculate_emotional_language_ratio(content)
        confidence -= min(0.3, emotional_ratio * 2)  # Reduce confidence for emotional content
        
        return max(0.1, min(1.0, confidence))
    
    def _calculate_emotional_language_ratio(self, content: str) -> float:
        """Calculate ratio of emotional language in content"""
        emotional_words = [
            'amazing', 'shocking', 'unbelievable', 'incredible', 'unprecedented',
            'shocking', 'incredible', 'fantastic', 'terrible', 'horrible', 'wonderful',
            'disgusting', 'incredible', 'unbelievable', 'phenomenal', 'extraordinary',
            'obviously', 'clearly', 'obviously', 'definitely', 'absolutely'
        ]
        
        words = content.lower().split()
        emotional_count = sum(1 for word in words if word in emotional_words)
        
        return emotional_count / len(words) if words else 0


class KnowledgeDistiller:
    """Main system for distilling knowledge from research materials"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        self.extractor = KnowledgeExtractor(graph_db)
        self.cross_ref_analyzer = CrossReferenceAnalyzer(graph_db)
    
    def distill_knowledge(self, source_node_ids: List[str], 
                         validation_required: bool = True) -> List[str]:
        """Distill knowledge from source nodes and add to graph"""
        
        # Log the distillation activity
        if self.observer:
            log_entry = self.observer.log_activity(
                ActivityType.DISTILLATION,
                f"Starting knowledge distillation from {len(source_node_ids)} sources",
                node_ids=source_node_ids,
                metadata={'source_count': len(source_node_ids)}
            )
        
        try:
            # Extract knowledge from sources
            knowledge_nodes = self.extractor.extract_knowledge(source_node_ids)
            
            # Validate knowledge if required
            if validation_required:
                knowledge_nodes = self._validate_knowledge(knowledge_nodes)
            
            # Add knowledge nodes to graph
            knowledge_node_ids = []
            for knowledge_node in knowledge_nodes:
                node_id = self.graph_db.add_node(knowledge_node)
                knowledge_node_ids.append(node_id)
                
                # Connect to source nodes
                for source_id in source_node_ids:
                    self.graph_db.add_edge(Edge(
                        source_id=source_id,
                        target_id=node_id,
                        relationship='distills_to'
                    ))
            
            # Log successful distillation
            if self.observer:
                self.observer.complete_activity(log_entry, success=True)
                
                # Log each knowledge creation
                for node_id in knowledge_node_ids:
                    knowledge_log = self.observer.log_activity(
                        ActivityType.DISTILLATION,
                        f"Created knowledge node from distillation",
                        node_ids=[node_id],
                        metadata={'created_from_sources': source_node_ids}
                    )
                    self.observer.complete_activity(knowledge_log, success=True)
            
            return knowledge_node_ids
            
        except Exception as e:
            if self.observer:
                self.observer.complete_activity(log_entry, success=False, error_message=str(e))
            raise
    
    def _validate_knowledge(self, knowledge_nodes: List[Node]) -> List[Node]:
        """Validate knowledge nodes using cross-referencing and verification"""
        validated_nodes = []
        
        for node in knowledge_nodes:
            # Check if the knowledge is supported by multiple sources
            confidence = node.metadata.get('confidence', 0.5)
            
            # Cross-reference with other knowledge in the system
            cross_refs = self._find_cross_references(node)
            if cross_refs:
                # Boost confidence if supported by other sources
                confidence = min(1.0, confidence + 0.2)
            
            # Update confidence in metadata
            node.metadata['confidence'] = confidence
            node.metadata['validated'] = True
            node.metadata['validation_sources'] = [ref['node_id'] for ref in cross_refs]
            
            validated_nodes.append(node)
        
        return validated_nodes
    
    def _find_cross_references(self, knowledge_node: Node) -> List[Dict[str, Any]]:
        """Find cross-references to support the knowledge"""
        cross_refs = []
        
        # Look for other nodes that might support this knowledge
        all_nodes = list(self.graph_db.nodes.values())
        
        for node in all_nodes:
            if node.type in ['knowledge', 'finding'] and node.id != knowledge_node.id:
                # Check for semantic similarity
                similarity = self._calculate_content_similarity(knowledge_node, node)
                if similarity > 0.6:  # High similarity threshold
                    cross_refs.append({
                        'node_id': node.id,
                        'similarity': similarity,
                        'support_type': 'semantic_support'
                    })
        
        return cross_refs
    
    def _calculate_content_similarity(self, node1: Node, node2: Node) -> float:
        """Calculate similarity between two nodes' content"""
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
    
    def distill_by_topic(self, topic: str) -> List[str]:
        """Distill knowledge specifically related to a topic"""
        # Find all research materials related to the topic
        topic_nodes = self.graph_db.find_nodes_by_content(topic)
        source_ids = [node.id for node in topic_nodes if node.type == 'research_material']
        
        if not source_ids:
            return []
        
        # Distill knowledge from these sources
        return self.distill_knowledge(source_ids)


class KnowledgeSynthesizer:
    """Synthesizes multiple pieces of knowledge into higher-level insights"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
    
    def synthesize_knowledge(self, knowledge_node_ids: List[str]) -> Optional[Node]:
        """Synthesize multiple knowledge pieces into a higher-level insight"""
        knowledge_nodes = [self.graph_db.get_node(node_id) for node_id in knowledge_node_ids 
                          if self.graph_db.get_node(node_id)]
        
        if len(knowledge_nodes) < 2:
            return None  # Need at least 2 pieces of knowledge to synthesize
        
        # Extract common themes and connections
        themes = self._extract_common_themes(knowledge_nodes)
        connections = self._identify_connections(knowledge_nodes)
        
        # Create synthesized knowledge
        synthesized_content = self._create_synthesized_content(themes, connections)
        
        # Calculate confidence based on source confidences
        source_confidences = [node.metadata.get('confidence', 0.5) for node in knowledge_nodes]
        avg_confidence = sum(source_confidences) / len(source_confidences)
        
        synthesized_node = Node(
            node_type='synthesized_knowledge',
            content=synthesized_content,
            metadata={
                'synthesized_from': knowledge_node_ids,
                'themes': themes,
                'connections': connections,
                'confidence': avg_confidence,
                'source_count': len(knowledge_nodes)
            }
        )
        
        return synthesized_node
    
    def _extract_common_themes(self, knowledge_nodes: List[Node]) -> List[str]:
        """Extract common themes from multiple knowledge nodes"""
        all_entities = []
        all_content = []
        
        for node in knowledge_nodes:
            all_content.append(str(node.content))
            all_entities.extend(node.metadata.get('entities', []))
        
        # Simple theme extraction based on common entities and terms
        combined_content = ' '.join(all_content).lower()
        words = re.findall(r'\b\w+\b', combined_content)
        
        # Count word frequency
        word_freq = {}
        for word in words:
            if len(word) > 4:  # Only consider words longer than 4 characters
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Get top words as potential themes
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        themes = [word for word, freq in sorted_words[:10] if freq > 1]
        
        return themes
    
    def _identify_connections(self, knowledge_nodes: List[Node]) -> List[Dict[str, Any]]:
        """Identify connections between knowledge pieces"""
        connections = []
        
        for i, node1 in enumerate(knowledge_nodes):
            for j, node2 in enumerate(knowledge_nodes[i+1:], i+1):
                # Calculate similarity between knowledge pieces
                similarity = self._calculate_content_similarity(node1, node2)
                if similarity > 0.3:  # Threshold for connection
                    connections.append({
                        'node1_id': node1.id,
                        'node2_id': node2.id,
                        'similarity': similarity,
                        'type': 'related'
                    })
        
        return connections
    
    def _create_synthesized_content(self, themes: List[str], connections: List[Dict[str, Any]]) -> str:
        """Create synthesized content from themes and connections"""
        content_parts = []
        
        if themes:
            content_parts.append(f"Common themes identified: {', '.join(themes[:5])}.")
        
        if connections:
            content_parts.append(f"Identified {len(connections)} connections between knowledge pieces.")
        
        return ' '.join(content_parts) or "Synthesized knowledge based on multiple sources."
    
    def _calculate_content_similarity(self, node1: Node, node2: Node) -> float:
        """Calculate similarity between two nodes' content"""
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


# Example usage
if __name__ == "__main__":
    from graph_db import GraphDB
    from observability import ResearchObserver
    
    # Create a graph database instance
    graph = GraphDB()
    
    # Create observer
    observer = ResearchObserver(graph)
    
    # Add some sample research materials
    material1 = Node(
        node_type="research_material",
        content="Artificial intelligence (AI) is intelligence demonstrated by machines, in contrast to the natural intelligence displayed by humans and animals. AI research has been defined as the field of study of intelligent agents.",
        metadata={"url": "https://example.com/ai", "title": "AI Introduction", "verification": {"overall_trust_score": 0.8}}
    )
    material1_id = graph.add_node(material1)
    
    material2 = Node(
        node_type="research_material",
        content="Machine learning is the study of computer algorithms that can improve automatically through experience and by the use of data. It is seen as a part of artificial intelligence.",
        metadata={"url": "https://example.com/ml", "title": "ML Basics", "verification": {"overall_trust_score": 0.75}}
    )
    material2_id = graph.add_node(material2)
    
    # Create knowledge distiller
    distiller = KnowledgeDistiller(graph, observer)
    
    # Distill knowledge from the materials
    knowledge_ids = distiller.distill_knowledge([material1_id, material2_id])
    print(f"Created {len(knowledge_ids)} knowledge nodes")
    
    # Create knowledge synthesizer
    synthesizer = KnowledgeSynthesizer(graph)
    
    # Synthesize the knowledge
    synthesized = synthesizer.synthesize_knowledge(knowledge_ids)
    if synthesized:
        synthesized_id = graph.add_node(synthesized)
        print(f"Created synthesized knowledge node: {synthesized_id}")
    
    # Get observability metrics
    metrics = observer.get_metrics()
    print(f"Distillation activities: {metrics['activity_types'].get('distillation', 0)}")