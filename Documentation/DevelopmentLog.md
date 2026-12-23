# Development log

## 2026-12-23 — Prototype setup

- Verified MyProject in Unreal Engine 5.9.0. The default level is Lvl_ThirdPerson.
- Inspected character, camera, input mappings, game mode and prototype interaction assets. No dedicated driving or NPC interaction system was identified.
- Ran CompileAllBlueprints with normal engine access after a restricted startup stalled. All 13 project Blueprints reported successful compilation. The compiler reported zero errors, warnings or failed loads.
- Verified main against BlizzyGaming/BadHistory. Only README.md was committed at inspection time. Added ignore rules and configured Git LFS locally. All 237 asset files and one map were visible to Git.
- No gameplay edits, staging, commits or pushes. No packaged build or interactive play test performed.
- Next check — follow the [controls test](ProjectOverview.md) and record the result before creating a separate prototype map.

## 2026-12-23 — Milestone 1 environment

### What changed

- Created Content/LasVegas/Maps/L_LasVegas_Prototype.umap and 14 M_LV materials in Content/LasVegas/Materials using the Unreal 5.9 Python editor. The original template remains the startup map.
- Built four main blocks on a roughly 400 m street grid with a 510 m desert base. The 24 m Strip intersects 16 m roads. Raised sidewalks, marked crossings, service lanes, five parking lots and the highway support future driving tests.
- Added Lucky Slice Pizza, two casino venues, a hotel, gas station, garage, shops and six bungalows. Added palm shapes, desert rocks, streetlights, signage, afternoon sun and haze. Buildings are solid exterior shells. Lamps and signs are daytime placeholders.
- Added Tools/BuildVegas.py (one-time generator), Tools/BuildNavigation.py (rebuild and save navigation) and Tools/VerifyVegas.py (read-only checks). No scripts need to be run to play. The headless navigation build used a process-only Engine override for NavigationSystemV1, bWaitForAsyncLoadingBeforeBuildingNavigationAutomatically=False, because the commandlet otherwise kept the async load lock. No project settings changed.

### Automated checks

- Reopened the saved map in a separate Unreal process. All 1,044 static mesh actors had meshes and materials. 312 used BlockAll, including roads, sidewalks and buildings. The start had capsule clearance. No missing game assets were reported.
- Recompiled BP_ThirdPersonCharacter, BP_ThirdPersonPlayerController and BP_ThirdPersonGameMode. The original template map hash matched before and after.
- Built and saved a 402 m square navigation mesh. Complete paths from the pizza sidewalk to the casino, hotel, gas station, neighborhood and highway passed again after reload.
- Ran the game without rendering for 91 frames. The template controller possessed the original character at X −16 m, Y −30 m, standing on the sidewalk. Exit code 0.
- Headless logs included editor widget warnings, a crowd manager warning at shutdown and a local MCP listener conflict on port 8000. None prevented play or navigation queries. No port changes needed for gameplay.

### In-editor review still needed

1. Open MyProject.uproject. Press Ctrl+Space and browse to Content → LasVegas → Maps. Double-click L_LasVegas_Prototype and wait for shaders to finish.
2. Choose Play → Selected Viewport with Default Player Start. The pizza sign is behind you. Check WASD, mouse look, Space and camera clearance against the storefront.
3. Cross to Copper Comet, walk to the hotel, circle back through the gas station and residential area, then try the highway. Check curb transitions and solid walls. Press Esc to stop.
4. Press P in the level viewport to toggle green navigation coverage. After any geometry edits use Build → Build Paths and save the map.
5. Check daylight, materials, sign readability and performance. Rendering and hands-on controls were outside the headless test. The desert base ends beyond the road stubs. Stay on the prototype grid.

Next milestone after playtesting — add one driveable period car with entry, exit, braking and a complete street loop. No traffic, NPC behavior, interiors, police or story systems yet.
