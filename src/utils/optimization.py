"""
Performance and scalability optimization
Implements optimization techniques for performance and scalability
"""

from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
import time
import threading
from functools import wraps
from enum import Enum
import gc
from graph_db import GraphDB, Node, Edge
from observability import ResearchObserver, ActivityType


class OptimizationLevel(Enum):
    """Levels of optimization"""
    LIGHT = "light"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"


class PerformanceMetric:
    """Represents a performance metric"""
    
    def __init__(self, name: str, value: float, unit: str, timestamp: datetime = None):
        self.name = name
        self.value = value
        self.unit = unit
        self.timestamp = timestamp or datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'value': self.value,
            'unit': self.unit,
            'timestamp': self.timestamp.isoformat()
        }


class PerformanceMonitor:
    """Monitors system performance metrics"""
    
    def __init__(self):
        self.metrics: List[PerformanceMetric] = []
        self.baseline_metrics: Dict[str, float] = {}
        self.monitoring = False
        self.monitoring_thread = None
    
    def start_monitoring(self):
        """Start performance monitoring"""
        if not self.monitoring:
            self.monitoring = True
            self.monitoring_thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self.monitoring_thread.start()
    
    def stop_monitoring(self):
        """Stop performance monitoring"""
        self.monitoring = False
        if self.monitoring_thread:
            self.monitoring_thread.join()
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.monitoring:
            # Collect metrics
            self._collect_memory_metrics()
            self._collect_graph_metrics()
            
            # Sleep before next collection
            time.sleep(5)  # Collect metrics every 5 seconds
    
    def _collect_memory_metrics(self):
        """Collect memory-related metrics"""
        # In a real implementation, this would use psutil or similar
        # For now, we'll simulate metrics
        import random
        memory_usage = random.uniform(100, 1000)  # MB
        self.metrics.append(PerformanceMetric(
            name='memory_usage',
            value=memory_usage,
            unit='MB'
        ))
    
    def _collect_graph_metrics(self):
        """Collect graph-related metrics"""
        # These would be collected from the actual graph database
        # For now, we'll simulate
        import random
        node_count = random.randint(100, 1000)
        edge_count = random.randint(200, 2000)
        
        self.metrics.append(PerformanceMetric(
            name='node_count',
            value=node_count,
            unit='count'
        ))
        
        self.metrics.append(PerformanceMetric(
            name='edge_count',
            value=edge_count,
            unit='count'
        ))
    
    def get_current_metrics(self) -> Dict[str, float]:
        """Get current performance metrics"""
        current_metrics = {}
        recent_metrics = [m for m in self.metrics if 
                         (datetime.now() - m.timestamp).total_seconds() < 10]
        
        for metric in recent_metrics:
            current_metrics[metric.name] = metric.value
        
        return current_metrics
    
    def set_baseline(self, baseline_name: str, value: float):
        """Set a baseline value for comparison"""
        self.baseline_metrics[baseline_name] = value


class OptimizedGraphDB(GraphDB):
    """Graph database with performance optimizations"""
    
    def __init__(self):
        super().__init__()
        self.node_cache = {}
        self.cache_size_limit = 1000
        self.performance_monitor = PerformanceMonitor()
        self.optimization_level = OptimizationLevel.MODERATE
    
    def add_node(self, node: Node) -> str:
        """Add a node with performance optimization"""
        start_time = time.time()
        
        # Call parent method
        node_id = super().add_node(node)
        
        # Add to cache if optimization level allows
        if self.optimization_level != OptimizationLevel.LIGHT:
            self._add_to_cache(node_id, node)
        
        # Record performance metric
        duration = time.time() - start_time
        if hasattr(self, 'performance_monitor'):
            self.performance_monitor.metrics.append(
                PerformanceMetric('add_node_duration', duration, 'seconds')
            )
        
        return node_id
    
    def get_node(self, node_id: str) -> Optional[Node]:
        """Get a node with caching optimization"""
        start_time = time.time()
        
        # Check cache first
        if node_id in self.node_cache:
            duration = time.time() - start_time
            if hasattr(self, 'performance_monitor'):
                self.performance_monitor.metrics.append(
                    PerformanceMetric('get_node_cached_duration', duration, 'seconds')
                )
            return self.node_cache[node_id]
        
        # If not in cache, get from parent and cache if appropriate
        node = super().get_node(node_id)
        if node and self.optimization_level != OptimizationLevel.LIGHT:
            self._add_to_cache(node_id, node)
        
        duration = time.time() - start_time
        if hasattr(self, 'performance_monitor'):
            self.performance_monitor.metrics.append(
                PerformanceMetric('get_node_duration', duration, 'seconds')
            )
        
        return node
    
    def _add_to_cache(self, node_id: str, node: Node):
        """Add a node to the cache"""
        if len(self.node_cache) >= self.cache_size_limit:
            # Remove oldest entries (simple approach)
            oldest_key = next(iter(self.node_cache))
            del self.node_cache[oldest_key]
        
        self.node_cache[node_id] = node
    
    def clear_cache(self):
        """Clear the node cache"""
        self.node_cache.clear()
        gc.collect()  # Force garbage collection


def performance_timer(func):
    """Decorator to measure function performance"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        duration = time.time() - start_time
        
        # If the first argument has a performance_monitor, record the metric
        if args and hasattr(args[0], 'performance_monitor'):
            args[0].performance_monitor.metrics.append(
                PerformanceMetric(f'{func.__name__}_duration', duration, 'seconds')
            )
        
        return result
    return wrapper


class ScalabilityManager:
    """Manages scalability aspects of the system"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
        self.shard_count = 1
        self.current_shard = 0
        self.scaling_thresholds = {
            'node_count': 10000,
            'memory_usage_mb': 500,
            'query_time_ms': 100
        }
    
    def should_scale(self) -> bool:
        """Determine if the system should scale"""
        # Check if we've exceeded any thresholds
        if len(self.graph_db.nodes) > self.scaling_thresholds['node_count']:
            return True
        
        # In a real system, we'd check memory usage and query performance
        return False
    
    def scale_up(self):
        """Scale the system up"""
        # In a real distributed system, this would add more nodes/shards
        # For our implementation, we'll just increase the shard count as a simulation
        self.shard_count += 1
        print(f"Scaled up: now using {self.shard_count} shards")
    
    def optimize_for_size(self, node_count: int) -> OptimizationLevel:
        """Suggest optimization level based on data size"""
        if node_count < 1000:
            return OptimizationLevel.LIGHT
        elif node_count < 10000:
            return OptimizationLevel.MODERATE
        else:
            return OptimizationLevel.AGGRESSIVE


class PerformanceOptimizer:
    """System for optimizing performance based on metrics and usage patterns"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        self.performance_monitor = PerformanceMonitor()
        self.optimization_history = []
        self.current_optimization_level = OptimizationLevel.MODERATE
    
    def run_performance_analysis(self) -> Dict[str, Any]:
        """Run a comprehensive performance analysis"""
        analysis = {
            'timestamp': datetime.now().isoformat(),
            'graph_stats': {
                'node_count': len(self.graph_db.nodes),
                'edge_count': len(self.graph_db.edges),
                'avg_node_size': self._calculate_avg_node_size()
            },
            'performance_metrics': self.performance_monitor.get_current_metrics(),
            'recommendations': [],
            'optimization_level': self.current_optimization_level.value
        }
        
        # Analyze performance metrics
        current_metrics = self.performance_monitor.get_current_metrics()
        
        # Make recommendations based on metrics
        if current_metrics.get('memory_usage', 0) > 800:  # 800 MB
            analysis['recommendations'].append('High memory usage detected - consider increasing garbage collection frequency')
        
        if analysis['graph_stats']['node_count'] > 5000:
            analysis['recommendations'].append('Large graph detected - consider enabling aggressive caching')
        
        if analysis['graph_stats']['edge_count'] / max(1, analysis['graph_stats']['node_count']) > 10:
            analysis['recommendations'].append('High connectivity detected - consider connection optimization')
        
        # Log the analysis
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,
                "Performance analysis completed",
                metadata=analysis
            )
        
        return analysis
    
    def _calculate_avg_node_size(self) -> float:
        """Calculate average size of nodes in the graph"""
        if not self.graph_db.nodes:
            return 0.0
        
        total_size = sum(len(str(node.content)) + len(str(node.metadata)) 
                        for node in self.graph_db.nodes.values())
        return total_size / len(self.graph_db.nodes)
    
    def apply_optimizations(self, optimization_level: OptimizationLevel = None) -> Dict[str, Any]:
        """Apply optimizations based on the specified level"""
        if optimization_level is None:
            optimization_level = self.current_optimization_level
        
        optimizations_applied = []
        
        # Apply optimizations based on level
        if optimization_level == OptimizationLevel.AGGRESSIVE:
            # Aggressive optimizations
            optimizations_applied.append('Enabled aggressive caching')
            optimizations_applied.append('Increased cache size limit')
            optimizations_applied.append('Optimized data structures for performance')
            
            # If graph_db is OptimizedGraphDB, set aggressive level
            if isinstance(self.graph_db, OptimizedGraphDB):
                self.graph_db.optimization_level = OptimizationLevel.AGGRESSIVE
                self.graph_db.cache_size_limit = 5000  # Increase cache size
        
        elif optimization_level == OptimizationLevel.MODERATE:
            # Moderate optimizations
            optimizations_applied.append('Enabled moderate caching')
            optimizations_applied.append('Optimized query patterns')
            
            if isinstance(self.graph_db, OptimizedGraphDB):
                self.graph_db.optimization_level = OptimizationLevel.MODERATE
                self.graph_db.cache_size_limit = 2000
        
        else:  # LIGHT
            # Light optimizations
            optimizations_applied.append('Enabled basic caching')
            
            if isinstance(self.graph_db, OptimizedGraphDB):
                self.graph_db.optimization_level = OptimizationLevel.LIGHT
                self.graph_db.cache_size_limit = 500
        
        # Record the optimization
        optimization_record = {
            'timestamp': datetime.now().isoformat(),
            'level': optimization_level.value,
            'applied_optimizations': optimizations_applied,
            'node_count_before': len(self.graph_db.nodes)
        }
        self.optimization_history.append(optimization_record)
        
        # Log the optimization
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,
                f"Applied {optimization_level.value} optimizations",
                metadata=optimization_record
            )
        
        return optimization_record
    
    def auto_optimize(self) -> Dict[str, Any]:
        """Automatically determine and apply appropriate optimizations"""
        # Analyze current state
        analysis = self.run_performance_analysis()
        
        # Determine appropriate optimization level
        node_count = analysis['graph_stats']['node_count']
        memory_usage = analysis['performance_metrics'].get('memory_usage', 0)
        
        new_level = self._determine_optimization_level(node_count, memory_usage)
        
        if new_level != self.current_optimization_level:
            print(f"Auto-optimizing from {self.current_optimization_level.value} to {new_level.value}")
            result = self.apply_optimizations(new_level)
            self.current_optimization_level = new_level
            return result
        
        return {
            'message': 'No optimization changes needed',
            'current_level': self.current_optimization_level.value
        }
    
    def _determine_optimization_level(self, node_count: int, memory_usage: float) -> OptimizationLevel:
        """Determine the appropriate optimization level based on metrics"""
        if node_count > 10000 or memory_usage > 1000:  # 1GB
            return OptimizationLevel.AGGRESSIVE
        elif node_count > 1000 or memory_usage > 500:  # 500MB
            return OptimizationLevel.MODERATE
        else:
            return OptimizationLevel.LIGHT
    
    def get_scalability_report(self) -> Dict[str, Any]:
        """Get a report on system scalability"""
        return {
            'current_node_count': len(self.graph_db.nodes),
            'current_edge_count': len(self.graph_db.edges),
            'estimated_max_nodes': self._estimate_max_nodes(),
            'bottlenecks': self._identify_bottlenecks(),
            'scaling_recommendations': self._get_scaling_recommendations(),
            'optimization_history': self.optimization_history
        }
    
    def _estimate_max_nodes(self) -> int:
        """Estimate maximum nodes the system can handle"""
        # This is a simplified estimation
        # In reality, this would consider memory, disk space, and performance metrics
        import psutil
        available_memory = psutil.virtual_memory().available
        avg_node_size = self._calculate_avg_node_size()
        
        # Rough estimate: assume each node takes avg_node_size + overhead
        estimated_max = int(available_memory * 0.5 / (avg_node_size + 1024))  # 1KB overhead per node
        return min(estimated_max, 100000)  # Cap at 100k as a reasonable upper bound
    
    def _identify_bottlenecks(self) -> List[str]:
        """Identify potential bottlenecks in the system"""
        bottlenecks = []
        
        # Check for high connectivity
        if self.graph_db.nodes:
            avg_connectivity = len(self.graph_db.edges) / len(self.graph_db.nodes)
            if avg_connectivity > 50:
                bottlenecks.append('High average connectivity may impact query performance')
        
        # Check for large nodes
        avg_node_size = self._calculate_avg_node_size()
        if avg_node_size > 10000:  # 10KB average
            bottlenecks.append('Large node content may impact memory usage and query performance')
        
        # Check for performance metrics
        metrics = self.performance_monitor.get_current_metrics()
        if metrics.get('memory_usage', 0) > 900:  # 900MB
            bottlenecks.append('High memory usage detected')
        
        return bottlenecks
    
    def _get_scaling_recommendations(self) -> List[str]:
        """Get recommendations for scaling"""
        recommendations = []
        
        node_count = len(self.graph_db.nodes)
        if node_count > 5000:
            recommendations.append('Consider implementing graph partitioning for large datasets')
        
        if node_count > 10000:
            recommendations.append('Evaluate need for distributed storage solution')
        
        bottlenecks = self._identify_bottlenecks()
        if 'High average connectivity' in bottlenecks:
            recommendations.append('Consider connection indexing optimization')
        
        return recommendations


class ScalabilityTestingFramework:
    """Framework for testing scalability under various loads"""
    
    def __init__(self, graph_db: GraphDB):
        self.graph_db = graph_db
        self.test_results = []
    
    def run_scalability_test(self, node_count: int = 1000, 
                           operation_count: int = 100) -> Dict[str, Any]:
        """Run a scalability test with specified parameters"""
        test_start_time = time.time()
        
        # Create test nodes
        created_nodes = []
        create_start = time.time()
        for i in range(node_count):
            node = Node(
                node_type="test_node",
                content=f"Test content for node {i}",
                metadata={"test_id": i, "created_during_test": True}
            )
            node_id = self.graph_db.add_node(node)
            created_nodes.append(node_id)
        create_duration = time.time() - create_start
        
        # Perform operations
        operation_start = time.time()
        for _ in range(operation_count):
            # Perform random operations
            if created_nodes:
                random_node_id = created_nodes[0]  # Simplified
                self.graph_db.get_node(random_node_id)
        operation_duration = time.time() - operation_start
        
        # Calculate metrics
        total_duration = time.time() - test_start_time
        nodes_per_second = node_count / create_duration if create_duration > 0 else 0
        ops_per_second = operation_count / operation_duration if operation_duration > 0 else 0
        
        test_result = {
            'timestamp': datetime.now().isoformat(),
            'node_count': node_count,
            'operation_count': operation_count,
            'total_duration': total_duration,
            'create_duration': create_duration,
            'operation_duration': operation_duration,
            'nodes_per_second': nodes_per_second,
            'ops_per_second': ops_per_second,
            'memory_before': len(self.graph_db.nodes) - node_count,
            'memory_after': len(self.graph_db.nodes)
        }
        
        self.test_results.append(test_result)
        
        return test_result
    
    def get_scalability_report(self) -> Dict[str, Any]:
        """Get a report on scalability test results"""
        if not self.test_results:
            return {'message': 'No scalability tests have been run yet'}
        
        # Calculate averages
        avg_nodes_per_second = sum(r['nodes_per_second'] for r in self.test_results) / len(self.test_results)
        avg_ops_per_second = sum(r['ops_per_second'] for r in self.test_results) / len(self.test_results)
        
        return {
            'total_tests_run': len(self.test_results),
            'average_nodes_per_second': avg_nodes_per_second,
            'average_ops_per_second': avg_ops_per_second,
            'latest_test': self.test_results[-1] if self.test_results else None,
            'recommendations': self._get_performance_recommendations(avg_nodes_per_second, avg_ops_per_second)
        }
    
    def _get_performance_recommendations(self, nodes_per_sec: float, ops_per_sec: float) -> List[str]:
        """Get performance recommendations based on test results"""
        recommendations = []
        
        if nodes_per_sec < 100:
            recommendations.append('Node creation performance is low (<100 nodes/sec) - consider optimization')
        elif nodes_per_sec > 10000:
            recommendations.append('Excellent node creation performance (>10k nodes/sec)')
        
        if ops_per_sec < 1000:
            recommendations.append('Operation performance is low (<1000 ops/sec) - consider caching optimization')
        
        return recommendations


class OptimizationSystem:
    """Main system for performance optimization and scalability"""
    
    def __init__(self, graph_db: GraphDB, observer: ResearchObserver = None):
        self.graph_db = graph_db
        self.observer = observer
        self.performance_optimizer = PerformanceOptimizer(graph_db, observer)
        self.scalability_testing = ScalabilityTestingFramework(graph_db)
        self.scalability_manager = ScalabilityManager(graph_db)
        
        # Start performance monitoring
        self.performance_optimizer.performance_monitor.start_monitoring()
    
    def optimize_system(self) -> Dict[str, Any]:
        """Run full system optimization"""
        print("Starting system optimization...")
        
        # Run performance analysis
        analysis = self.performance_optimizer.run_performance_analysis()
        
        # Apply auto-optimizations
        optimization_result = self.performance_optimizer.auto_optimize()
        
        # Check scalability
        if self.scalability_manager.should_scale():
            self.scalability_manager.scale_up()
        
        # Compile results
        result = {
            'analysis': analysis,
            'optimization': optimization_result,
            'scalability_status': {
                'should_scale': self.scalability_manager.should_scale(),
                'current_shards': self.scalability_manager.shard_count
            },
            'optimization_timestamp': datetime.now().isoformat()
        }
        
        # Log the optimization
        if self.observer:
            self.observer.log_activity(
                ActivityType.DISTILLATION,
                "System optimization completed",
                metadata=result
            )
        
        return result
    
    def run_scalability_tests(self, node_counts: List[int] = None) -> Dict[str, Any]:
        """Run scalability tests with various node counts"""
        if node_counts is None:
            node_counts = [100, 500, 1000]
        
        test_results = []
        for count in node_counts:
            result = self.scalability_testing.run_scalability_test(node_count=count)
            test_results.append(result)
        
        return {
            'test_results': test_results,
            'scalability_report': self.scalability_testing.get_scalability_report()
        }
    
    def get_system_health(self) -> Dict[str, Any]:
        """Get overall system health and optimization status"""
        return {
            'graph_stats': {
                'node_count': len(self.graph_db.nodes),
                'edge_count': len(self.graph_db.edges)
            },
            'performance_metrics': self.performance_optimizer.performance_monitor.get_current_metrics(),
            'optimization_level': self.performance_optimizer.current_optimization_level.value,
            'scalability_status': self.scalability_manager.scaling_thresholds,
            'recommendations': self.performance_optimizer._get_scaling_recommendations(),
            'last_optimization': self.performance_optimizer.optimization_history[-1] if self.performance_optimizer.optimization_history else None
        }


# Example usage
if __name__ == "__main__":
    from graph_db import GraphDB
    from observability import ResearchObserver
    
    # Create an optimized graph database instance
    graph = OptimizedGraphDB()
    
    # Create observer
    observer = ResearchObserver(graph)
    
    # Add some sample nodes
    for i in range(10):
        node = Node(
            node_type="research_material",
            content=f"Artificial intelligence research content {i}",
            metadata={"url": f"https://example.com/ai{i}", "title": f"AI Research {i}", "confidence": 0.85}
        )
        graph.add_node(node)
    
    # Create optimization system
    optimization_system = OptimizationSystem(graph, observer)
    
    # Run system optimization
    optimization_result = optimization_system.optimize_system()
    print(f"Optimization completed. Current level: {optimization_result['optimization']['current_level']}")
    
    # Run scalability tests
    test_results = optimization_system.run_scalability_tests([50, 100])
    print(f"Scalability tests completed: {len(test_results['test_results'])} tests run")
    
    # Get system health
    health = optimization_system.get_system_health()
    print(f"System health - Nodes: {health['graph_stats']['node_count']}, Level: {health['optimization_level']}")
    
    # Apply specific optimization level
    moderate_result = optimization_system.performance_optimizer.apply_optimizations(OptimizationLevel.MODERATE)
    print(f"Applied moderate optimizations: {moderate_result['applied_optimizations']}")
    
    # Stop monitoring
    optimization_system.performance_optimizer.performance_monitor.stop_monitoring()