"""
Learning mechanisms for system improvement
Implements learning from system usage, feedback, and outcomes to improve performance
"""

from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
import json
import math
from enum import Enum
from graph_db import GraphDB, Node, Edge
from observability import ResearchObserver, ActivityType
from quality_control import QualityControlSystem
from connection_suggestions import ConnectionSuggestionEngine
from unified_discovery import UnifiedDiscoverySystem


class LearningEventType(Enum):
    """Types of learning events that can occur in the system"""
    SUGGESTION_ACCEPTED = "suggestion_accepted"
    SUGGESTION_REJECTED = "suggestion_rejected"
    DISCOVERY_SUCCESS = "discovery_success"
    DISCOVERY_FAILURE = "discovery_failure"
    VALIDATION_OUTCOME = "validation_outcome"
    SEARCH_EFFECTIVENESS = "search_effectiveness"
    USER_FEEDBACK = "user_feedback"
    WORKFLOW_OUTCOME = "workflow_outcome"


class LearningRecord:
    """A record of a learning event in the system"""
    
    def __init__(self, event_type: LearningEventType, 
                 component: str,
                 action: str,
                 outcome: str,
                 metadata: Dict[str, Any] = None,
                 timestamp: datetime = None):
        self.id = f"learning_{int((timestamp or datetime.now()).timestamp() * 1000000)}"
        self.event_type = event_type
        self.component = component
        self.action = action
        self.outcome = outcome
        self.metadata = metadata or {}
        self.timestamp = timestamp or datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'id': self.id,
            'event_type': self.event_type.value,
            'component': self.component,
            'action': self.action,
            'outcome': self.outcome,
            'metadata': self.metadata,
            'timestamp': self.timestamp.isoformat()
        }


class LearningMemory:
    """Memory system for storing and retrieving learning experiences"""
    
    def __init__(self):
        self.learning_records: List[LearningRecord] = []
        self.performance_metrics = {}
        self.adaptation_rules = {}
    
    def store_learning(self, record: LearningRecord):
        """Store a learning record"""
        self.learning_records.append(record)
    
    def get_learning_by_type(self, event_type: LearningEventType) -> List[LearningRecord]:
        """Get learning records of a specific type"""
        return [record for record in self.learning_records if record.event_type == event_type]
    
    def get_learning_by_component(self, component: str) -> List[LearningRecord]:
        """Get learning records for a specific component"""
        return [record for record in self.learning_records if record.component == component]
    
    def calculate_success_rate(self, event_type: LearningEventType = None) -> float:
        """Calculate the overall success rate of learning events"""
        if not self.learning_records:
            return 0.0
        
        relevant_records = self.learning_records
        if event_type:
            relevant_records = [r for r in self.learning_records if r.event_type == event_type]
        
        if not relevant_records:
            return 0.0
        
        successful = sum(1 for r in relevant_records if r.outcome == 'success')
        return successful / len(relevant_records)
    
    def get_trend(self, event_type: LearningEventType, days: int = 7) -> float:
        """Calculate the trend of success rate over the last N days"""
        from datetime import timedelta
        
        cutoff_time = datetime.now() - timedelta(days=days)
        recent_records = [r for r in self.get_learning_by_type(event_type) 
                         if r.timestamp >= cutoff_time]
        
        if not recent_records:
            return 0.0
        
        recent_successful = sum(1 for r in recent_records if r.outcome == 'success')
        recent_rate = recent_successful / len(recent_records)
        
        # Calculate overall rate for comparison
        all_records = self.get_learning_by_type(event_type)
        all_successful = sum(1 for r in all_records if r.outcome == 'success')
        overall_rate = all_successful / len(all_records) if all_records else 0.0
        
        return recent_rate - overall_rate  # Positive means improving


class AdaptiveLearningSystem:
    """Main system for learning from system usage and improving performance"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        self.learning_memory = LearningMemory()
        
        # Components that can be adapted
        self.quality_control = None
        self.connection_suggestions = None
        self.discovery_system = None
        self.search_system = None
        
        # Learning parameters
        self.learning_rate = 0.1
        self.adaptation_threshold = 0.1  # Minimum change to trigger adaptation
    
    def register_component(self, component_name: str, component: Any):
        """Register a component that can be adapted based on learning"""
        if component_name == 'quality_control':
            self.quality_control = component
        elif component_name == 'connection_suggestions':
            self.connection_suggestions = component
        elif component_name == 'discovery_system':
            self.discovery_system = component
        elif component_name == 'search_system':
            self.search_system = component
    
    def record_learning_event(self, event_type: LearningEventType,
                           component: str,
                           action: str,
                           outcome: str,
                           metadata: Dict[str, Any] = None):
        """Record a learning event"""
        record = LearningRecord(
            event_type=event_type,
            component=component,
            action=action,
            outcome=outcome,
            metadata=metadata
        )
        
        self.learning_memory.store_learning(record)
        
        # Log the learning event
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,
                f"Learning event: {event_type.value} in {component}",
                metadata=record.to_dict()
            )
    
    def learn_from_suggestion_outcomes(self):
        """Learn from connection suggestion outcomes"""
        if not self.connection_suggestions:
            return
        
        accepted_suggestions = self.learning_memory.get_learning_by_type(
            LearningEventType.SUGGESTION_ACCEPTED
        )
        rejected_suggestions = self.learning_memory.get_learning_by_type(
            LearningEventType.SUGGESTION_REJECTED
        )
        
        # Calculate acceptance rate
        total_suggestions = len(accepted_suggestions) + len(rejected_suggestions)
        if total_suggestions == 0:
            return
        
        acceptance_rate = len(accepted_suggestions) / total_suggestions
        
        # Adjust scoring algorithm based on acceptance rate
        if acceptance_rate < 0.5:  # Too many rejections, be more conservative
            # In a real system, this would adjust the scoring parameters
            print(f"Low acceptance rate ({acceptance_rate:.2f}), adjusting scoring...")
        elif acceptance_rate > 0.9:  # Too many acceptances, could be more aggressive
            print(f"High acceptance rate ({acceptance_rate:.2f}), could suggest more connections...")
    
    def learn_from_discovery_outcomes(self):
        """Learn from discovery process outcomes"""
        if not self.discovery_system:
            return
        
        discovery_successes = self.learning_memory.get_learning_by_type(
            LearningEventType.DISCOVERY_SUCCESS
        )
        discovery_failures = self.learning_memory.get_learning_by_type(
            LearningEventType.DISCOVERY_FAILURE
        )
        
        # Calculate success rate
        total_discoveries = len(discovery_successes) + len(discovery_failures)
        if total_discoveries == 0:
            return
        
        success_rate = len(discovery_successes) / total_discoveries
        
        # Adjust discovery parameters based on success rate
        if success_rate < 0.3:  # Low success rate
            # In a real system, this would adjust discovery parameters
            print(f"Low discovery success rate ({success_rate:.2f}), adjusting parameters...")
        else:
            print(f"Discovery success rate: {success_rate:.2f}")
    
    def learn_from_validation_outcomes(self):
        """Learn from validation process outcomes"""
        if not self.quality_control:
            return
        
        validation_outcomes = self.learning_memory.get_learning_by_type(
            LearningEventType.VALIDATION_OUTCOME
        )
        
        # Analyze validation outcomes to improve quality criteria
        approved_count = sum(1 for r in validation_outcomes if r.metadata.get('result') == 'approve')
        rejected_count = sum(1 for r in validation_outcomes if r.metadata.get('result') == 'reject')
        total_validations = len(validation_outcomes)
        
        if total_validations > 0:
            approval_rate = approved_count / total_validations
            print(f"Validation approval rate: {approval_rate:.2f}")
            
            # Adjust quality thresholds based on approval rate
            if approval_rate > 0.9:  # Too many approvals, maybe be stricter
                print("High approval rate, considering stricter validation criteria...")
            elif approval_rate < 0.3:  # Too many rejections, maybe be more lenient
                print("Low approval rate, considering more lenient validation criteria...")
    
    def adapt_suggestion_scoring(self):
        """Adapt the connection suggestion scoring based on historical outcomes"""
        if not self.connection_suggestions:
            return
        
        # Get suggestion outcomes
        accepted_suggestions = self.learning_memory.get_learning_by_type(
            LearningEventType.SUGGESTION_ACCEPTED
        )
        rejected_suggestions = self.learning_memory.get_learning_by_type(
            LearningEventType.SUGGESTION_REJECTED
        )
        
        # Analyze patterns in accepted vs rejected suggestions
        accepted_scores = [r.metadata.get('score', 0.5) for r in accepted_suggestions]
        rejected_scores = [r.metadata.get('score', 0.5) for r in rejected_suggestions]
        
        if accepted_scores and rejected_scores:
            avg_accepted_score = sum(accepted_scores) / len(accepted_scores)
            avg_rejected_score = sum(rejected_scores) / len(rejected_scores)
            
            # Adjust the threshold based on the gap between accepted and rejected scores
            current_threshold = getattr(self.connection_suggestions, 'threshold', 0.6)
            optimal_threshold = (avg_rejected_score + avg_accepted_score) / 2
            
            # Only adapt if the change is significant
            if abs(current_threshold - optimal_threshold) > self.adaptation_threshold:
                print(f"Adapting suggestion threshold from {current_threshold:.2f} to {optimal_threshold:.2f}")
                # In a real system, this would update the actual threshold
    
    def run_learning_cycle(self):
        """Run a complete learning cycle"""
        print("Running learning cycle...")
        
        # Learn from different types of outcomes
        self.learn_from_suggestion_outcomes()
        self.learn_from_discovery_outcomes()
        self.learn_from_validation_outcomes()
        
        # Adapt systems based on learning
        self.adapt_suggestion_scoring()
        
        # Log the learning cycle
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,
                "Completed learning cycle",
                metadata={
                    'learning_records_processed': len(self.learning_memory.learning_records),
                    'learning_cycle_timestamp': datetime.now().isoformat()
                }
            )
    
    def get_learning_insights(self) -> Dict[str, Any]:
        """Get insights from the learning system"""
        return {
            'total_learning_events': len(self.learning_memory.learning_records),
            'success_rates': {
                'suggestions': self.learning_memory.calculate_success_rate(LearningEventType.SUGGESTION_ACCEPTED),
                'discoveries': self.learning_memory.calculate_success_rate(LearningEventType.DISCOVERY_SUCCESS),
                'validations': self.learning_memory.calculate_success_rate(LearningEventType.VALIDATION_OUTCOME)
            },
            'trends': {
                'suggestions_7d': self.learning_memory.get_trend(LearningEventType.SUGGESTION_ACCEPTED, 7),
                'discoveries_7d': self.learning_memory.get_trend(LearningEventType.DISCOVERY_SUCCESS, 7)
            },
            'components_registered': [
                name for name, comp in [
                    ('quality_control', self.quality_control),
                    ('connection_suggestions', self.connection_suggestions),
                    ('discovery_system', self.discovery_system),
                    ('search_system', self.search_system)
                ] if comp is not None
            ]
        }


class FeedbackLearningSystem:
    """System for learning from user feedback and system outcomes"""
    
    def __init__(self, learning_system: AdaptiveLearningSystem):
        self.learning_system = learning_system
        self.feedback_weights = {
            'suggestion_acceptance': 1.0,
            'suggestion_rejection': 1.0,
            'search_relevance': 0.8,
            'validation_outcome': 1.2
        }
    
    def process_user_feedback(self, feedback_type: str, 
                           target_id: str,
                           rating: float,  # 0.0 to 1.0
                           metadata: Dict[str, Any] = None):
        """Process user feedback and convert to learning event"""
        # Determine the outcome based on rating
        outcome = 'success' if rating >= 0.7 else 'failure'
        
        # Determine the learning event type based on feedback type
        if feedback_type == 'suggestion':
            event_type = LearningEventType.SUGGESTION_ACCEPTED if rating >= 0.7 else LearningEventType.SUGGESTION_REJECTED
        elif feedback_type == 'search_result':
            event_type = LearningEventType.SEARCH_EFFECTIVENESS
        elif feedback_type == 'validation':
            event_type = LearningEventType.VALIDATION_OUTCOME
        else:
            event_type = LearningEventType.USER_FEEDBACK
        
        # Record the learning event
        self.learning_system.record_learning_event(
            event_type=event_type,
            component='user_feedback',
            action=f'rated_{feedback_type}',
            outcome=outcome,
            metadata={
                'target_id': target_id,
                'rating': rating,
                'original_metadata': metadata or {}
            }
        )
    
    def process_workflow_outcome(self, workflow_id: str, 
                               success: bool,
                               metrics: Dict[str, Any] = None):
        """Process the outcome of a workflow"""
        outcome = 'success' if success else 'failure'
        
        self.learning_system.record_learning_event(
            event_type=LearningEventType.WORKFLOW_OUTCOME,
            component='workflow_system',
            action='execute_workflow',
            outcome=outcome,
            metadata={
                'workflow_id': workflow_id,
                'metrics': metrics or {}
            }
        )
    
    def analyze_feedback_patterns(self) -> Dict[str, Any]:
        """Analyze patterns in user feedback"""
        feedback_records = self.learning_system.learning_memory.get_learning_by_type(
            LearningEventType.USER_FEEDBACK
        )
        
        # Analyze rating distributions
        ratings = [r.metadata.get('rating', 0.5) for r in feedback_records]
        
        if not ratings:
            return {'message': 'No feedback records available'}
        
        avg_rating = sum(ratings) / len(ratings)
        rating_std_dev = math.sqrt(sum((x - avg_rating) ** 2 for x in ratings) / len(ratings))
        
        return {
            'average_rating': avg_rating,
            'rating_std_dev': rating_std_dev,
            'total_feedback': len(ratings),
            'positive_feedback': sum(1 for r in ratings if r >= 0.7),
            'negative_feedback': sum(1 for r in ratings if r < 0.3)
        }


class PerformanceOptimizer:
    """System for optimizing performance based on learning"""
    
    def __init__(self, learning_system: AdaptiveLearningSystem):
        self.learning_system = learning_system
        self.optimization_rules = {}
    
    def optimize_connection_suggestions(self):
        """Optimize connection suggestion parameters based on learning"""
        if not self.learning_system.connection_suggestions:
            return
        
        # Get historical data about suggestion effectiveness
        accepted = self.learning_system.learning_memory.get_learning_by_type(
            LearningEventType.SUGGESTION_ACCEPTED
        )
        rejected = self.learning_system.learning_memory.get_learning_by_type(
            LearningEventType.SUGGESTION_REJECTED
        )
        
        total_suggestions = len(accepted) + len(rejected)
        if total_suggestions == 0:
            return
        
        acceptance_rate = len(accepted) / total_suggestions
        
        # Adjust parameters based on acceptance rate
        if acceptance_rate < 0.4:
            # Too low acceptance rate - be more selective
            print("Adjusting suggestion algorithm for higher quality, lower quantity")
        elif acceptance_rate > 0.8:
            # High acceptance rate - could be more aggressive
            print("Adjusting suggestion algorithm to be more comprehensive")
    
    def optimize_discovery_parameters(self):
        """Optimize discovery parameters based on learning"""
        if not self.learning_system.discovery_system:
            return
        
        # Analyze discovery success patterns
        successes = self.learning_system.learning_memory.get_learning_by_type(
            LearningEventType.DISCOVERY_SUCCESS
        )
        failures = self.learning_system.learning_memory.get_learning_by_type(
            LearningEventType.DISCOVERY_FAILURE
        )
        
        total_discoveries = len(successes) + len(failures)
        if total_discoveries == 0:
            return
        
        success_rate = len(successes) / total_discoveries
        
        # Adjust discovery depth and breadth based on success rate
        if success_rate < 0.2:
            print("Low discovery success rate, reducing depth and increasing quality filtering")
        elif success_rate > 0.8:
            print("High discovery success rate, could increase exploration depth")


class LearningBasedImprovementSystem:
    """Main system for learning-based improvements"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        
        # Initialize the learning system
        self.learning_system = AdaptiveLearningSystem(graph_db, observer)
        self.feedback_system = FeedbackLearningSystem(self.learning_system)
        self.optimizer = PerformanceOptimizer(self.learning_system)
        
        # Learning schedule
        self.last_learning_cycle = None
        self.learning_interval = 3600  # Run learning cycle every hour (in seconds)
    
    def register_component_for_learning(self, component_name: str, component: Any):
        """Register a component for learning-based adaptation"""
        self.learning_system.register_component(component_name, component)
    
    def should_run_learning_cycle(self) -> bool:
        """Determine if a learning cycle should be run now"""
        if not self.last_learning_cycle:
            return True
        
        import time
        current_time = datetime.now()
        time_since_last = (current_time - self.last_learning_cycle).total_seconds()
        
        return time_since_last >= self.learning_interval
    
    def run_adaptive_cycle(self):
        """Run a complete adaptive learning and optimization cycle"""
        if not self.should_run_learning_cycle():
            return
        
        print("Starting adaptive learning cycle...")
        
        # Run the learning cycle
        self.learning_system.run_learning_cycle()
        
        # Run optimization
        self.optimizer.optimize_connection_suggestions()
        self.optimizer.optimize_discovery_parameters()
        
        # Update the last run time
        self.last_learning_cycle = datetime.now()
        
        # Log the adaptive cycle
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,
                "Completed adaptive learning cycle",
                metadata=self.get_system_insights()
            )
    
    def process_outcome(self, component: str, action: str, success: bool, 
                      metadata: Dict[str, Any] = None):
        """Process an outcome from any system component"""
        outcome = 'success' if success else 'failure'
        
        # Map component names to learning event types
        component_mapping = {
            'connection_suggestions': LearningEventType.SUGGESTION_ACCEPTED if success else LearningEventType.SUGGESTION_REJECTED,
            'discovery': LearningEventType.DISCOVERY_SUCCESS if success else LearningEventType.DISCOVERY_FAILURE,
            'validation': LearningEventType.VALIDATION_OUTCOME
        }
        
        event_type = component_mapping.get(component, LearningEventType.USER_FEEDBACK)
        
        self.learning_system.record_learning_event(
            event_type=event_type,
            component=component,
            action=action,
            outcome=outcome,
            metadata=metadata or {}
        )
    
    def get_system_insights(self) -> Dict[str, Any]:
        """Get comprehensive insights about system learning and improvement"""
        return {
            'learning_insights': self.learning_system.get_learning_insights(),
            'feedback_analysis': self.feedback_system.analyze_feedback_patterns(),
            'optimization_status': {
                'last_learning_cycle': self.last_learning_cycle.isoformat() if self.last_learning_cycle else None,
                'learning_interval': self.learning_interval
            },
            'improvement_recommendations': self._get_improvement_recommendations()
        }
    
    def _get_improvement_recommendations(self) -> List[str]:
        """Get recommendations for system improvement based on learning"""
        recommendations = []
        
        # Check suggestion acceptance rate
        suggestion_acceptance = self.learning_system.learning_memory.calculate_success_rate(
            LearningEventType.SUGGESTION_ACCEPTED
        )
        if suggestion_acceptance < 0.5:
            recommendations.append("Connection suggestions have low acceptance rate. Consider adjusting scoring algorithm.")
        elif suggestion_acceptance > 0.9:
            recommendations.append("Connection suggestions have high acceptance rate. Could increase suggestion volume.")
        
        # Check discovery success rate
        discovery_success = self.learning_system.learning_memory.calculate_success_rate(
            LearningEventType.DISCOVERY_SUCCESS
        )
        if discovery_success < 0.3:
            recommendations.append("Discovery success rate is low. Consider adjusting search parameters or sources.")
        
        # Check validation approval rate
        validation_outcomes = self.learning_system.learning_memory.get_learning_by_type(
            LearningEventType.VALIDATION_OUTCOME
        )
        if validation_outcomes:
            approvals = sum(1 for r in validation_outcomes if r.metadata.get('result') == 'approve')
            approval_rate = approvals / len(validation_outcomes)
            if approval_rate < 0.3:
                recommendations.append("Validation approval rate is low. Consider adjusting quality criteria.")
            elif approval_rate > 0.9:
                recommendations.append("Validation approval rate is high. Could implement stricter criteria.")
        
        return recommendations if recommendations else ["System performance appears stable. No major adjustments needed."]


# Example usage
if __name__ == "__main__":
    from graph_db import GraphDB
    from observability import ResearchObserver
    from connection_suggestions import ConnectionSuggestionEngine
    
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
    
    # Create learning system
    learning_system = LearningBasedImprovementSystem(graph, observer)
    
    # Create and register a connection suggestion engine
    suggestion_engine = ConnectionSuggestionEngine(graph, observer)
    learning_system.register_component_for_learning('connection_suggestions', suggestion_engine)
    
    # Simulate some learning events
    learning_system.process_outcome(
        component='connection_suggestions',
        action='suggest_connection',
        success=True,
        metadata={'source': node1_id, 'target': node2_id, 'score': 0.8}
    )
    
    learning_system.process_outcome(
        component='connection_suggestions',
        action='suggest_connection',
        success=False,
        metadata={'source': node1_id, 'target': node2_id, 'score': 0.3}
    )
    
    # Process some user feedback
    learning_system.feedback_system.process_user_feedback(
        feedback_type='suggestion',
        target_id=node1_id,
        rating=0.9,
        metadata={'reason': 'highly relevant'}
    )
    
    learning_system.feedback_system.process_user_feedback(
        feedback_type='suggestion',
        target_id=node2_id,
        rating=0.2,
        metadata={'reason': 'not relevant'}
    )
    
    # Run a learning cycle
    learning_system.run_adaptive_cycle()
    
    # Get system insights
    insights = learning_system.get_system_insights()
    print(f"Learning insights: {insights}")
    
    print(f"Improvement recommendations: {insights['improvement_recommendations']}")
    
    # Check if we should run another cycle
    print(f"Should run learning cycle: {learning_system.should_run_learning_cycle()}")