"""
Wisdom extraction and contextualization tools
Implements the transformation of knowledge into wisdom with contextual understanding
"""

from typing import Dict, List, Any, Optional, Tuple
from graph_db import GraphDB, Node, Edge
from knowledge_distillation import KnowledgeSynthesizer
from verification import SourceVerifier
from connection_mapper import ConnectionMapper
from observability import ResearchObserver, ActivityType
import re
from datetime import datetime


class WisdomExtractor:
    """Extracts wisdom from knowledge by adding contextual understanding and deeper insights"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
        self.synthesizer = KnowledgeSynthesizer(graph_db)
        self.connection_mapper = ConnectionMapper(graph_db)
    
    def extract_wisdom(self, knowledge_node_ids: List[str]) -> List[Node]:
        """Extract wisdom from knowledge nodes"""
        wisdom_nodes = []
        
        # Get the knowledge nodes
        knowledge_nodes = [self.graph_db.get_node(node_id) for node_id in knowledge_node_ids 
                          if self.graph_db.get_node(node_id)]
        
        if len(knowledge_nodes) < 1:
            return []
        
        # Analyze the knowledge for deeper patterns and insights
        for knowledge_node in knowledge_nodes:
            wisdom_content, context = self._analyze_for_wisdom(knowledge_node)
            
            if wisdom_content:
                wisdom_node = Node(
                    node_type='wisdom',
                    content=wisdom_content,
                    metadata={
                        'extracted_from': knowledge_node.id,
                        'context': context,
                        'extraction_method': 'pattern_analysis',
                        'confidence': self._calculate_wisdom_confidence(knowledge_node),
                        'applicable_contexts': self._determine_applicable_contexts(knowledge_node),
                        'derived_insights': self._extract_insights(knowledge_node)
                    }
                )
                wisdom_nodes.append(wisdom_node)
        
        # Look for patterns across multiple knowledge nodes
        if len(knowledge_nodes) > 1:
            cross_wisdom = self._extract_cross_wisdom(knowledge_nodes)
            if cross_wisdom:
                wisdom_nodes.extend(cross_wisdom)
        
        return wisdom_nodes
    
    def _analyze_for_wisdom(self, knowledge_node: Node) -> Tuple[Optional[str], Dict[str, Any]]:
        """Analyze a knowledge node for wisdom-level insights"""
        content = str(knowledge_node.content)
        
        # Look for patterns that indicate wisdom:
        # - Cause and effect relationships
        # - General principles
        # - Contextual considerations
        # - Long-term implications
        
        wisdom_indicators = {
            'cause_effect': [],
            'principles': [],
            'context_considerations': [],
            'implications': []
        }
        
        # Look for cause-effect relationships
        cause_effect_patterns = [
            r'when.*then',
            r'if.*then',
            r'because.*so',
            r'therefore',
            r'thus',
            r'consequently',
            r'as a result'
        ]
        
        for pattern in cause_effect_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            wisdom_indicators['cause_effect'].extend(matches)
        
        # Look for principle statements
        principle_patterns = [
            r'generally.*true',
            r'principle.*is',
            r'rule.*of',
            r'important.*is',
            r'key.*is'
        ]
        
        for pattern in principle_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            wisdom_indicators['principles'].extend(matches)
        
        # Look for contextual considerations
        context_patterns = [
            r'depends.*on',
            r'however',
            r'on the other hand',
            r'it depends',
            r'context.*matter',
            r'circumstances'
        ]
        
        for pattern in context_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            wisdom_indicators['context_considerations'].extend(matches)
        
        # Look for implications
        implication_patterns = [
            r'implications.*are',
            r'leads.*to',
            r'result.*in',
            r'impact.*on',
            r'long.*term'
        ]
        
        for pattern in implication_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            wisdom_indicators['implications'].extend(matches)
        
        # Create wisdom content based on identified patterns
        wisdom_parts = []
        
        if wisdom_indicators['cause_effect']:
            wisdom_parts.append(f"Understanding cause-effect relationships: {', '.join(wisdom_indicators['cause_effect'][:3])}")
        
        if wisdom_indicators['principles']:
            wisdom_parts.append(f"Key principles: {', '.join(wisdom_indicators['principles'][:2])}")
        
        if wisdom_indicators['context_considerations']:
            wisdom_parts.append(f"Contextual considerations: {', '.join(wisdom_indicators['context_considerations'][:2])}")
        
        if wisdom_indicators['implications']:
            wisdom_parts.append(f"Long-term implications: {', '.join(wisdom_indicators['implications'][:2])}")
        
        wisdom_content = '. '.join(wisdom_parts) if wisdom_parts else None
        
        # Create context metadata
        context = {
            'detected_patterns': {k: v for k, v in wisdom_indicators.items() if v},
            'content_length': len(content),
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        return wisdom_content, context
    
    def _calculate_wisdom_confidence(self, knowledge_node: Node) -> float:
        """Calculate confidence in the extracted wisdom"""
        # Start with knowledge confidence
        knowledge_confidence = knowledge_node.metadata.get('confidence', 0.5)
        
        # Boost for knowledge with cross-references
        validation_sources = knowledge_node.metadata.get('validation_sources', [])
        if validation_sources:
            knowledge_confidence = min(1.0, knowledge_confidence + 0.2)
        
        # Boost for knowledge with higher-level synthesis
        if knowledge_node.type == 'synthesized_knowledge':
            knowledge_confidence = min(1.0, knowledge_confidence + 0.15)
        
        return knowledge_confidence
    
    def _determine_applicable_contexts(self, knowledge_node: Node) -> List[str]:
        """Determine contexts where this wisdom applies"""
        content = str(knowledge_node.content).lower()
        
        # Look for domain indicators
        domains = []
        domain_indicators = [
            ('technology', ['technology', 'software', 'ai', 'computer', 'digital', 'algorithm']),
            ('business', ['business', 'company', 'market', 'economy', 'finance', 'strategy']),
            ('science', ['science', 'research', 'study', 'experiment', 'data', 'theory']),
            ('education', ['education', 'learning', 'teaching', 'student', 'academic']),
            ('health', ['health', 'medical', 'disease', 'treatment', 'wellness']),
            ('social', ['social', 'community', 'society', 'people', 'relationship', 'culture'])
        ]
        
        for domain_name, indicators in domain_indicators:
            if any(indicator in content for indicator in indicators):
                domains.append(domain_name)
        
        return domains
    
    def _extract_insights(self, knowledge_node: Node) -> List[str]:
        """Extract specific insights from the knowledge"""
        content = str(knowledge_node.content)
        sentences = re.split(r'[.!?]+', content)
        
        # Look for sentences that seem to contain insights
        insight_sentences = []
        insight_indicators = ['important', 'key', 'critical', 'essential', 'vital', 'crucial']
        
        for sentence in sentences:
            if any(indicator in sentence.lower() for indicator in insight_indicators):
                insight_sentences.append(sentence.strip())
        
        return insight_sentences[:5]  # Return top 5 insights
    
    def _extract_cross_wisdom(self, knowledge_nodes: List[Node]) -> Optional[List[Node]]:
        """Extract wisdom from patterns across multiple knowledge nodes"""
        # Synthesize knowledge nodes to find higher-level patterns
        knowledge_ids = [node.id for node in knowledge_nodes]
        synthesized = self.synthesizer.synthesize_knowledge(knowledge_ids)
        
        if synthesized:
            # Analyze the synthesized knowledge for wisdom
            wisdom_content, context = self._analyze_for_wisdom(synthesized)
            
            if wisdom_content:
                cross_wisdom_node = Node(
                    node_type='cross_wisdom',
                    content=wisdom_content,
                    metadata={
                        'extracted_from_synthesis': synthesized.id,
                        'source_knowledge_nodes': knowledge_ids,
                        'extraction_method': 'cross_analysis',
                        'confidence': self._calculate_wisdom_confidence(synthesized),
                        'applicable_contexts': self._determine_applicable_contexts(synthesized),
                        'derived_insights': self._extract_insights(synthesized)
                    }
                )
                return [cross_wisdom_node]
        
        return []


class WisdomContextualizer:
    """Contextualizes wisdom for specific applications and scenarios"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
        self.connection_mapper = ConnectionMapper(graph_db)
    
    def contextualize_wisdom(self, wisdom_node_id: str, context_requirements: Dict[str, Any]) -> Node:
        """Contextualize wisdom for specific requirements"""
        wisdom_node = self.graph_db.get_node(wisdom_node_id)
        if not wisdom_node or wisdom_node.type not in ['wisdom', 'cross_wisdom']:
            raise ValueError(f"Node {wisdom_node_id} is not a wisdom node")
        
        # Apply context requirements to the wisdom
        contextualized_content = self._apply_context(wisdom_node.content, context_requirements)
        
        # Calculate contextual confidence
        context_confidence = self._calculate_contextual_confidence(wisdom_node, context_requirements)
        
        contextualized_node = Node(
            node_type='contextualized_wisdom',
            content=contextualized_content,
            metadata={
                'original_wisdom_id': wisdom_node_id,
                'context_requirements': context_requirements,
                'contextualization_method': 'requirement_mapping',
                'confidence': context_confidence,
                'applicable_scenario': context_requirements.get('scenario', 'general'),
                'domain': context_requirements.get('domain', 'general'),
                'application_notes': self._generate_application_notes(context_requirements)
            }
        )
        
        return contextualized_node
    
    def _apply_context(self, wisdom_content: str, context_requirements: Dict[str, Any]) -> str:
        """Apply context requirements to wisdom content"""
        # This is a simplified implementation
        # In a full implementation, this would involve more sophisticated context mapping
        
        context_applied_content = wisdom_content
        
        # Add domain-specific considerations if specified
        if 'domain' in context_requirements:
            domain = context_requirements['domain']
            context_applied_content += f" [Applied in domain: {domain}]"
        
        # Add scenario-specific considerations if specified
        if 'scenario' in context_requirements:
            scenario = context_requirements['scenario']
            context_applied_content += f" [Relevant to scenario: {scenario}]"
        
        # Add audience considerations if specified
        if 'audience' in context_requirements:
            audience = context_requirements['audience']
            context_applied_content += f" [Appropriate for audience: {audience}]"
        
        return context_applied_content
    
    def _calculate_contextual_confidence(self, wisdom_node: Node, context_requirements: Dict[str, Any]) -> float:
        """Calculate confidence in the contextualized wisdom"""
        base_confidence = wisdom_node.metadata.get('confidence', 0.5)
        
        # Adjust based on how well the wisdom matches the context requirements
        applicable_contexts = wisdom_node.metadata.get('applicable_contexts', [])
        required_context = context_requirements.get('domain', 'general')
        
        if required_context in applicable_contexts:
            # Good match between required and applicable contexts
            context_confidence = min(1.0, base_confidence + 0.1)
        else:
            # Less confidence if contexts don't match well
            context_confidence = max(0.3, base_confidence - 0.2)
        
        return context_confidence
    
    def _generate_application_notes(self, context_requirements: Dict[str, Any]) -> List[str]:
        """Generate notes about applying the wisdom in the specified context"""
        notes = []
        
        if 'constraints' in context_requirements:
            notes.append(f"Constraints: {context_requirements['constraints']}")
        
        if 'objectives' in context_requirements:
            notes.append(f"Objectives: {context_requirements['objectives']}")
        
        if 'resources' in context_requirements:
            notes.append(f"Available resources: {context_requirements['resources']}")
        
        if 'timeline' in context_requirements:
            notes.append(f"Timeline considerations: {context_requirements['timeline']}")
        
        return notes


class WisdomExtractorSystem:
    """Main system for extracting and contextualizing wisdom"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        self.extractor = WisdomExtractor(graph_db)
        self.contextualizer = WisdomContextualizer(graph_db)
    
    def extract_and_contextualize(self, knowledge_node_ids: List[str], 
                                context_requirements: Dict[str, Any] = None) -> List[str]:
        """Extract wisdom from knowledge and contextualize it"""
        
        # Log the wisdom extraction activity
        if self.observer:
            log_entry = self.observer.log_activity(
                ActivityType.DISTILLATION,  # Using distillation for wisdom as well
                f"Starting wisdom extraction from {len(knowledge_node_ids)} knowledge nodes",
                node_ids=knowledge_node_ids,
                metadata={'knowledge_count': len(knowledge_node_ids), 'has_context': context_requirements is not None}
            )
        
        try:
            # Extract wisdom from knowledge
            wisdom_nodes = self.extractor.extract_wisdom(knowledge_node_ids)
            
            wisdom_node_ids = []
            for wisdom_node in wisdom_nodes:
                node_id = self.graph_db.add_node(wisdom_node)
                wisdom_node_ids.append(node_id)
                
                # Connect to source knowledge nodes
                for knowledge_id in knowledge_node_ids:
                    self.graph_db.add_edge(Edge(
                        source_id=knowledge_id,
                        target_id=node_id,
                        relationship='distills_to'
                    ))
            
            # Contextualize wisdom if context requirements provided
            contextualized_node_ids = []
            if context_requirements and wisdom_node_ids:
                # Contextualize the first wisdom node (or all if needed)
                for wisdom_id in wisdom_node_ids[:1]:  # Just contextualize the first one for efficiency
                    contextualized_node = self.contextualizer.contextualize_wisdom(
                        wisdom_id, context_requirements
                    )
                    contextualized_id = self.graph_db.add_node(contextualized_node)
                    contextualized_node_ids.append(contextualized_id)
                    
                    # Connect to the original wisdom node
                    self.graph_db.add_edge(Edge(
                        source_id=wisdom_id,
                        target_id=contextualized_id,
                        relationship='contextualized_as'
                    ))
            
            # Log successful extraction
            if self.observer:
                self.observer.complete_activity(log_entry, success=True)
                
                # Log each wisdom creation
                for node_id in wisdom_node_ids:
                    wisdom_log = self.observer.log_activity(
                        ActivityType.DISTILLATION,
                        f"Created wisdom node from knowledge distillation",
                        node_ids=[node_id],
                        metadata={'created_from_knowledge': knowledge_node_ids}
                    )
                    self.observer.complete_activity(wisdom_log, success=True)
            
            # Return all created node IDs
            return wisdom_node_ids + contextualized_node_ids
            
        except Exception as e:
            if self.observer:
                self.observer.complete_activity(log_entry, success=False, error_message=str(e))
            raise
    
    def extract_wisdom_by_context(self, context_requirements: Dict[str, Any]) -> List[str]:
        """Extract wisdom specifically relevant to given context requirements"""
        # Find knowledge nodes that might be relevant to the context
        relevant_knowledge_ids = []
        
        # This would involve more sophisticated context matching in a full implementation
        # For now, we'll just get all knowledge nodes
        all_nodes = list(self.graph_db.nodes.values())
        knowledge_nodes = [node for node in all_nodes if node.type in ['knowledge', 'synthesized_knowledge']]
        
        if not knowledge_nodes:
            return []
        
        knowledge_ids = [node.id for node in knowledge_nodes]
        
        # Extract and contextualize wisdom
        return self.extract_and_contextualize(knowledge_ids, context_requirements)


# Example usage
if __name__ == "__main__":
    from graph_db import GraphDB
    from observability import ResearchObserver
    from knowledge_distillation import KnowledgeDistiller
    
    # Create a graph database instance
    graph = GraphDB()
    
    # Create observer
    observer = ResearchObserver(graph)
    
    # Add some sample knowledge nodes (these would typically come from distillation)
    knowledge1 = Node(
        node_type="knowledge",
        content="Artificial intelligence systems often exhibit bias because they learn from historical data that contains human biases. This leads to unfair outcomes in hiring, lending, and criminal justice systems.",
        metadata={"confidence": 0.85, "extracted_from": "research_material_1"}
    )
    knowledge1_id = graph.add_node(knowledge1)
    
    knowledge2 = Node(
        node_type="knowledge", 
        content="Machine learning models require diverse and representative training data to minimize bias. Regular audits and fairness constraints can help detect and mitigate bias in AI systems.",
        metadata={"confidence": 0.80, "extracted_from": "research_material_2"}
    )
    knowledge2_id = graph.add_node(knowledge2)
    
    # Create wisdom extraction system
    wisdom_system = WisdomExtractorSystem(graph, observer)
    
    # Extract wisdom from the knowledge
    context_requirements = {
        "domain": "technology",
        "scenario": "AI development",
        "audience": "AI developers",
        "constraints": "regulatory compliance",
        "objectives": "fair and unbiased AI"
    }
    
    wisdom_ids = wisdom_system.extract_and_contextualize(
        [knowledge1_id, knowledge2_id], 
        context_requirements
    )
    
    print(f"Created {len(wisdom_ids)} wisdom-related nodes")
    
    # Get observability metrics
    metrics = observer.get_metrics()
    print(f"Wisdom extraction activities: {metrics['activity_types'].get('distillation', 0)}")
    
    # Show the created wisdom nodes
    for node_id in wisdom_ids:
        node = graph.get_node(node_id)
        print(f"Wisdom node {node_id} ({node.type}): {node.content[:100]}...")