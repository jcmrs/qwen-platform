"""
Provenance tracking system
Implements tracking of all transformations and their origins in the research and distillation process
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
from enum import Enum
from graph_db import GraphDB, Node, Edge
from observability import ResearchObserver, ActivityType


class ProvenanceEventType(Enum):
    """Types of provenance events"""
    SOURCE_INTEGRATION = "source_integration"
    DISCOVERY = "discovery"
    VERIFICATION = "verification"
    CONNECTION = "connection"
    KNOWLEDGE_EXTRACTION = "knowledge_extraction"
    WISDOM_EXTRACTION = "wisdom_extraction"
    TRANSFORMATION = "transformation"
    VALIDATION = "validation"
    HUMAN_REVIEW = "human_review"


class ProvenanceRecord:
    """Record of a transformation or event with full provenance tracking"""
    
    def __init__(self, event_type: ProvenanceEventType, 
                 description: str,
                 input_node_ids: List[str],
                 output_node_ids: List[str],
                 transformer: str = "system"):
        self.id = f"provenance_{int(datetime.now().timestamp() * 1000000)}"
        self.event_type = event_type
        self.description = description
        self.input_node_ids = input_node_ids
        self.output_node_ids = output_node_ids
        self.transformer = transformer  # Who/what performed the transformation
        self.timestamp = datetime.now()
        self.parameters = {}  # Parameters used in the transformation
        self.confidence = 1.0  # Confidence in the transformation
        self.metadata = {}  # Additional metadata about the transformation
    
    def set_parameters(self, params: Dict[str, Any]):
        """Set parameters used in the transformation"""
        self.parameters = params
    
    def set_confidence(self, confidence: float):
        """Set confidence in the transformation"""
        self.confidence = confidence
    
    def set_metadata(self, metadata: Dict[str, Any]):
        """Set additional metadata"""
        self.metadata = metadata
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'id': self.id,
            'event_type': self.event_type.value,
            'description': self.description,
            'input_node_ids': self.input_node_ids,
            'output_node_ids': self.output_node_ids,
            'transformer': self.transformer,
            'timestamp': self.timestamp.isoformat(),
            'parameters': self.parameters,
            'confidence': self.confidence,
            'metadata': self.metadata
        }


class ProvenanceTracker:
    """System for tracking provenance of all transformations in the graph"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        self.provenance_records: List[ProvenanceRecord] = []
    
    def record_transformation(self, event_type: ProvenanceEventType,
                           description: str,
                           input_node_ids: List[str],
                           output_node_ids: List[str],
                           transformer: str = "system",
                           parameters: Dict[str, Any] = None,
                           confidence: float = 1.0,
                           metadata: Dict[str, Any] = None) -> str:
        """Record a transformation with full provenance"""
        record = ProvenanceRecord(
            event_type=event_type,
            description=description,
            input_node_ids=input_node_ids,
            output_node_ids=output_node_ids,
            transformer=transformer
        )
        
        if parameters:
            record.set_parameters(parameters)
        record.set_confidence(confidence)
        if metadata:
            record.set_metadata(metadata)
        
        self.provenance_records.append(record)
        
        # Create a provenance node in the graph
        provenance_node = Node(
            node_type='provenance_record',
            content=description,
            metadata=record.to_dict()
        )
        provenance_node_id = self.graph_db.add_node(provenance_node)
        
        # Connect the provenance record to input and output nodes
        for input_id in input_node_ids:
            self.graph_db.add_edge(Edge(
                source_id=provenance_node_id,
                target_id=input_id,
                relationship='has_input'
            ))
        
        for output_id in output_node_ids:
            self.graph_db.add_edge(Edge(
                source_id=provenance_node_id,
                target_id=output_id,
                relationship='has_output'
            ))
        
        # Log the provenance tracking activity
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,  # Using distillation for provenance as well
                f"Recorded provenance for transformation: {description}",
                node_ids=input_node_ids + output_node_ids,
                metadata=record.to_dict()
            )
        
        return record.id
    
    def get_provenance_chain(self, node_id: str) -> List[ProvenanceRecord]:
        """Get the full provenance chain for a node"""
        chain = []
        
        # Find all provenance records that produced this node
        for record in self.provenance_records:
            if node_id in record.output_node_ids:
                chain.append(record)
                # Recursively get provenance for input nodes
                for input_id in record.input_node_ids:
                    chain.extend(self.get_provenance_chain(input_id))
        
        return chain
    
    def get_transformation_path(self, start_node_id: str, end_node_id: str) -> List[ProvenanceRecord]:
        """Get the transformation path between two nodes"""
        path = []
        
        # This would implement a path-finding algorithm through the provenance records
        # For now, we'll return a simple path if directly connected
        for record in self.provenance_records:
            if start_node_id in record.input_node_ids and end_node_id in record.output_node_ids:
                path.append(record)
        
        return path
    
    def validate_provenance(self, node_id: str) -> Dict[str, Any]:
        """Validate the provenance of a node"""
        node = self.graph_db.get_node(node_id)
        if not node:
            return {'valid': False, 'reason': 'Node not found', 'issues': []}
        
        issues = []
        chain = self.get_provenance_chain(node_id)
        
        # Check if all input nodes exist
        for record in chain:
            for input_id in record.input_node_ids:
                if input_id not in self.graph_db.nodes:
                    issues.append(f"Missing input node: {input_id}")
        
        # Check if provenance is complete
        has_provenance = len(chain) > 0
        
        validation_result = {
            'valid': len(issues) == 0,
            'has_provenance': has_provenance,
            'provenance_depth': len(chain),
            'issues': issues,
            'confidence': self._calculate_provenance_confidence(chain)
        }
        
        return validation_result
    
    def _calculate_provenance_confidence(self, chain: List[ProvenanceRecord]) -> float:
        """Calculate overall confidence based on the provenance chain"""
        if not chain:
            return 0.0
        
        total_confidence = sum(record.confidence for record in chain)
        return total_confidence / len(chain)
    
    def export_provenance_report(self, node_id: str) -> Dict[str, Any]:
        """Export a full provenance report for a node"""
        node = self.graph_db.get_node(node_id)
        if not node:
            return {'error': 'Node not found'}
        
        chain = self.get_provenance_chain(node_id)
        
        report = {
            'target_node': {
                'id': node_id,
                'type': node.type,
                'content_preview': str(node.content)[:100]
            },
            'provenance_chain': [record.to_dict() for record in chain],
            'validation': self.validate_provenance(node_id),
            'created_at': datetime.now().isoformat()
        }
        
        return report


class ProvenanceAwareGraphDB(GraphDB):
    """Graph database with built-in provenance tracking"""
    
    def __init__(self):
        super().__init__()
        self.provenance_tracker = None
    
    def set_provenance_tracker(self, tracker: ProvenanceTracker):
        """Set the provenance tracker for this graph"""
        self.provenance_tracker = tracker
    
    def add_node_with_provenance(self, node: Node, source_node_ids: List[str],
                                transformation_description: str,
                                transformer: str = "system",
                                parameters: Dict[str, Any] = None) -> str:
        """Add a node with provenance tracking"""
        node_id = self.add_node(node)
        
        if self.provenance_tracker:
            self.provenance_tracker.record_transformation(
                event_type=ProvenanceEventType.TRANSFORMATION,
                description=transformation_description,
                input_node_ids=source_node_ids,
                output_node_ids=[node_id],
                transformer=transformer,
                parameters=parameters,
                confidence=node.metadata.get('confidence', 1.0)
            )
        
        return node_id
    
    def add_edge_with_provenance(self, edge: Edge,
                                reason: str = "direct_connection",
                                transformer: str = "system") -> bool:
        """Add an edge with provenance tracking"""
        success = self.add_edge(edge)
        
        if success and self.provenance_tracker:
            self.provenance_tracker.record_transformation(
                event_type=ProvenanceEventType.CONNECTION,
                description=reason,
                input_node_ids=[edge.source_id],
                output_node_ids=[edge.target_id],
                transformer=transformer,
                metadata={'relationship': edge.relationship}
            )
        
        return success


class ProvenanceManager:
    """Main manager for provenance tracking across the system"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        self.tracker = ProvenanceTracker(graph_db, observer)
        
        # If the graph_db is ProvenanceAwareGraphDB, connect the tracker
        if hasattr(graph_db, 'set_provenance_tracker'):
            graph_db.set_provenance_tracker(self.tracker)
    
    def track_source_integration(self, source_node_id: str, 
                               original_source: str,
                               metadata: Dict[str, Any] = None) -> str:
        """Track the integration of a source"""
        return self.tracker.record_transformation(
            event_type=ProvenanceEventType.SOURCE_INTEGRATION,
            description=f"Integrated source: {original_source}",
            input_node_ids=[],
            output_node_ids=[source_node_id],
            transformer="source_integrator",
            metadata=metadata or {}
        )
    
    def track_knowledge_extraction(self, source_node_ids: List[str],
                                  knowledge_node_id: str,
                                  extraction_method: str,
                                  parameters: Dict[str, Any] = None) -> str:
        """Track the extraction of knowledge from sources"""
        return self.tracker.record_transformation(
            event_type=ProvenanceEventType.KNOWLEDGE_EXTRACTION,
            description=f"Extracted knowledge using {extraction_method}",
            input_node_ids=source_node_ids,
            output_node_ids=[knowledge_node_id],
            transformer="knowledge_extractor",
            parameters=parameters or {},
            confidence=0.8  # Default confidence for knowledge extraction
        )
    
    def track_wisdom_extraction(self, knowledge_node_ids: List[str],
                               wisdom_node_id: str,
                               extraction_method: str,
                               parameters: Dict[str, Any] = None) -> str:
        """Track the extraction of wisdom from knowledge"""
        return self.tracker.record_transformation(
            event_type=ProvenanceEventType.WISDOM_EXTRACTION,
            description=f"Extracted wisdom using {extraction_method}",
            input_node_ids=knowledge_node_ids,
            output_node_ids=[wisdom_node_id],
            transformer="wisdom_extractor",
            parameters=parameters or {},
            confidence=0.7  # Default confidence for wisdom extraction
        )
    
    def track_validation(self, node_id: str, 
                        validation_result: Dict[str, Any],
                        validator: str = "system") -> str:
        """Track the validation of a node"""
        return self.tracker.record_transformation(
            event_type=ProvenanceEventType.VALIDATION,
            description=f"Validated node with score {validation_result.get('overall_score', 0):.2f}",
            input_node_ids=[node_id],
            output_node_ids=[node_id],  # Same node, but with updated metadata
            transformer=validator,
            metadata=validation_result
        )
    
    def get_node_lineage(self, node_id: str) -> Dict[str, Any]:
        """Get the complete lineage of a node"""
        node = self.graph_db.get_node(node_id)
        if not node:
            return {'error': 'Node not found'}
        
        # Get the provenance chain
        chain = self.tracker.get_provenance_chain(node_id)
        
        # Build lineage tree
        lineage = {
            'node_id': node_id,
            'node_type': node.type,
            'content_preview': str(node.content)[:100],
            'depth': 0,
            'ancestors': [],
            'provenance_records': [record.to_dict() for record in chain]
        }
        
        # Add ancestor information
        for record in chain:
            for input_id in record.input_node_ids:
                ancestor_node = self.graph_db.get_node(input_id)
                if ancestor_node:
                    lineage['ancestors'].append({
                        'id': input_id,
                        'type': ancestor_node.type,
                        'content_preview': str(ancestor_node.content)[:50],
                        'event_type': record.event_type.value,
                        'description': record.description
                    })
        
        return lineage
    
    def validate_node_provenance(self, node_id: str) -> Dict[str, Any]:
        """Validate the provenance of a specific node"""
        return self.tracker.validate_provenance(node_id)
    
    def export_full_provenance_report(self) -> Dict[str, Any]:
        """Export a full provenance report for the entire graph"""
        report = {
            'graph_summary': {
                'total_nodes': len(self.graph_db.nodes),
                'total_edges': len(self.graph_db.edges),
                'total_provenance_records': len(self.tracker.provenance_records)
            },
            'provenance_records': [record.to_dict() for record in self.tracker.provenance_records],
            'validation_summary': {},
            'exported_at': datetime.now().isoformat()
        }
        
        # Add validation summary
        valid_count = 0
        invalid_count = 0
        
        for node_id in self.graph_db.nodes.keys():
            validation = self.validate_node_provenance(node_id)
            if validation['valid']:
                valid_count += 1
            else:
                invalid_count += 1
        
        report['validation_summary'] = {
            'total_nodes_checked': len(self.graph_db.nodes),
            'valid_nodes': valid_count,
            'invalid_nodes': invalid_count,
            'provenance_coverage': valid_count / len(self.graph_db.nodes) if self.graph_db.nodes else 0
        }
        
        return report


# Example usage
if __name__ == "__main__":
    from graph_db import GraphDB
    from observability import ResearchObserver
    from knowledge_distillation import KnowledgeDistiller
    from wisdom_extraction import WisdomExtractorSystem
    
    # Create a graph database instance
    graph = ProvenanceAwareGraphDB()
    
    # Create observer
    observer = ResearchObserver(graph)
    
    # Create provenance manager
    provenance_manager = ProvenanceManager(graph, observer)
    
    # Add a source node
    source_node = Node(
        node_type="research_material",
        content="Artificial intelligence is a branch of computer science that aims to create intelligent machines.",
        metadata={"url": "https://example.com/ai", "title": "AI Introduction"}
    )
    source_node_id = graph.add_node(source_node)
    
    # Track the source integration
    provenance_manager.track_source_integration(
        source_node_id, 
        "https://example.com/ai",
        {"verification_score": 0.85}
    )
    
    # Create a knowledge node
    knowledge_node = Node(
        node_type="knowledge",
        content="AI systems can perform tasks that normally require human intelligence.",
        metadata={"confidence": 0.8, "extracted_from": source_node_id}
    )
    knowledge_node_id = graph.add_node(knowledge_node)
    
    # Track knowledge extraction
    provenance_manager.track_knowledge_extraction(
        [source_node_id],
        knowledge_node_id,
        "entity_extraction",
        {"method": "pattern_matching", "confidence": 0.8}
    )
    
    # Create a wisdom node
    wisdom_node = Node(
        node_type="wisdom",
        content="The development of AI requires careful consideration of ethical implications.",
        metadata={"confidence": 0.75, "extracted_from": knowledge_node_id}
    )
    wisdom_node_id = graph.add_node(wisdom_node)
    
    # Track wisdom extraction
    provenance_manager.track_wisdom_extraction(
        [knowledge_node_id],
        wisdom_node_id,
        "pattern_analysis",
        {"method": "thematic_analysis", "confidence": 0.75}
    )
    
    # Validate the provenance of the wisdom node
    validation = provenance_manager.validate_node_provenance(wisdom_node_id)
    print(f"Wisdom node provenance validation: {validation}")
    
    # Get the lineage of the wisdom node
    lineage = provenance_manager.get_node_lineage(wisdom_node_id)
    print(f"Wisdom node lineage: {len(lineage['ancestors'])} ancestors found")
    
    # Export full provenance report
    full_report = provenance_manager.export_full_provenance_report()
    print(f"Full provenance report: {full_report['validation_summary']}")
    
    # Show provenance records
    print(f"Total provenance records: {len(full_report['provenance_records'])}")