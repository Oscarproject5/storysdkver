#!/usr/bin/env python3
"""
Complete NovelForge workflow example.

This script demonstrates the full pipeline from concept to final manuscript
using all 10 specialized agents.
"""

import asyncio
from novelforge import NovelForgeClient, NovelForgeOptions, StyleConfig, RubricConfig


async def main():
    print("NovelForge SDK - Complete Workflow Example")
    print("=" * 80)
    print()

    # Configure style
    style = StyleConfig(
        pov="third_person_limited",
        tense="past",
        tone="dramatic",
        genre="space opera",
        target_length=10000,  # Short for demo (full novel would be 80000+)
        min_scene_length=500,
        max_scene_length=1500,
    )

    # Configure rubric
    rubric = RubricConfig(
        pass_threshold=75.0,  # Slightly lower for demo
        max_revision_loops=2,
    )

    # Initialize client
    options = NovelForgeOptions(
        job_id="complete_workflow_demo",
        style=style,
        rubric=rubric,
        save_intermediate=True,
    )

    client = NovelForgeClient(options=options)

    user_prompt = "A disgraced starship captain must stop a galactic artifact from falling into tyrannical hands"

    print(f"User Prompt: {user_prompt}")
    print("=" * 80)
    print()

    # =========================================================================
    # STAGE 1: CONCEPT GENERATION
    # =========================================================================
    print("STAGE 1: Concept Generation")
    print("-" * 80)

    concept_result = await client.generate_concept(user_prompt=user_prompt)
    concept = concept_result["concept"]

    print(f"✓ Concept Generated")
    print(f"  Genre: {concept['genre']}")
    print(f"  Tone: {concept['tone']}")
    print(f"  Tagline: {concept['tagline']}")
    print(f"  Themes: {', '.join(concept['themes'])}")
    print()

    # =========================================================================
    # STAGE 2: WORLD & CAST BUILDING
    # =========================================================================
    print("STAGE 2: World & Cast Building")
    print("-" * 80)

    worldcast_result = await client.generate_worldcast(concept=concept)
    worldcast = worldcast_result["worldcast"]

    print(f"✓ Story Bible Generated")
    print(f"  Characters: {len(worldcast['characters'])}")
    print(f"  Locations: {len(worldcast['locations'])}")
    print(f"  Timeline Events: {len(worldcast['timeline'])}")
    print(f"  World Rules: {len(worldcast['world_rules'])}")
    print()

    # =========================================================================
    # STAGE 3: PLOT ARCHITECTURE
    # =========================================================================
    print("STAGE 3: Plot Architecture")
    print("-" * 80)

    plot_result = await client.plotarchitect_agent.execute({
        "concept": concept,
        "worldcast": worldcast,
        "style_config": style,
    })
    plot = plot_result["plot"]

    # Save plot
    await client.storage.save_artifact(
        project_id=options.job_id,
        key="plot",
        data=plot,
        artifact_type="json",
    )

    print(f"✓ Plot Outline Generated")
    print(f"  Total Chapters: {plot['total_chapters']}")
    print(f"  Plot Beats: {len(plot['beats'])}")
    print(f"  Acts: {plot['acts']}")
    print()

    # =========================================================================
    # STAGE 4: SCENE PLANNING
    # =========================================================================
    print("STAGE 4: Scene Planning")
    print("-" * 80)

    scenes_result = await client.sceneplanner_agent.execute({
        "plot": plot,
        "worldcast": worldcast,
        "style_config": style,
    })
    scene_plan = scenes_result["scenes"]

    # Save scenes
    await client.storage.save_artifact(
        project_id=options.job_id,
        key="scenes",
        data=scene_plan,
        artifact_type="json",
    )

    print(f"✓ Scene Plan Generated")
    print(f"  Total Scenes: {len(scene_plan['scenes'])}")
    print(f"  Estimated Words: {scene_plan.get('estimated_total_words', 'N/A')}")
    print()

    # =========================================================================
    # STAGE 5-9: SCENE PROCESSING (demonstrate with first 2 scenes)
    # =========================================================================
    print("STAGES 5-9: Scene Processing (Draft → Continuity → Edit → Sensitivity → Grade)")
    print("-" * 80)
    print()

    # Process first 2 scenes as demonstration
    processed_scenes = []
    for i, scene_card in enumerate(scene_plan["scenes"][:2], 1):
        scene_id = scene_card["scene_id"]
        print(f"Processing Scene {i}/2: {scene_id}")
        print("  " + "─" * 76)

        revision_count = 0
        max_revisions = rubric.max_revision_loops

        while revision_count <= max_revisions:
            # 5a. DRAFT
            print(f"  [{scene_id}] Drafting...")
            draft_result = await client.draft_agent.execute({
                "scene_card": scene_card,
                "worldcast": worldcast,
                "style_config": style,
            })

            print(f"  ✓ Draft complete ({draft_result['word_count']} words)")

            # 5b. CONTINUITY CHECK
            print(f"  [{scene_id}] Checking continuity...")
            continuity_result = await client.continuity_agent.execute({
                "scene_content": draft_result["content"],
                "scene_card": scene_card,
                "worldcast": worldcast,
            })

            continuity_issues = len(continuity_result["validation_report"]["issues"])
            print(f"  ✓ Continuity check ({continuity_issues} issues found)")

            # 5c. EDIT
            print(f"  [{scene_id}] Line editing...")
            edited_result = await client.lineeditor_agent.execute({
                "scene_content": draft_result["content"],
                "scene_card": scene_card,
                "continuity_report": continuity_result["validation_report"],
                "style_config": style,
            })

            print(f"  ✓ Editing complete ({edited_result['word_count']} words)")

            # 5d. SENSITIVITY CHECK
            print(f"  [{scene_id}] Checking style compliance...")
            sensitivity_result = await client.sensitivity_agent.execute({
                "scene_content": edited_result["content"],
                "style_config": style,
            })

            sensitivity_issues = len(sensitivity_result["validation_report"]["issues"])
            print(f"  ✓ Style check ({sensitivity_issues} issues found)")

            # 5e. GRADE
            print(f"  [{scene_id}] Grading quality...")
            grade_result = await client.grader_agent.execute({
                "scene_content": edited_result["content"],
                "scene_card": scene_card,
                "rubric_config": rubric,
                "continuity_report": continuity_result["validation_report"],
                "sensitivity_report": sensitivity_result["validation_report"],
            })

            grade_report = grade_result["grade_report"]
            score = grade_report["total_score"]
            passed = grade_report["passed"]

            print(f"  ✓ Grade: {score:.1f}/100 ({'PASSED' if passed else 'FAILED'})")

            # 5f. REVISION DECISION
            if passed:
                print(f"  ✓ Scene {scene_id} approved!")
                # Save final version
                await client.storage.save_artifact(
                    project_id=options.job_id,
                    key=f"{scene_id}_final",
                    data=edited_result["content"],
                    artifact_type="markdown",
                )
                processed_scenes.append({
                    "scene_id": scene_id,
                    "content": edited_result["content"],
                })
                break
            elif revision_count < max_revisions:
                revision_count += 1
                print(f"  ⟳ Revision {revision_count}/{max_revisions} - retrying...")
            else:
                print(f"  ⚠ Max revisions reached - accepting scene with score {score:.1f}")
                processed_scenes.append({
                    "scene_id": scene_id,
                    "content": edited_result["content"],
                })
                break

        print()

    # =========================================================================
    # STAGE 10: PACKAGING
    # =========================================================================
    print("STAGE 10: Final Packaging")
    print("-" * 80)

    package_result = await client.packager_agent.execute({
        "concept": concept,
        "worldcast": worldcast,
        "scene_files": processed_scenes,
        "style_config": style,
    })

    manuscript = package_result["manuscript"]
    metadata = package_result["metadata"]
    story_bible = package_result["story_bible"]

    # Save final outputs
    await client.storage.save_artifact(
        project_id=options.job_id,
        key="manuscript",
        data=manuscript,
        artifact_type="markdown",
    )

    await client.storage.save_artifact(
        project_id=options.job_id,
        key="metadata",
        data=metadata,
        artifact_type="json",
    )

    await client.storage.save_artifact(
        project_id=options.job_id,
        key="story_bible",
        data=story_bible,
        artifact_type="markdown",
    )

    print(f"✓ Manuscript Compiled")
    print(f"  Title: {metadata['title']}")
    print(f"  Total Words: {metadata['word_count']}")
    print(f"  Chapters: {metadata['chapter_count']}")
    print(f"  Scenes: {metadata['scene_count']}")
    print()

    # =========================================================================
    # COMPLETE
    # =========================================================================
    print("=" * 80)
    print("✓ WORKFLOW COMPLETE!")
    print("=" * 80)
    print()
    print("Generated Artifacts:")
    artifacts = await client.list_artifacts(options.job_id)
    for artifact in sorted(artifacts):
        print(f"  - {artifact}")
    print()
    print(f"Manuscript location: ./artifacts/{options.job_id}/manuscript.md")
    print()


if __name__ == "__main__":
    asyncio.run(main())
