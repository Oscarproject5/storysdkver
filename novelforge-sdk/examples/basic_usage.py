#!/usr/bin/env python3
"""
Basic NovelForge SDK usage example.

This script demonstrates the simple API for generating a novel concept and world.
"""

import asyncio
from novelforge import NovelForgeClient, StyleConfig


async def main():
    print("NovelForge SDK - Basic Usage Example")
    print("=" * 60)
    print()

    # Initialize client
    client = NovelForgeClient()

    # Define user prompt
    user_prompt = "A memory thief discovers she's been stealing her own past"

    print(f"User prompt: {user_prompt}")
    print()

    # Generate concept
    print("Generating concept...")
    concept_result = await client.generate_concept(
        user_prompt=user_prompt,
        project_id="example_001",
    )

    concept = concept_result["concept"]
    print("\n✓ Concept generated!")
    print(f"  Genre: {concept['genre']}")
    print(f"  Tone: {concept['tone']}")
    print(f"  Tagline: {concept['tagline']}")
    print(f"  Premise: {concept['premise']}")
    print()

    # Generate worldcast
    print("Generating story bible...")
    worldcast_result = await client.generate_worldcast(
        concept=concept,
        project_id="example_001",
    )

    worldcast = worldcast_result["worldcast"]
    print("\n✓ Story bible generated!")
    print(f"  Characters: {len(worldcast['characters'])}")
    print(f"  Locations: {len(worldcast['locations'])}")
    print(f"  Timeline events: {len(worldcast['timeline'])}")
    print()

    # Print character details
    print("Characters:")
    for char in worldcast["characters"]:
        print(f"  - {char['name']} ({char['role']})")
    print()

    # Print locations
    print("Locations:")
    for loc in worldcast["locations"]:
        print(f"  - {loc['name']} ({loc['type']})")
    print()

    # List saved artifacts
    artifacts = await client.list_artifacts("example_001")
    print(f"Saved artifacts: {', '.join(artifacts)}")
    print()

    print("=" * 60)
    print("✓ Example complete!")


if __name__ == "__main__":
    asyncio.run(main())
