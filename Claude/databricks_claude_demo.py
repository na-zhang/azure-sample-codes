"""
Databricks Claude API Demo
This script demonstrates how to use Claude API hosted via Databricks using OpenAI-compatible API.
"""

import os
from dotenv import load_dotenv
from openai import OpenAI
import argparse

# Load environment variables from .env file
load_dotenv()

def call_claude_api(prompt, model="databricks-claude-sonnet-4-5", max_tokens=1024):
    """
    Call Claude API hosted on Databricks using OpenAI-compatible API

    Args:
        prompt (str): The prompt to send to Claude
        model (str): The model to use (default: databricks-claude-sonnet-4-5)
        max_tokens (int): Maximum tokens in the response

    Returns:
        dict: Response from the API
    """
    # Get credentials from environment variables
    databricks_host = os.getenv("DATABRICKS_HOST")
    databricks_token = os.getenv("DATABRICKS_TOKEN")

    if not databricks_host or not databricks_token:
        raise ValueError("Missing required environment variables: DATABRICKS_HOST and DATABRICKS_TOKEN")

    # Create OpenAI client with Databricks endpoint
    # The base_url should be the workspace URL + /serving-endpoints (without model name)
    base_url = f"{databricks_host}/serving-endpoints"

    print(f"Connecting to Databricks at: {base_url}")
    print(f"Using model: {model}")
    print(f"\nPrompt: {prompt}\n")
    print("-" * 80)

    try:
        # Initialize OpenAI client for Databricks
        client = OpenAI(
            api_key=databricks_token,
            base_url=base_url
        )

        # Make the API call using OpenAI-compatible interface
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=max_tokens
        )

        # Extract and display the response
        assistant_message = response.choices[0].message.content
        print(f"\nClaude's Response:\n{assistant_message}\n")
        print("-" * 80)

        return response

    except Exception as e:
        print(f"Error calling Claude API: {e}")
        raise


def main():
    """Main function to run the demo"""
    parser = argparse.ArgumentParser(description="Databricks Claude API Demo")
    parser.add_argument(
        "--prompt",
        type=str,
        default="Solve this math problem: A tennis tournament has 128 players. "
                "Each match eliminates one player. How many matches need to be "
                "played to determine the winner? Explain your reasoning step by step.",
        help="The prompt to send to Claude"
    )
    parser.add_argument(
        "--model",
        type=str,
        default="databricks-claude-sonnet-4-5",
        help="The Claude model to use"
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=1024,
        help="Maximum tokens in the response"
    )

    args = parser.parse_args()

    print("=" * 80)
    print("Databricks Claude API Demo")
    print("=" * 80)

    try:
        result = call_claude_api(
            prompt=args.prompt,
            model=args.model,
            max_tokens=args.max_tokens
        )

        print("\nAPI call completed successfully!")

    except Exception as e:
        print(f"\nError: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
