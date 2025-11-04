#!/usr/bin/env python3
"""
NovelForge SDK streaming progress example.

This script demonstrates real-time progress updates during novel generation.
"""

import asyncio
from novelforge import NovelForgeClient, StyleConfig


async def main():
    print("NovelForge SDK - Streaming Progress Example")
    print("=" * 60)
    print()

    # Initialize client
    client = NovelForgeClient()

    # Define user prompt
    user_prompt = "A disgraced starship captain must prevent a galactic artifact from falling into the wrong hands"

    print(f"User prompt: {user_prompt}")
    print()

    # Generate concept with streaming
    print("Generating concept (with progress updates)...")
    print("-" * 60)

    concept_data = None
    async for event in client.generate_concept_stream(
        user_prompt=user_prompt,
        project_id="streaming_example",
    ):
        # Print progress
        progress_bar = ""
        if event.progress is not None:
            filled = int(event.progress * 20)
            progress_bar = f" [{'█' * filled}{'░' * (20 - filled)}] {int(event.progress * 100)}%"

        print(f"{event.type:20} | {event.message}{progress_bar}")

        # Save concept when complete
        if event.type == "agent_complete":
            concept_data = event.metadata["result"]["concept"]

    print("-" * 60)
    print()

    # Generate worldcast with streaming
    print("Generating story bible (with progress updates)...")
    print("-" * 60)

    async for event in client.generate_worldcast_stream(
        concept=concept_data,
        project_id="streaming_example",
    ):
        # Print progress
        progress_bar = ""
        if event.progress is not None:
            filled = int(event.progress * 20)
            progress_bar = f" [{'█' * filled}{'░' * (20 - filled)}] {int(event.progress * 100)}%"

        print(f"{event.type:20} | {event.message}{progress_bar}")

    print("-" * 60)
    print()

    print("=" * 60)
    print("✓ Example complete with full streaming!")


if __name__ == "__main__":
    asyncio.run(main())
