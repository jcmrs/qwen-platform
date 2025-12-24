"""
Unit tests for the graph database component
"""

import unittest
from src.graph.graph_db import GraphDB, Node, Edge


class TestNode(unittest.TestCase):
    """Test the Node class"""
    
    def test_node_creation(self):
        """Test creating a node with basic properties"""
        node = Node(node_type="test", content="test content", metadata={"key": "value"})
        
        self.assertEqual(node.type, "test")
        self.assertEqual(node.content, "test content")
        self.assertEqual(node.metadata["key"], "value")
        self.assertIsNotNone(node.id)
    
    def test_node_to_dict(self):
        """Test converting node to dictionary"""
        node = Node(node_type="test", content="test content")
        node_dict = node.to_dict()
        
        self.assertIn('id', node_dict)
        self.assertIn('type', node_dict)
        self.assertIn('content', node_dict)
        self.assertEqual(node_dict['type'], "test")


class TestEdge(unittest.TestCase):
    """Test the Edge class"""
    
    def test_edge_creation(self):
        """Test creating an edge with basic properties"""
        edge = Edge("node1", "node2", "related", {"weight": 0.8})
        
        self.assertEqual(edge.source_id, "node1")
        self.assertEqual(edge.target_id, "node2")
        self.assertEqual(edge.relationship, "related")
        self.assertEqual(edge.metadata["weight"], 0.8)
    
    def test_edge_to_dict(self):
        """Test converting edge to dictionary"""
        edge = Edge("node1", "node2", "related")
        edge_dict = edge.to_dict()
        
        self.assertEqual(edge_dict['source_id'], "node1")
        self.assertEqual(edge_dict['target_id'], "node2")
        self.assertEqual(edge_dict['relationship'], "related")


class TestGraphDB(unittest.TestCase):
    """Test the GraphDB class"""
    
    def setUp(self):
        """Set up a fresh graph database for each test"""
        self.graph = GraphDB()
    
    def test_add_node(self):
        """Test adding a node to the graph"""
        node = Node(node_type="test", content="test content")
        node_id = self.graph.add_node(node)
        
        self.assertEqual(node_id, node.id)
        self.assertIn(node_id, self.graph.nodes)
        self.assertEqual(self.graph.nodes[node_id], node)
    
    def test_get_node(self):
        """Test retrieving a node from the graph"""
        node = Node(node_type="test", content="test content")
        node_id = self.graph.add_node(node)
        
        retrieved_node = self.graph.get_node(node_id)
        
        self.assertEqual(retrieved_node.id, node.id)
        self.assertEqual(retrieved_node.type, node.type)
        self.assertEqual(retrieved_node.content, node.content)
    
    def test_add_edge(self):
        """Test adding an edge to the graph"""
        node1 = Node(node_type="test1", content="content1")
        node2 = Node(node_type="test2", content="content2")
        
        node1_id = self.graph.add_node(node1)
        node2_id = self.graph.add_node(node2)
        
        edge = Edge(node1_id, node2_id, "related")
        success = self.graph.add_edge(edge)
        
        self.assertTrue(success)
        self.assertIn(edge, self.graph.edges)
    
    def test_get_neighbors(self):
        """Test getting neighbors of a node"""
        node1 = Node(node_type="test1", content="content1")
        node2 = Node(node_type="test2", content="content2")
        node3 = Node(node_type="test3", content="content3")
        
        node1_id = self.graph.add_node(node1)
        node2_id = self.graph.add_node(node2)
        node3_id = self.graph.add_node(node3)
        
        # Add edges
        self.graph.add_edge(Edge(node1_id, node2_id, "related"))
        self.graph.add_edge(Edge(node1_id, node3_id, "related"))
        
        neighbors = self.graph.get_neighbors(node1_id)
        
        self.assertEqual(len(neighbors), 2)
        neighbor_ids = [n.id for n in neighbors]
        self.assertIn(node2_id, neighbor_ids)
        self.assertIn(node3_id, neighbor_ids)


if __name__ == '__main__':
    unittest.main()