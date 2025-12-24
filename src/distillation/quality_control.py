"""
Quality validation and human-in-the-loop systems
Implements validation mechanisms and human oversight for research and distillation processes
"""

from typing import Dict, List, Any, Optional, Callable
from enum import Enum
from datetime import datetime
import json
from graph_db import GraphDB, Node, Edge
from observability import ResearchObserver, ActivityType
from verification import SourceVerifier


class ValidationStatus(Enum):
    """Status of validation for a node or process"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    NEEDS_REVIEW = "needs_review"


class QualityCriteria(Enum):
    """Criteria for quality validation"""
    ACCURACY = "accuracy"
    RELEVANCE = "relevance"
    CREDIBILITY = "credibility"
    COHERENCE = "coherence"
    COMPLETENESS = "completeness"


class ValidationRequest:
    """Represents a request for human validation of a node or process"""
    
    def __init__(self, node_id: str, validation_type: str, 
                 criteria: List[QualityCriteria], 
                 reason: str = "Automated quality check"):
        self.id = f"validation_{int(datetime.now().timestamp() * 1000000)}"
        self.node_id = node_id
        self.validation_type = validation_type
        self.criteria = criteria
        self.reason = reason
        self.created_at = datetime.now()
        self.status = ValidationStatus.PENDING
        self.assigned_to = None
        self.completed_at = None
        self.validator_notes = ""
        self.confidence_before_validation = 0.5
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'id': self.id,
            'node_id': self.node_id,
            'validation_type': self.validation_type,
            'criteria': [c.value for c in self.criteria],
            'reason': self.reason,
            'created_at': self.created_at.isoformat(),
            'status': self.status.value,
            'assigned_to': self.assigned_to,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'validator_notes': self.validator_notes,
            'confidence_before_validation': self.confidence_before_validation
        }


class QualityValidator:
    """System for validating the quality of research materials, knowledge, and wisdom"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        self.verifier = SourceVerifier()
        self.validation_requests: List[ValidationRequest] = []
        self.quality_thresholds = {
            QualityCriteria.ACCURACY: 0.7,
            QualityCriteria.RELEVANCE: 0.6,
            QualityCriteria.CREDIBILITY: 0.8,
            QualityCriteria.COHERENCE: 0.7,
            QualityCriteria.COMPLETENESS: 0.6
        }
    
    def validate_node(self, node_id: str, criteria: List[QualityCriteria] = None) -> Dict[str, Any]:
        """Validate a specific node against quality criteria"""
        node = self.graph_db.get_node(node_id)
        if not node:
            raise ValueError(f"Node {node_id} not found")
        
        if not criteria:
            criteria = [QualityCriteria.ACCURACY, QualityCriteria.CREDIBILITY, 
                       QualityCriteria.RELEVANCE]
        
        validation_results = {
            'node_id': node_id,
            'node_type': node.type,
            'criteria_evaluated': {},
            'overall_score': 0.0,
            'needs_human_review': False,
            'recommendation': 'accept'
        }
        
        # Evaluate each criterion
        for criterion in criteria:
            score = self._evaluate_criterion(node, criterion)
            validation_results['criteria_evaluated'][criterion.value] = {
                'score': score,
                'threshold': self.quality_thresholds[criterion],
                'passed': score >= self.quality_thresholds[criterion]
            }
        
        # Calculate overall score
        scores = [result['score'] for result in validation_results['criteria_evaluated'].values()]
        validation_results['overall_score'] = sum(scores) / len(scores) if scores else 0.0
        
        # Determine if human review is needed
        validation_results['needs_human_review'] = self._requires_human_review(
            validation_results, node
        )
        
        # Set recommendation
        if validation_results['overall_score'] < 0.5:
            validation_results['recommendation'] = 'reject'
        elif validation_results['overall_score'] < 0.7:
            validation_results['recommendation'] = 'review'
        else:
            validation_results['recommendation'] = 'accept'
        
        # Log the validation activity
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,  # Using distillation for validation as well
                f"Validated node {node_id} with score {validation_results['overall_score']:.2f}",
                node_ids=[node_id],
                metadata=validation_results
            )
        
        return validation_results
    
    def _evaluate_criterion(self, node: Node, criterion: QualityCriteria) -> float:
        """Evaluate a node against a specific quality criterion"""
        if criterion == QualityCriteria.ACCURACY:
            return self._evaluate_accuracy(node)
        elif criterion == QualityCriteria.CREDIBILITY:
            return self._evaluate_credibility(node)
        elif criterion == QualityCriteria.RELEVANCE:
            return self._evaluate_relevance(node)
        elif criterion == QualityCriteria.COHERENCE:
            return self._evaluate_coherence(node)
        elif criterion == QualityCriteria.COMPLETENESS:
            return self._evaluate_completeness(node)
        else:
            return 0.5  # Default score for unknown criteria
    
    def _evaluate_accuracy(self, node: Node) -> float:
        """Evaluate the accuracy of a node's content"""
        # For research materials, check verification score
        if node.type == 'research_material':
            verification = node.metadata.get('verification', {})
            return verification.get('overall_trust_score', 0.5)
        
        # For knowledge/wisdom, check source reliability
        source_id = node.metadata.get('extracted_from') or node.metadata.get('created_from')
        if source_id:
            source_node = self.graph_db.get_node(source_id)
            if source_node and 'verification' in source_node.metadata:
                return source_node.metadata['verification'].get('overall_trust_score', 0.5)
        
        # For other types, use content analysis
        content = str(node.content)
        # Simple heuristic: longer, more detailed content might be more accurate
        word_count = len(content.split())
        if word_count > 100:
            return 0.7
        elif word_count > 50:
            return 0.6
        else:
            return 0.4
    
    def _evaluate_credibility(self, node: Node) -> float:
        """Evaluate the credibility of a node"""
        # Check source verification
        if 'verification' in node.metadata:
            return node.metadata['verification'].get('overall_trust_score', 0.5)
        
        # Check for citations or references
        content = str(node.content).lower()
        if 'source:' in content or 'reference:' in content or 'according to' in content:
            return 0.7
        
        # Default based on node type
        if node.type in ['research_material', 'knowledge', 'wisdom']:
            return 0.6
        else:
            return 0.4
    
    def _evaluate_relevance(self, node: Node) -> float:
        """Evaluate the relevance of a node"""
        # For now, a simple heuristic based on metadata
        if 'relevance_score' in node.metadata:
            return node.metadata['relevance_score']
        
        # Default based on how recently it was added or used
        # (in a real system, this would involve more sophisticated relevance measures)
        return 0.7
    
    def _evaluate_coherence(self, node: Node) -> float:
        """Evaluate the coherence of a node's content"""
        content = str(node.content)
        
        # Check for logical flow indicators
        coherence_indicators = ['therefore', 'however', 'because', 'consequently', 'meanwhile']
        indicator_count = sum(1 for indicator in coherence_indicators if indicator in content.lower())
        
        # Normalize based on content length
        word_count = len(content.split())
        coherence_ratio = indicator_count / max(1, word_count / 50)  # Per 50 words
        
        # Base score with adjustment for coherence indicators
        base_score = 0.5
        score = base_score + min(0.3, coherence_ratio * 0.2)
        
        return min(1.0, score)
    
    def _evaluate_completeness(self, node: Node) -> float:
        """Evaluate the completeness of a node"""
        content = str(node.content)
        word_count = len(content.split())
        
        # Simple heuristic: longer content is more likely to be complete
        if word_count > 200:
            return 0.9
        elif word_count > 100:
            return 0.8
        elif word_count > 50:
            return 0.7
        elif word_count > 20:
            return 0.6
        else:
            return 0.4
    
    def _requires_human_review(self, validation_results: Dict[str, Any], node: Node) -> bool:
        """Determine if a node requires human review"""
        # Require review if:
        # 1. Overall score is low
        # 2. Any critical criterion failed
        # 3. Node type is knowledge or wisdom (higher stakes)
        # 4. Content contains controversial topics
        
        if validation_results['overall_score'] < 0.6:
            return True
        
        # Check if any critical criteria failed
        for criterion, result in validation_results['criteria_evaluated'].items():
            if result['score'] < 0.5:  # Critical failure
                return True
        
        # Higher-level nodes need more scrutiny
        if node.type in ['knowledge', 'wisdom', 'cross_wisdom']:
            return validation_results['overall_score'] < 0.8
        
        # Check for controversial content
        controversial_terms = ['should', 'must', 'always', 'never', 'all', 'none', 'every']
        content = str(node.content).lower()
        if any(term in content for term in controversial_terms):
            return validation_results['overall_score'] < 0.75
        
        return False
    
    def create_validation_request(self, node_id: str, validation_type: str,
                               criteria: List[QualityCriteria],
                               reason: str = "Automated quality check") -> str:
        """Create a validation request for human review"""
        node = self.graph_db.get_node(node_id)
        if not node:
            raise ValueError(f"Node {node_id} not found")
        
        request = ValidationRequest(node_id, validation_type, criteria, reason)
        
        # Store the confidence before validation
        if 'confidence' in node.metadata:
            request.confidence_before_validation = node.metadata['confidence']
        
        self.validation_requests.append(request)
        
        # Add validation request node to the graph
        validation_node = Node(
            node_type='validation_request',
            content=f"Validation required for node {node_id}",
            metadata=request.to_dict()
        )
        validation_node_id = self.graph_db.add_node(validation_node)
        
        # Connect validation request to the node being validated
        self.graph_db.add_edge(Edge(
            source_id=node_id,
            target_id=validation_node_id,
            relationship='requires_validation'
        ))
        
        return request.id
    
    def approve_node(self, request_id: str, validator_id: str, notes: str = "") -> bool:
        """Approve a node after human review"""
        request = self._find_validation_request(request_id)
        if not request:
            return False
        
        # Update the request
        request.status = ValidationStatus.APPROVED
        request.assigned_to = validator_id
        request.completed_at = datetime.now()
        request.validator_notes = notes
        
        # Update the validated node's metadata
        node = self.graph_db.get_node(request.node_id)
        if node:
            node.metadata['validation_status'] = 'approved'
            node.metadata['last_validated_by'] = validator_id
            node.metadata['last_validation_date'] = request.completed_at.isoformat()
            # Increase confidence after approval
            node.metadata['confidence'] = min(1.0, node.metadata.get('confidence', 0.5) + 0.1)
        
        return True
    
    def reject_node(self, request_id: str, validator_id: str, notes: str = "") -> bool:
        """Reject a node after human review"""
        request = self._find_validation_request(request_id)
        if not request:
            return False
        
        # Update the request
        request.status = ValidationStatus.REJECTED
        request.assigned_to = validator_id
        request.completed_at = datetime.now()
        request.validator_notes = notes
        
        # Update the validated node's metadata
        node = self.graph_db.get_node(request.node_id)
        if node:
            node.metadata['validation_status'] = 'rejected'
            node.metadata['last_validated_by'] = validator_id
            node.metadata['last_validation_date'] = request.completed_at.isoformat()
            # Decrease confidence after rejection
            node.metadata['confidence'] = max(0.0, node.metadata.get('confidence', 0.5) - 0.2)
        
        return True
    
    def _find_validation_request(self, request_id: str) -> Optional[ValidationRequest]:
        """Find a validation request by ID"""
        for request in self.validation_requests:
            if request.id == request_id:
                return request
        return None
    
    def get_pending_validations(self) -> List[ValidationRequest]:
        """Get all pending validation requests"""
        return [req for req in self.validation_requests if req.status == ValidationStatus.PENDING]


class HumanInTheLoopSystem:
    """System for managing human oversight in the research and distillation process"""
    
    def __init__(self, graph_db: GraphDB, validator: QualityValidator):
        self.graph_db = graph_db
        self.validator = validator
        self.review_queue = []
        self.human_validation_threshold = 0.7  # Nodes below this score need human review
    
    def process_human_validation_needed(self) -> List[str]:
        """Process all nodes that need human validation"""
        nodes_to_review = []
        
        # Check all nodes in the graph for validation needs
        for node_id, node in self.graph_db.nodes.items():
            if self._needs_human_validation(node):
                nodes_to_review.append(node_id)
        
        # Create validation requests for these nodes
        validated_node_ids = []
        for node_id in nodes_to_review:
            request_id = self.validator.create_validation_request(
                node_id,
                validation_type="quality_review",
                criteria=[QualityCriteria.ACCURACY, QualityCriteria.CREDIBILITY, QualityCriteria.RELEVANCE],
                reason="Automated quality check flagged for review"
            )
            validated_node_ids.append(node_id)
        
        return validated_node_ids
    
    def _needs_human_validation(self, node: Node) -> bool:
        """Determine if a node needs human validation"""
        # Nodes with low confidence scores need review
        confidence = node.metadata.get('confidence', 0.5)
        if confidence < self.human_validation_threshold:
            return True
        
        # Knowledge and wisdom nodes always need some level of validation
        if node.type in ['knowledge', 'wisdom', 'cross_wisdom']:
            if 'validation_status' not in node.metadata:
                return True  # Never validated
            if node.metadata.get('validation_status') == 'rejected':
                return True  # Previously rejected
        
        # Nodes from unverified sources need review
        verification = node.metadata.get('verification', {})
        if verification.get('overall_trust_score', 1.0) < 0.6:
            return True
        
        return False
    
    def submit_for_human_review(self, node_id: str, reason: str = "Quality check") -> str:
        """Manually submit a node for human review"""
        node = self.graph_db.get_node(node_id)
        if not node:
            raise ValueError(f"Node {node_id} not found")
        
        request_id = self.validator.create_validation_request(
            node_id,
            validation_type="manual_review",
            criteria=[QualityCriteria.ACCURACY, QualityCriteria.CREDIBILITY],
            reason=reason
        )
        
        return request_id
    
    def get_review_dashboard(self) -> Dict[str, Any]:
        """Get a dashboard of items needing human review"""
        pending_validations = self.validator.get_pending_validations()
        
        dashboard = {
            'total_pending': len(pending_validations),
            'by_type': {},
            'by_priority': {},
            'recent_activity': []
        }
        
        # Categorize by node type
        for request in pending_validations:
            node = self.graph_db.get_node(request.node_id)
            if node:
                node_type = node.type
                dashboard['by_type'][node_type] = dashboard['by_type'].get(node_type, 0) + 1
        
        return dashboard


class QualityControlSystem:
    """Main system for quality control and human oversight"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        self.validator = QualityValidator(graph_db, observer)
        self.human_loop = HumanInTheLoopSystem(graph_db, self.validator)
    
    def run_quality_assessment(self, node_ids: List[str] = None) -> Dict[str, Any]:
        """Run quality assessment on specified nodes or all nodes"""
        if node_ids is None:
            node_ids = list(self.graph_db.nodes.keys())
        
        assessment_results = {
            'total_nodes_assessed': 0,
            'nodes_needing_review': 0,
            'nodes_approved': 0,
            'nodes_rejected': 0,
            'average_quality_score': 0.0,
            'detailed_results': []
        }
        
        total_score = 0.0
        all_results = []
        
        for node_id in node_ids:
            # Validate the node
            result = self.validator.validate_node(node_id)
            all_results.append(result)
            
            assessment_results['total_nodes_assessed'] += 1
            total_score += result['overall_score']
            
            if result['needs_human_review']:
                assessment_results['nodes_needing_review'] += 1
                # Create validation request
                self.validator.create_validation_request(
                    node_id,
                    validation_type="automated_review",
                    criteria=[QualityCriteria.ACCURACY, QualityCriteria.CREDIBILITY, QualityCriteria.RELEVANCE],
                    reason="Automated quality assessment flagged for review"
                )
        
        if assessment_results['total_nodes_assessed'] > 0:
            assessment_results['average_quality_score'] = (
                total_score / assessment_results['total_nodes_assessed']
            )
        
        assessment_results['detailed_results'] = all_results
        
        # Process human validation needs
        nodes_for_review = self.human_loop.process_human_validation_needed()
        
        # Log the quality assessment activity
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,
                f"Quality assessment completed for {assessment_results['total_nodes_assessed']} nodes",
                node_ids=node_ids,
                metadata=assessment_results
            )
        
        return assessment_results
    
    def approve_item(self, request_id: str, validator_id: str, notes: str = "") -> bool:
        """Approve an item through the human validation process"""
        return self.validator.approve_node(request_id, validator_id, notes)
    
    def reject_item(self, request_id: str, validator_id: str, notes: str = "") -> bool:
        """Reject an item through the human validation process"""
        return self.validator.reject_node(request_id, validator_id, notes)
    
    def get_quality_dashboard(self) -> Dict[str, Any]:
        """Get a dashboard of quality metrics"""
        dashboard = {
            'graph_stats': {
                'total_nodes': len(self.graph_db.nodes),
                'total_edges': len(self.graph_db.edges)
            },
            'quality_metrics': {},
            'review_queue': self.human_loop.get_review_dashboard()
        }
        
        # Calculate quality metrics
        type_counts = {}
        avg_confidence_by_type = {}
        
        for node in self.graph_db.nodes.values():
            node_type = node.type
            type_counts[node_type] = type_counts.get(node_type, 0) + 1
            
            confidence = node.metadata.get('confidence', 0.5)
            if node_type not in avg_confidence_by_type:
                avg_confidence_by_type[node_type] = []
            avg_confidence_by_type[node_type].append(confidence)
        
        dashboard['quality_metrics']['type_counts'] = type_counts
        dashboard['quality_metrics']['avg_confidence_by_type'] = {}
        
        for node_type, confidences in avg_confidence_by_type.items():
            avg_conf = sum(confidences) / len(confidences)
            dashboard['quality_metrics']['avg_confidence_by_type'][node_type] = avg_conf
        
        return dashboard


# Example usage
if __name__ == "__main__":
    from graph_db import GraphDB
    from observability import ResearchObserver
    
    # Create a graph database instance
    graph = GraphDB()
    
    # Create observer
    observer = ResearchObserver(graph)
    
    # Add some sample nodes
    research_node = Node(
        node_type="research_material",
        content="Artificial intelligence is a wonderful field with many applications.",
        metadata={
            "url": "https://example.com/ai", 
            "title": "AI Introduction",
            "verification": {"overall_trust_score": 0.8},
            "confidence": 0.7
        }
    )
    research_node_id = graph.add_node(research_node)
    
    knowledge_node = Node(
        node_type="knowledge",
        content="Machine learning algorithms can learn patterns from data.",
        metadata={"confidence": 0.65, "extracted_from": research_node_id}
    )
    knowledge_node_id = graph.add_node(knowledge_node)
    
    # Create quality control system
    quality_system = QualityControlSystem(graph, observer)
    
    # Run quality assessment
    assessment = quality_system.run_quality_assessment()
    print(f"Quality assessment completed for {assessment['total_nodes_assessed']} nodes")
    print(f"Average quality score: {assessment['average_quality_score']:.2f}")
    print(f"Nodes needing review: {assessment['nodes_needing_review']}")
    
    # Get quality dashboard
    dashboard = quality_system.get_quality_dashboard()
    print(f"Quality dashboard: {dashboard['quality_metrics']}")
    
    # Submit a node for human review
    review_request_id = quality_system.human_loop.submit_for_human_review(
        knowledge_node_id, 
        "Manual review requested"
    )
    print(f"Submitted for review: {review_request_id}")
    
    # Approve the review
    quality_system.approve_item(review_request_id, "human_reviewer_1", "Content looks good")
    print("Item approved by human reviewer")