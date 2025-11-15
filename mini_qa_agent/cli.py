"""
Command-line interface for the Q&A agent.
"""
import sys
import argparse
from typing import Optional
from dotenv import load_dotenv

from .agent import QAAgent
from .llm import LLMClient


def print_separator():
    """Print a separator line."""
    print("-" * 80)


def print_result(result: dict, verbose: bool = False):
    """
    Print the agent's result in a formatted way.

    Args:
        result: Result dict from agent.answer()
        verbose: Whether to show detailed information
    """
    print_separator()
    print(f"\nAnswer:\n{result['answer']}\n")

    if verbose:
        print_separator()
        print("Debug Information:")
        print(f"  • Used Wikipedia API: {result['used_api']}")
        print(f"  • Context Retrieved: {result['context_retrieved']}")
        print(f"  • Decision Reasoning: {result['decision_reasoning']}")
    print_separator()


def interactive_mode(agent: QAAgent, verbose: bool = False):
    """
    Run the agent in interactive mode.

    Args:
        agent: The QA agent instance
        verbose: Whether to show detailed information
    """
    print("\n🤖 Mini Q&A Agent - Interactive Mode")
    print("Type 'quit', 'exit', or 'q' to exit")
    print("Type 'clear' to clear the cache")
    print_separator()

    while True:
        try:
            question = input("\n❓ Your question: ").strip()

            if not question:
                continue

            if question.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye!\n")
                break

            if question.lower() == 'clear':
                agent.clear_cache()
                print("✓ Cache cleared")
                continue

            # Get answer
            result = agent.answer(question)
            print_result(result, verbose)

        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")
            if verbose:
                import traceback
                traceback.print_exc()


def single_question_mode(
    agent: QAAgent,
    question: str,
    verbose: bool = False
):
    """
    Answer a single question and exit.

    Args:
        agent: The QA agent instance
        question: The question to answer
        verbose: Whether to show detailed information
    """
    try:
        result = agent.answer(question)
        print_result(result, verbose)
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Mini Q&A Agent - An agentic Q&A system with Wikipedia retrieval",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python -m mini_qa_agent.cli

  # Ask a single question
  python -m mini_qa_agent.cli -q "What is the capital of France?"

  # Use specific provider
  python -m mini_qa_agent.cli --provider openai -q "Who wrote Hamlet?"

  # Verbose output
  python -m mini_qa_agent.cli -v -q "What is quantum computing?"
        """
    )

    parser.add_argument(
        "-q", "--question",
        type=str,
        help="Ask a single question (non-interactive mode)"
    )
    parser.add_argument(
        "-p", "--provider",
        type=str,
        choices=["openai", "anthropic"],
        help="LLM provider to use (auto-detected from env if not specified)"
    )
    parser.add_argument(
        "-m", "--model",
        type=str,
        help="Model name (uses defaults if not specified)"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show detailed information about the agent's process"
    )

    args = parser.parse_args()

    # Load environment variables
    load_dotenv()

    # Initialize agent
    try:
        print("🔧 Initializing agent...")
        llm = LLMClient(provider=args.provider, model=args.model)
        agent = QAAgent(llm_client=llm)
        print(f"✓ Agent ready (Provider: {llm.provider}, Model: {llm.model})\n")
    except Exception as e:
        print(f"❌ Failed to initialize agent: {e}")
        sys.exit(1)

    # Run in appropriate mode
    if args.question:
        single_question_mode(agent, args.question, args.verbose)
    else:
        interactive_mode(agent, args.verbose)


if __name__ == "__main__":
    main()
