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

## 2026-12-23 — Milestone 2, vehicle gameplay

### Launch and controls

Save any open editor work and restart Unreal so the Chaos Vehicles plugin and map settings load. Open MyProject.uproject, then Content → LasVegas → Maps → L_LasVegas_Prototype. Press Play using Default Player Start. Cars appear during play. The first is six meters ahead, by Lucky Slice. Walk toward the left side of the car until “Press F to Enter Vehicle.” appears.

| Key | Action |
| --- | --- |
| F | Enter from the driver's side, or exit when nearly stopped |
| W / S | Accelerate / brake, then hold to reverse |
| A / D | Steer left / right |
| Left Shift | Handbrake |
| Mouse X | Orbit the chase camera horizontally |
| H / L | Horn / toggle headlights |
| R | Recover to a clear road on the prototype grid |
| Esc | End the session |

Stop before exiting. The driver-side capsule sweep falls back to the opposite door when obstructed. A floor trace and character teleport check guard placement. If neither side works, reposition the car or press R and try again. Cars remain where left for the current session. The other two spawn in the hotel lot and in the lot west of the gas station.

### Assets and architecture

- MyProject/MyProject.uproject enables ChaosVehiclesPlugin. MyProject/Config/DefaultEngine.ini selects BP_VegasMode by the L_LasVegas_Prototype map prefix. Windows locked the open map during editing, so this child of the existing third-person mode spawns three cars at BeginPlay. Both map files and the on-foot Blueprints remain unchanged.
- Content/VehicleTemplate contains the installed UE 5.9 vehicle template pawn base, sports car Blueprint, wheel classes, torque curve, input actions and contexts. Content/Vehicles/SportsCar and PhysicsMaterials supply Epic's matching skeletal mesh, physics asset, skeleton, wheel animation, rig and materials. No downloads or C++ modules.
- Content/Vehicles/BP_Silverline inherits BP_VehicleAdvSportsCar. Create a child of Silverline to reuse the interaction logic and adjust handling. Use a matching skeleton, wheel bones, animation Blueprint and physics bodies when changing the model. A static mesh alone cannot drive this simulation.
- The car hides and disables the same character while possessed. Vehicle mapping contexts at priority 10 overlay on-foot mappings, then are removed on exit. F, H and R use controller key checks with release latches. The HUD and door checks target local player 0.
- Content/Vehicles/BP_DriveHUD draws the prompt or a driving panel with measured velocity magnitude in cm/s multiplied by 0.02236936 for MPH, gear (−1 reverse), name and exit reminder. The spring arm checks collision and recenters after idle time.
- Content/Vehicles/Audio has original synthesized Motor, Horn and Skid placeholders. The looping motor changes pitch with RPM. Skid plays on moving handbrake application. Headlights, brake material and a white reverse lamp provide light cues.

### Tuning in the Blueprint editor

Open BP_Silverline, select Vehicle Movement and use Details. Defaults are 1,850 kg, 465 Nm peak torque, 750 RPM idle, 3.23 final drive and a three-speed automatic (2.75, 1.55, 1.00) with automatic reverse. Shifts are set at 4,800/1,650 RPM. Steering input rise/fall rates are 2.0/4.2. The front and rear SportsCar_Wheels Blueprints use 285 spring rate, 0.65 damping ratio, traction control, friction multipliers 3/4 and rear handbraking. Front steering is limited to 34 degrees.

In Class Defaults adjust DoorRadius (165 cm from door point), ExitSpeed (65 cm/s), LookDelay (1.7 seconds), ChaseDistance (580 cm), ChaseHeight (45 cm extra offset) and AllowRecovery. Recovery uses this map's road coordinates with a clearance box. It also triggers at a 245 m radius to reduce the risk of driving off the desert base. An occupied target can prevent recovery. Adapt the coordinates for other maps.

### Verification and limitations

- A headless run on the actual Vegas map selected BP_VegasMode, spawned three cars and assigned BP_DriveHUD. The template map separately loaded BP_ThirdPersonGameMode and its original character. The final editor asset load and Blueprint compile check reported zero errors and warnings.
- Simulated keys in a temporary test copy exercised approach, eligibility clearing, F possession, driving, D steering, handbraking, reverse, moving exit refusal, R repositioning, repeated entry and walking afterward. The same character then entered, drove and exited a second vehicle after a test teleport between lots. Lamp visibility changed and the spring arm measured 580 cm. A wall test forced passenger-side exit and a drive into the pizza facade stopped at the wall. Temporary test assets were removed.
- Manual check still needed. Drive a full loop, try both steering directions, brake with S, reverse, recover an overturned car, check curb behavior and transfer between all three cars. Inspect the prompt, MPH and gear readout, wheel motion, camera orbit and clipping, light appearance and audio balance. Headless tests had no display or sound. No packaged build was tested.
- The sports car is a modern placeholder. A period sedan, detailed audio, animated doors and seated driver are still missing. No traffic, missions, persistent saves or NPC systems were added.
- Next milestone after driving sign-off is a pedestrian greeting that works before and after a drive.

## 2026-12-23 — Silverline steering refinement

The original 34° front limit and a curve that reduced steering immediately above zero made parking turns wide. The 2.0 input rise rate took 0.50 s to reach full input. Squaring that ramp softened the first part of a key press. Chaos reads forward speed in MPH and applies the curve before calculating the two Ackermann wheel angles.

### Settings and tuning locations

| Setting | Before | After |
| --- | --- | --- |
| SportsCar_WheelsFront → Max Steer Angle | 34° | 46° |
| BP_Silverline → Vehicle Movement → Steering Input Rate → Rise Rate | 2.0 | 3.4 |
| Fall Rate | 4.2 | 5.0 |
| Nominal center to full / full to center | 0.50 / 0.24 s | 0.29 / 0.20 s |
| Input response and geometry | Squared, Ackermann | Unchanged |
| Steering Setup → Steering Curve (MPH → fraction) | 0 → 1, 20 → .80, 60 → .40, 120 → .30 | 0 → 1, 10 → 1, 20 → .85, 40 → .48, 60 → .30, 80 → .24, 100 → .20 |

The original curve had duplicate identical keys. The replacement holds full steering through 10 MPH. Above city speeds it tapers more than the initial reference to compensate for greater wheel lock. At 60 MPH the nominal angle scale is 46° × .30 = 13.8°, close to the previous 34° × .40 = 13.6°. Ackermann sets different inner and outer angles. Rear steering stays off. No changes to grip, suspension, drivetrain, controls, character, camera, HUD, audio, lighting or map.

The vehicle asset is Content/Vehicles/BP_Silverline. The front class is Content/VehicleTemplate/Blueprints/SportsCar/SportsCar_WheelsFront. Cars sharing that wheel class inherit the angle limit. For independent tuning, assign a dedicated child wheel class to both front slots of a future vehicle and adjust its own movement curve and rates.

### Headless tests

- On a temporary Vegas map copy, entered the car with F and held D with intermittent throttle at a fixed 60 Hz. Extra throttle was needed to maintain speed with increased lock. Fitted circles to the vehicle mesh origin on level pavement, using full-lock samples between 3.8 and 4.2 MPH. Mean speed was 4.00 MPH in both runs. Radius changed from 5.78 m (95 samples) to 4.06 m (72 samples), about 30% tighter. This measures the path of the vehicle origin, not outside body clearance.
- The tuned car completed over 180° of turning. At an initial 60 MPH a short right-left steering sequence produced under 1° peak body roll without spinning. Reverse steering responded and the handbrake was applied. These tests do not establish stability in every maneuver.
- Saved both original assets through the running editor, then verified the settings from disk and repeated the tests on the actual Silverline class. Front wheel, vehicle and ABP_SportsCar compilation check finished with zero errors or warnings. The existing Wheel Controller animation reads Chaos steering angles. Rendered wheel alignment still needs visual review. Removed temporary test assets.

### Manual review

Start a fresh Play session in L_LasVegas_Prototype. Enter with F. At walking speed try a U-turn, reverse into a marked hotel stall and steer through a service lane. Take a 90° intersection turn at 10–15 MPH and check for curb strikes, tire scrub and wheel clipping. On the highway try brief A/D lane changes and release to center. In an empty lot try a gentle Left Shift handbrake turn. Check the chase camera, speedometer, lights, horn and exit/re-entry. Retune only after comparing the same routes.

## 2026-12-23 — Left Shift handbrake and rear grip

- Changed only the keyboard handbrake binding in VehicleTemplate/Input/IMC_Vehicle_Default. BP_DriveHUD shows Left Shift. BP_Silverline now uses the active Chaos handbrake input for skids, including gamepads. On-foot mappings are unchanged.
- Kept 6,000 Nm rear handbrake torque. SlideBlend ramps in at 7/s and out at 2.6/s. Rear grip on wheels 2 and 3 goes from 4.0 to 2.96 straight or 0.95 at full steering below 1,600 cm/s. The steering-related reduction tapers through 2,900 cm/s. Full restoration takes up to 0.39 s. Front grip and steering remain unchanged.
- Headless 60 Hz trials on a temporary copy of the Vegas map measured about 34 MPH to near rest in 2 seconds. The revised straight stop is longer than the original. A short steering and handbrake pulse increased heading change from 28° to 42°. At about 57 MPH a longer turn reached 28° of sideslip and stayed upright, but ran wide into scenery after release. Space did not trigger the brake. Grip returned to baseline. Final Blueprint and mapping checks passed with zero errors and warnings.
- Start a new Play session. Review the HUD and skid sound, try short Left Shift taps with steering in an open lot and check on-foot controls after exit. Visual feel and sprint behavior were not tested interactively.
