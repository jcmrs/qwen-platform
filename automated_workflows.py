"""
Automated workflows connecting research and distillation phases
Implements the integration between research discovery and knowledge distillation
"""

from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
import threading
import time
from enum import Enum
from graph_db import GraphDB, Node, Edge
from discovery import DiscoveryEngine, ResearchAssistant
from verification import SourceIntegrator
from knowledge_distillation import KnowledgeDistiller
from wisdom_extraction import WisdomExtractorSystem
from quality_control import QualityControlSystem
from provenance import ProvenanceManager
from observability import ResearchObserver, ActivityType


class WorkflowStatus(Enum):
    """Status of a workflow"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class WorkflowStep:
    """A single step in an automated workflow"""
    
    def __init__(self, name: str, function: Callable, 
                 input_params: Dict[str, Any], 
                 output_mapping: Dict[str, str] = None):
        self.name = name
        self.function = function
        self.input_params = input_params
        self.output_mapping = output_mapping or {}
        self.started_at = None
        self.completed_at = None
        self.status = WorkflowStatus.PENDING
        self.result = None
        self.error = None
    
    def execute(self, context: Dict[str, Any]) -> Any:
        """Execute the workflow step with the given context"""
        self.started_at = datetime.now()
        self.status = WorkflowStatus.RUNNING
        
        try:
            # Prepare function arguments from context and input_params
            args = {}
            for param_name, param_value in self.input_params.items():
                if isinstance(param_value, str) and param_value.startswith('$'):
                    # This is a reference to context value
                    context_key = param_value[1:]  # Remove the '$' prefix
                    args[param_name] = context.get(context_key)
                else:
                    args[param_name] = param_value
            
            # Execute the function
            self.result = self.function(**args)
            self.status = WorkflowStatus.COMPLETED
            self.completed_at = datetime.now()
            
            return self.result
        except Exception as e:
            self.error = str(e)
            self.status = WorkflowStatus.FAILED
            self.completed_at = datetime.now()
            raise


class ResearchToDistillationWorkflow:
    """Automated workflow connecting research and distillation phases"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        
        # Initialize components
        self.discovery_engine = DiscoveryEngine(graph_db)
        self.research_assistant = ResearchAssistant(graph_db)
        self.source_integrator = SourceIntegrator(graph_db)
        self.knowledge_distiller = KnowledgeDistiller(graph_db, observer)
        self.wisdom_extractor = WisdomExtractorSystem(graph_db, observer)
        self.quality_control = QualityControlSystem(graph_db, observer)
        self.provenance_manager = ProvenanceManager(graph_db, observer)
        
        self.steps: List[WorkflowStep] = []
        self.context: Dict[str, Any] = {}
        self.status = WorkflowStatus.PENDING
        self.started_at = None
        self.completed_at = None
    
    def add_discovery_step(self, seed_urls: List[str], max_pages: int = 5):
        """Add a discovery step to find relevant sources"""
        step = WorkflowStep(
            name="discovery",
            function=self.discovery_engine.discover_from_web,
            input_params={'seed_urls': seed_urls, 'max_pages': max_pages}
        )
        self.steps.append(step)
        return self
    
    def add_integration_step(self):
        """Add a step to integrate discovered sources into the graph"""
        def integrate_sources(discovered_sources):
            integrated_ids = []
            for source_data in discovered_sources:
                # Create a research material node
                node = Node(
                    node_type='research_material',
                    content=source_data.get('content', '')[:1000],  # Truncate
                    metadata={
                        'url': source_data.get('url', ''),
                        'title': source_data.get('title', ''),
                        'discovered_at': source_data.get('discovered_at', time.time())
                    }
                )
                node_id = self.graph_db.add_node(node)
                integrated_ids.append(node_id)
            return integrated_ids
        
        step = WorkflowStep(
            name="integration",
            function=integrate_sources,
            input_params={'discovered_sources': '$discovery_result'}
        )
        self.steps.append(step)
        return self
    
    def add_verification_step(self):
        """Add a step to verify the integrated sources"""
        def verify_sources(source_node_ids):
            verified_ids = []
            for node_id in source_node_ids:
                success = self.source_integrator.verify_existing_node(node_id)
                if success:
                    verified_ids.append(node_id)
            return verified_ids
        
        step = WorkflowStep(
            name="verification",
            function=verify_sources,
            input_params={'source_node_ids': '$integration_result'}
        )
        self.steps.append(step)
        return self
    
    def add_distillation_step(self):
        """Add a step to distill knowledge from verified sources"""
        step = WorkflowStep(
            name="distillation",
            function=self.knowledge_distiller.distill_knowledge,
            input_params={'source_node_ids': '$verification_result'}
        )
        self.steps.append(step)
        return self
    
    def add_wisdom_extraction_step(self):
        """Add a step to extract wisdom from distilled knowledge"""
        step = WorkflowStep(
            name="wisdom_extraction",
            function=self.wisdom_extractor.extract_and_contextualize,
            input_params={'knowledge_node_ids': '$distillation_result'}
        )
        self.steps.append(step)
        return self
    
    def add_quality_control_step(self):
        """Add a step to perform quality control on results"""
        def quality_control(node_ids):
            if node_ids:
                results = self.quality_control.run_quality_assessment(node_ids)
                return results
            return {'total_nodes_assessed': 0, 'nodes_needing_review': 0}
        
        step = WorkflowStep(
            name="quality_control",
            function=quality_control,
            input_params={'node_ids': '$wisdom_extraction_result'}
        )
        self.steps.append(step)
        return self
    
    def execute(self) -> Dict[str, Any]:
        """Execute the entire workflow"""
        self.status = WorkflowStatus.RUNNING
        self.started_at = datetime.now()
        
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,
                "Starting research-to-distillation workflow",
                metadata={'workflow_id': id(self), 'step_count': len(self.steps)}
            )
        
        try:
            # Execute each step in sequence
            for step in self.steps:
                # Prepare context for this step
                step_context = self.context.copy()
                
                # Execute the step
                result = step.execute(step_context)
                
                # Store the result in context using the step name
                self.context[f"{step.name}_result"] = result
                
                # Log step completion
                if self.observer:
                    self.observer.log_activity(
                        ActivityType.DISTILLATION,
                        f"Completed workflow step: {step.name}",
                        metadata={'step': step.name, 'result_count': len(result) if isinstance(result, list) else 1}
                    )
            
            self.status = WorkflowStatus.COMPLETED
            self.completed_at = datetime.now()
            
            # Log workflow completion
            if self.observer:
                self.observer.log_activity(
                    ActivityType.DISTILLATION,
                    "Completed research-to-distillation workflow",
                    metadata={'workflow_id': id(self), 'final_result_count': len(self.context.get('quality_control_result', []))}
                )
            
            return {
                'status': self.status.value,
                'context': self.context,
                'steps_completed': len([s for s in self.steps if s.status == WorkflowStatus.COMPLETED]),
                'steps_failed': len([s for s in self.steps if s.status == WorkflowStatus.FAILED]),
                'started_at': self.started_at.isoformat(),
                'completed_at': self.completed_at.isoformat()
            }
            
        except Exception as e:
            self.status = WorkflowStatus.FAILED
            self.completed_at = datetime.now()
            
            # Log workflow failure
            if self.observer:
                self.observer.log_activity(
                    ActivityType.DISTILLATION,
                    f"Failed research-to-distillation workflow: {str(e)}",
                    metadata={'workflow_id': id(self), 'error': str(e)}
                )
            
            return {
                'status': self.status.value,
                'error': str(e),
                'context': self.context,
                'steps_completed': len([s for s in self.steps if s.status == WorkflowStatus.COMPLETED]),
                'started_at': self.started_at.isoformat(),
                'completed_at': self.completed_at.isoformat()
            }
    
    def get_workflow_report(self) -> Dict[str, Any]:
        """Get a report on the workflow execution"""
        return {
            'status': self.status.value,
            'total_steps': len(self.steps),
            'completed_steps': len([s for s in self.steps if s.status == WorkflowStatus.COMPLETED]),
            'failed_steps': len([s for s in self.steps if s.status == WorkflowStatus.FAILED]),
            'context_keys': list(self.context.keys()),
            'steps': [
                {
                    'name': step.name,
                    'status': step.status.value,
                    'started_at': step.started_at.isoformat() if step.started_at else None,
                    'completed_at': step.completed_at.isoformat() if step.completed_at else None,
                    'error': step.error
                } for step in self.steps
            ]
        }


class AutomatedResearchSystem:
    """Main system for automated research and distillation workflows"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        self.workflows: List[ResearchToDistillationWorkflow] = []
    
    def create_topic_research_workflow(self, topic: str, seed_urls: List[str] = None) -> ResearchToDistillationWorkflow:
        """Create a workflow for researching a specific topic"""
        workflow = ResearchToDistillationWorkflow(self.graph_db, self.observer)
        
        # If no seed URLs provided, use the topic to find relevant sources
        if not seed_urls:
            # This would use search engines or other discovery mechanisms
            # For now, we'll use a placeholder
            seed_urls = [f"https://example.com/search?q={topic.replace(' ', '+')}"]
        
        # Build the workflow
        workflow.add_discovery_step(seed_urls, max_pages=3) \
                .add_integration_step() \
                .add_verification_step() \
                .add_distillation_step() \
                .add_wisdom_extraction_step() \
                .add_quality_control_step()
        
        self.workflows.append(workflow)
        return workflow
    
    def create_source_analysis_workflow(self, source_urls: List[str]) -> ResearchToDistillationWorkflow:
        """Create a workflow for analyzing specific sources"""
        workflow = ResearchToDistillationWorkflow(self.graph_db, self.observer)
        
        # Build the workflow
        workflow.add_discovery_step(source_urls, max_pages=1) \
                .add_integration_step() \
                .add_verification_step() \
                .add_distillation_step() \
                .add_wisdom_extraction_step() \
                .add_quality_control_step()
        
        self.workflows.append(workflow)
        return workflow
    
    def run_topic_research(self, topic: str, seed_urls: List[str] = None) -> Dict[str, Any]:
        """Run a complete research workflow for a topic"""
        workflow = self.create_topic_research_workflow(topic, seed_urls)
        return workflow.execute()
    
    def run_source_analysis(self, source_urls: List[str]) -> Dict[str, Any]:
        """Run a complete analysis workflow for specific sources"""
        workflow = self.create_source_analysis_workflow(source_urls)
        return workflow.execute()
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get the status of all workflows in the system"""
        return {
            'total_workflows': len(self.workflows),
            'status_breakdown': {
                'pending': len([w for w in self.workflows if w.status == WorkflowStatus.PENDING]),
                'running': len([w for w in self.workflows if w.status == WorkflowStatus.RUNNING]),
                'completed': len([w for w in self.workflows if w.status == WorkflowStatus.COMPLETED]),
                'failed': len([w for w in self.workflows if w.status == WorkflowStatus.FAILED])
            },
            'graph_stats': {
                'nodes': len(self.graph_db.nodes),
                'edges': len(self.graph_db.edges)
            }
        }


class WorkflowScheduler:
    """Scheduler for running workflows automatically"""
    
    def __init__(self, research_system: AutomatedResearchSystem):
        self.research_system = research_system
        self.scheduled_workflows = []
        self.is_running = False
        self.scheduler_thread = None
    
    def schedule_topic_research(self, topic: str, interval_hours: int, seed_urls: List[str] = None):
        """Schedule a topic research workflow to run periodically"""
        scheduled_item = {
            'type': 'topic_research',
            'topic': topic,
            'interval': interval_hours * 3600,  # Convert to seconds
            'seed_urls': seed_urls,
            'last_run': None,
            'next_run': time.time()
        }
        self.scheduled_workflows.append(scheduled_item)
    
    def schedule_source_monitoring(self, source_urls: List[str], interval_hours: int):
        """Schedule monitoring of specific sources"""
        scheduled_item = {
            'type': 'source_monitoring',
            'source_urls': source_urls,
            'interval': interval_hours * 3600,  # Convert to seconds
            'last_run': None,
            'next_run': time.time()
        }
        self.scheduled_workflows.append(scheduled_item)
    
    def start_scheduler(self):
        """Start the workflow scheduler in a background thread"""
        if self.is_running:
            return
        
        self.is_running = True
        self.scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.scheduler_thread.start()
    
    def stop_scheduler(self):
        """Stop the workflow scheduler"""
        self.is_running = False
        if self.scheduler_thread:
            self.scheduler_thread.join()
    
    def _run_scheduler(self):
        """Main scheduler loop"""
        while self.is_running:
            current_time = time.time()
            
            for scheduled_item in self.scheduled_workflows:
                if current_time >= scheduled_item['next_run']:
                    try:
                        if scheduled_item['type'] == 'topic_research':
                            self.research_system.run_topic_research(
                                scheduled_item['topic'],
                                scheduled_item['seed_urls']
                            )
                        elif scheduled_item['type'] == 'source_monitoring':
                            self.research_system.run_source_analysis(
                                scheduled_item['source_urls']
                            )
                        
                        # Update scheduling info
                        scheduled_item['last_run'] = current_time
                        scheduled_item['next_run'] = current_time + scheduled_item['interval']
                        
                    except Exception as e:
                        print(f"Error running scheduled workflow: {e}")
            
            # Sleep for a short time to prevent busy waiting
            time.sleep(1)


# Example usage
if __name__ == "__main__":
    from graph_db import GraphDB
    from observability import ResearchObserver
    
    # Create a graph database instance
    graph = GraphDB()
    
    # Create observer
    observer = ResearchObserver(graph)
    
    # Create automated research system
    research_system = AutomatedResearchSystem(graph, observer)
    
    # Example: Run a simple topic research workflow
    print("Starting topic research workflow...")
    result = research_system.run_topic_research("artificial intelligence", 
                                              ["https://en.wikipedia.org/wiki/Artificial_intelligence"])
    print(f"Workflow completed with status: {result['status']}")
    print(f"Steps completed: {result['steps_completed']}")
    
    # Create and run a source analysis workflow
    print("\nStarting source analysis workflow...")
    result2 = research_system.run_source_analysis(
        ["https://en.wikipedia.org/wiki/Machine_learning"]
    )
    print(f"Source analysis completed with status: {result2['status']}")
    
    # Check system status
    status = research_system.get_system_status()
    print(f"\nSystem status: {status}")
    
    # Example of creating a scheduler (without starting it to avoid continuous execution)
    scheduler = WorkflowScheduler(research_system)
    scheduler.schedule_topic_research("AI ethics", interval_hours=24)
    scheduler.schedule_source_monitoring(["https://example.com/ai-news"], interval_hours=1)
    
    print(f"Scheduler configured with {len(scheduler.scheduled_workflows)} scheduled tasks")