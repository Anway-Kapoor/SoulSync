#!/usr/bin/env python
"""
RAG Evaluation Script
=====================

Evaluates the RAG pipeline using multiple metrics and generates
visualization graphs to show system performance.

Metrics evaluated:
1. Context Relevance Score
2. Answer Faithfulness Score
3. Retrieval Precision
4. Response Latency (total, retrieval, LLM generation)

Usage:
    python evaluate_rag.py
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# Ensure src is in path
sys.path.insert(0, str(Path(__file__).parent))

from src.pipeline import ProductionRAGPipeline
from src.config import Config
from src.metrics import MetricsCalculator, RAGMetrics, aggregate_metrics

# Try to import matplotlib
try:
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')  # Use non-interactive backend
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("Warning: matplotlib not installed. Graphs will not be generated.")
    print("Install with: pip install matplotlib")

import numpy as np


# Test queries for evaluation
TEST_QUERIES = [
    "How can I manage my anxiety?",
    "What are the symptoms of depression?",
    "I'm feeling stressed at work, what can I do?",
    "How does mindfulness help with mental health?",
    "What are some good sleep hygiene practices?",
    "When should I seek professional help for mental health?",
    "What is cognitive behavioral therapy?",
    "How can I build better social connections?",
]


def run_evaluation(pipeline: ProductionRAGPipeline) -> list:
    """
    Run evaluation queries through the pipeline and collect metrics.
    
    Args:
        pipeline: Initialized RAG pipeline
        
    Returns:
        List of tuples (query, response, metrics)
    """
    calculator = MetricsCalculator()
    results = []
    
    print("\n" + "=" * 60)
    print("Running RAG Evaluation")
    print("=" * 60)
    
    for i, query in enumerate(TEST_QUERIES, 1):
        print(f"\n[{i}/{len(TEST_QUERIES)}] Query: {query[:50]}...")
        
        try:
            # Run query through pipeline
            response, metadata = pipeline.query(query)
            
            # Extract data for metrics
            retrieved_texts = metadata.get("retrieved_texts", [])
            retrieval_scores = metadata.get("retrieval_scores", [])
            context = metadata.get("context", "")
            retrieval_time = metadata.get("retrieval_time_ms", 0.0)
            llm_time = metadata.get("llm_generation_time_ms", 0.0)
            total_time = metadata.get("total_time_ms", 0.0)
            
            # Calculate metrics
            metrics = calculator.calculate_all_metrics(
                query=query,
                retrieved_texts=retrieved_texts,
                generated_answer=response,
                context=context,
                retrieval_scores=retrieval_scores,
                retrieval_time_ms=retrieval_time,
                llm_generation_time_ms=llm_time,
                total_time_ms=total_time
            )
            
            results.append({
                "query": query,
                "response": response[:200] + "..." if len(response) > 200 else response,
                "metrics": metrics.to_dict()
            })
            
            print(f"    Context Relevance: {metrics.context_relevance:.3f}")
            print(f"    Answer Faithfulness: {metrics.answer_faithfulness:.3f}")
            print(f"    Retrieval Precision: {metrics.retrieval_precision:.3f}")
            print(f"    Total Time: {metrics.total_time_ms:.1f}ms")
            
        except Exception as e:
            print(f"    Error: {e}")
            results.append({
                "query": query,
                "response": None,
                "metrics": None,
                "error": str(e)
            })
    
    return results


def generate_visualizations(results: list, output_dir: Path):
    """
    Generate visualization graphs from evaluation results.
    
    Args:
        results: List of evaluation results
        output_dir: Directory to save graphs
    """
    if not MATPLOTLIB_AVAILABLE:
        print("\nSkipping visualization (matplotlib not available)")
        return
    
    # Filter successful results
    valid_results = [r for r in results if r.get("metrics") is not None]
    if not valid_results:
        print("\nNo valid results to visualize")
        return
    
    # Extract metrics data
    queries = [r["query"][:30] + "..." for r in valid_results]
    context_relevance = [r["metrics"]["context_relevance"] for r in valid_results]
    answer_faithfulness = [r["metrics"]["answer_faithfulness"] for r in valid_results]
    retrieval_precision = [r["metrics"]["retrieval_precision"] for r in valid_results]
    total_times = [r["metrics"]["total_time_ms"] for r in valid_results]
    retrieval_times = [r["metrics"]["retrieval_time_ms"] for r in valid_results]
    llm_times = [r["metrics"]["llm_generation_time_ms"] for r in valid_results]
    
    # Set up style
    plt.style.use('seaborn-v0_8-darkgrid')
    
    # 1. Bar Chart - Average Metrics Overview
    fig, ax = plt.subplots(figsize=(10, 6))
    metrics_names = ['Context\nRelevance', 'Answer\nFaithfulness', 'Retrieval\nPrecision']
    avg_values = [
        np.mean(context_relevance),
        np.mean(answer_faithfulness),
        np.mean(retrieval_precision)
    ]
    colors = ['#4CAF50', '#2196F3', '#FF9800']
    bars = ax.bar(metrics_names, avg_values, color=colors, edgecolor='white', linewidth=1.5)
    ax.set_ylim(0, 1)
    ax.set_ylabel('Score (0-1)', fontsize=12)
    ax.set_title('RAG Metrics Overview - Average Scores', fontsize=14, fontweight='bold')
    
    # Add value labels on bars
    for bar, val in zip(bars, avg_values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                f'{val:.3f}', ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(output_dir / 'metrics_overview.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Saved metrics_overview.png")
    
    # 2. Line Chart - Latency Breakdown
    fig, ax = plt.subplots(figsize=(12, 6))
    x = range(len(valid_results))
    ax.plot(x, retrieval_times, 'o-', label='Retrieval', color='#4CAF50', linewidth=2, markersize=8)
    ax.plot(x, llm_times, 's-', label='LLM Generation', color='#2196F3', linewidth=2, markersize=8)
    ax.plot(x, total_times, '^-', label='Total', color='#FF5722', linewidth=2, markersize=8)
    ax.set_xlabel('Query Index', fontsize=12)
    ax.set_ylabel('Time (ms)', fontsize=12)
    ax.set_title('Latency Breakdown by Query', fontsize=14, fontweight='bold')
    ax.legend(loc='upper right', fontsize=10)
    ax.set_xticks(x)
    ax.set_xticklabels([f'Q{i+1}' for i in x])
    plt.tight_layout()
    plt.savefig(output_dir / 'latency_breakdown.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Saved latency_breakdown.png")
    
    # 3. Scatter Plot - Context Relevance vs Answer Faithfulness
    fig, ax = plt.subplots(figsize=(8, 8))
    scatter = ax.scatter(context_relevance, answer_faithfulness, 
                         c=retrieval_precision, cmap='viridis',
                         s=150, edgecolors='white', linewidth=1.5)
    ax.set_xlabel('Context Relevance', fontsize=12)
    ax.set_ylabel('Answer Faithfulness', fontsize=12)
    ax.set_title('Context Relevance vs Answer Faithfulness\n(color = Retrieval Precision)', 
                 fontsize=14, fontweight='bold')
    ax.set_xlim(0, 1.05)
    ax.set_ylim(0, 1.05)
    cbar = plt.colorbar(scatter)
    cbar.set_label('Retrieval Precision', fontsize=10)
    
    # Add trend line
    if len(context_relevance) > 1:
        z = np.polyfit(context_relevance, answer_faithfulness, 1)
        p = np.poly1d(z)
        x_line = np.linspace(0, 1, 100)
        ax.plot(x_line, p(x_line), '--', color='gray', alpha=0.7, label='Trend')
    
    plt.tight_layout()
    plt.savefig(output_dir / 'relevance_faithfulness.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Saved relevance_faithfulness.png")
    
    # 4. Box Plot - Retrieval Score Distribution
    fig, ax = plt.subplots(figsize=(10, 6))
    all_retrieval_scores = [r["metrics"]["retrieval_scores"] for r in valid_results]
    
    # Create box plot
    bp = ax.boxplot(all_retrieval_scores, labels=[f'Q{i+1}' for i in range(len(valid_results))],
                    patch_artist=True)
    
    # Color the boxes
    colors_box = plt.cm.viridis(np.linspace(0.3, 0.9, len(valid_results)))
    for patch, color in zip(bp['boxes'], colors_box):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    
    ax.axhline(y=0.5, color='red', linestyle='--', linewidth=1.5, label='Precision Threshold (0.5)')
    ax.set_xlabel('Query', fontsize=12)
    ax.set_ylabel('Retrieval Score', fontsize=12)
    ax.set_title('Retrieval Score Distribution per Query', fontsize=14, fontweight='bold')
    ax.legend(loc='lower right')
    plt.tight_layout()
    plt.savefig(output_dir / 'retrieval_distribution.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Saved retrieval_distribution.png")


def main():
    """Run the RAG evaluation."""
    print("\n" + "=" * 60)
    print("  RAG Performance Evaluation Tool")
    print("=" * 60)
    
    # Create output directory
    output_dir = Path("metrics_output")
    output_dir.mkdir(exist_ok=True)
    
    # Initialize pipeline
    print("\nInitializing RAG pipeline...")
    try:
        config = Config()
        pipeline = ProductionRAGPipeline(config, enable_logging=False)
        
        # Primary: Load from PubMed API (real data)
        try:
            print("Fetching knowledge base from PubMed API...")
            num_indexed = pipeline.ingest_and_index("api", source_type="api")
            print(f"✓ Knowledge base loaded from PubMed API ({num_indexed} chunks)")
        except Exception as api_err:
            print(f"⚠ API fetch failed ({api_err}), falling back to JSON...")
            kb_path = Path("data/knowledge_base.json")
            if kb_path.exists():
                print("Loading knowledge base from JSON...")
                pipeline.ingest_and_index(str(kb_path))
            else:
                print("Warning: No knowledge base found")
                print("Using minimal sample data...")
                pipeline.add_knowledge(
                    "Anxiety management techniques include deep breathing, mindfulness, and exercise.",
                    {"source": "sample", "topic": "anxiety"}
                )
        
        print("✓ Pipeline ready")
        
    except Exception as e:
        print(f"\n❌ Failed to initialize pipeline: {e}")
        print("\nPlease ensure:")
        print("  1. GEMINI_API_KEY is set in .env file")
        print("  2. All dependencies are installed")
        return
    
    # Run evaluation
    results = run_evaluation(pipeline)
    
    # Calculate aggregate metrics
    valid_metrics = [
        RAGMetrics(**r["metrics"]) 
        for r in results 
        if r.get("metrics") is not None
    ]
    
    if valid_metrics:
        aggregated = aggregate_metrics(valid_metrics)
        
        print("\n" + "=" * 60)
        print("AGGREGATE METRICS SUMMARY")
        print("=" * 60)
        print(f"\nContext Relevance:    {aggregated['context_relevance']['mean']:.3f} ± {aggregated['context_relevance']['std']:.3f}")
        print(f"Answer Faithfulness:  {aggregated['answer_faithfulness']['mean']:.3f} ± {aggregated['answer_faithfulness']['std']:.3f}")
        print(f"Retrieval Precision:  {aggregated['retrieval_precision']['mean']:.3f} ± {aggregated['retrieval_precision']['std']:.3f}")
        print(f"\nAvg Total Latency:    {aggregated['latency']['avg_total_ms']:.1f}ms")
        print(f"Avg Retrieval Time:   {aggregated['latency']['avg_retrieval_ms']:.1f}ms")
        print(f"Avg LLM Gen Time:     {aggregated['latency']['avg_llm_ms']:.1f}ms")
    
    # Generate visualizations
    print("\n" + "-" * 40)
    print("Generating visualization graphs...")
    generate_visualizations(results, output_dir)
    
    # Save results to JSON
    output_data = {
        "timestamp": datetime.now().isoformat(),
        "num_queries": len(TEST_QUERIES),
        "results": results,
        "aggregate": aggregated if valid_metrics else None
    }
    
    results_file = output_dir / "results.json"
    with open(results_file, 'w') as f:
        json.dump(output_data, f, indent=2)
    print(f"  ✓ Saved results.json")
    
    print("\n" + "=" * 60)
    print(f"Evaluation complete! Results saved to: {output_dir.absolute()}")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nEvaluation interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
