"""
Search Tree Visualizer for COS737 Assignment
Uses Graphviz to render search trees
"""

import os
import sys

graphviz_path = r"C:\Program Files\Graphviz\bin"
if os.path.exists(graphviz_path):
    os.environ["PATH"] = graphviz_path + os.pathsep + os.environ["PATH"]
    print(f"✅ Added Graphviz to PATH: {graphviz_path}")
else:
    # Try alternative location
    graphviz_path_alt = r"C:\Program Files (x86)\Graphviz\bin"
    if os.path.exists(graphviz_path_alt):
        os.environ["PATH"] = graphviz_path_alt + os.pathsep + os.environ["PATH"]
        print(f"✅ Added Graphviz to PATH: {graphviz_path_alt}")
    else:
        print("⚠️ Graphviz not found in common locations")
# ================================================

from graphviz import Digraph


def visualize_search_tree(nodes, title="Search Tree", filename="search_tree"):
    """
    Generate a visualization of the search tree
    
    Args:
        nodes: List of node dictionaries from NodeTracker
        title: Title for the visualization
        filename: Base filename for output (without extension)
    
    Returns:
        str: Path to the generated image file
    """
    
    if not nodes:
        print("No nodes to visualize!")
        return None
    
    # Create a directed graph
    dot = Digraph(
        name=filename,
        comment=title,
        format='png',
        node_attr={
            'shape': 'box',
            'style': 'filled',
            'fontname': 'Arial',
            'fontsize': '10'
        },
        graph_attr={
            'rankdir': 'TB',  # Top to Bottom layout
            'splines': 'ortho',
            'nodesep': '0.5',
            'ranksep': '0.8'
        }
    )
    
    # Track which nodes we've added to avoid duplicates
    added_nodes = set()
    
    # Count node types for legend
    successful_count = 0
    failed_count = 0
    backtrack_count = 0
    
    # First pass: Add all nodes
    for node in nodes:
        node_id = str(node['id'])
        
        if node_id in added_nodes:
            continue
        added_nodes.add(node_id)
        
        # Create label with exam, time, and venue
        label = f"{node['exam']}\n{node['time']}\n{node['venue']}"
        
        # Determine color based on node status
        if node['success'] and not node['backtrack']:
            color = 'lightgreen'
            border_color = 'darkgreen'
            successful_count += 1
        elif node['backtrack']:
            color = 'orange'
            border_color = 'darkorange'
            backtrack_count += 1
        else:
            color = 'lightcoral'
            border_color = 'darkred'
            failed_count += 1
        
        # Add node with appropriate styling
        dot.node(
            node_id, 
            label, 
            fillcolor=color, 
            color=border_color,
            penwidth='2'
        )
    
    # Second pass: Add edges
    for node in nodes:
        node_id = str(node['id'])
        if node['parent_id'] is not None:
            parent_id = str(node['parent_id'])
            
            # Use different edge styles for backtracking nodes
            if node['backtrack']:
                dot.edge(parent_id, node_id, style='dashed', color='orange')
            elif not node['success']:
                dot.edge(parent_id, node_id, color='red')
            else:
                dot.edge(parent_id, node_id, color='darkgreen')
    
    # Add a legend
    legend_label = (
        'Legend:\n'
        '▢ Success (Green)\n'
        '▢ Failure (Red)\n'
        '▢ Backtrack (Orange)\n\n'
        f'Total Nodes: {len(nodes)}\n'
        f'Success: {successful_count}\n'
        f'Failure: {failed_count}\n'
        f'Backtrack: {backtrack_count}'
    )
    
    dot.node('legend', legend_label, shape='note', fillcolor='lightyellow', fontsize='11')
    
    # Render the graph
    output_path = dot.render(filename, view=True, cleanup=False)
    
    print(f"\nSearch tree visualization saved to: {output_path}")
    print(f"Total nodes: {len(nodes)}")
    print(f"  - Successful: {successful_count}")
    print(f"  - Failed: {failed_count}")
    print(f"  - Backtracking: {backtrack_count}")
    
    return output_path


def visualize_comparison(tree_data):
    """
    Visualize multiple search trees side by side
    
    Args:
        tree_data: List of tuples (nodes, label, filename)
    """
    
    for nodes, label, filename in tree_data:
        print(f"\nGenerating {label}...")
        visualize_search_tree(nodes, label, filename)


def print_tree_summary(nodes):
    """Print a text summary of the search tree"""
    
    if not nodes:
        print("No nodes to summarize")
        return
    
    print("\n" + "="*60)
    print("SEARCH TREE SUMMARY")
    print("="*60)
    
    successful = [n for n in nodes if n['success'] and not n['backtrack']]
    failed = [n for n in nodes if not n['success'] and not n['backtrack']]
    backtrack = [n for n in nodes if n['backtrack']]
    
    # Group by exam
    print(f"\nNodes by Exam:")
    exam_counts = {}
    for node in nodes:
        exam = node['exam']
        if exam not in exam_counts:
            exam_counts[exam] = {'total': 0, 'success': 0, 'failed': 0, 'backtrack': 0}
        exam_counts[exam]['total'] += 1
        if node['success'] and not node['backtrack']:
            exam_counts[exam]['success'] += 1
        elif node['backtrack']:
            exam_counts[exam]['backtrack'] += 1
        else:
            exam_counts[exam]['failed'] += 1
    
    for exam, counts in sorted(exam_counts.items()):
        print(f"  {exam}: {counts['total']} attempts ({counts['success']} success, {counts['failed']} failed, {counts['backtrack']} backtrack)")
    
    print(f"\nTotal Search Steps: {len(nodes)}")
    print(f"Successful Nodes: {len(successful)}")
    print(f"Failed Nodes: {len(failed)}")
    print(f"Backtracking Nodes: {len(backtrack)}")
    print("="*60)


# Example usage - will be called from main.py
if __name__ == "__main__":
    # This is just for testing
    from main import TimetableScheduler
    
    scheduler = TimetableScheduler()
    
    # Run simple backtracking
    print("\nRunning Simple Backtracking...")
    solution = scheduler.RecursiveBacktrack()
    simple_nodes = scheduler.tracker.nodes
    
    if solution:
        print("Solution found!")
        print_tree_summary(simple_nodes)
        visualize_search_tree(simple_nodes, "Simple Backtracking", "simple_tree")
    
    # Run improved strategy
    print("\nRunning Improved Strategy...")
    scheduler.tracker.clear()
    solution = scheduler.ImprovedRecursiveBacktrack()
    improved_nodes = scheduler.tracker.nodes
    
    if solution:
        print("Solution found!")
        print_tree_summary(improved_nodes)
        visualize_search_tree(improved_nodes, "Improved Strategy", "improved_tree")