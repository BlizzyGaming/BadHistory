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
| Mouse X / Mouse Y | Orbit the chase camera horizontally and vertically |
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

## 2026-12-23 — Milestone 5, pedestrians and NPC interactions

### What changed

- Kept the existing character, camera, input, vehicle and prototype map systems. `L_LasVegas_Prototype` now uses `BP_CityMode`, a child of `BP_VegasMode`, so the three Silverline cars still spawn. `BP_CityMode` also spawns `BP_Population`. `BP_StreetHUD` draws the talk prompt and greeting on top of the driving HUD.
- Added civilian pedestrians in Content/Pedestrians: `BP_Pedestrian`, `BP_WalkRoute` and `BP_Population`. Walkers use the existing mannequin meshes and unarmed animation Blueprint, random Quinn or Manny bodies, paint tint, walk pace from 108 to 172 cm/s, and one of four greeting personalities. `NpcRole` is 0 for civilians so later mission characters can reuse the same pawn.
- Routes cover the Strip sidewalks and nearby district sidewalks. Each route keeps at most one resident. Spawn requires a navigation projection, at least 950 cm from the player, and either more than 3,400 cm away or outside the camera view. Distant unrendered residents beyond the cull range are removed.
- Pedestrians walk between route ends, pause, and recover if they stop making progress. RVO avoidance is enabled. Mesh animation ticks only while rendered. A standing pedestrian within 420 cm looks toward the player on foot.
- On foot, the nearest visible pedestrian within 270 cm shows “Press E to Talk”. E starts a short personality line, stops that walker and turns them toward the player. A second E during the same conversation is ignored. The conversation ends after 4.25 seconds, if the player walks beyond 395 cm, or if a vehicle impact interrupts it. Talking is unavailable while driving.
- Pedestrians step aside when the player walks into them, when a driven car approaches, when the horn sounds within 1,550 cm, and when a car hits or brakes hard nearby.

### Tuning

Open the Blueprint class defaults:

| Asset | Setting | Default |
| --- | --- | --- |
| BP_Pedestrian | PauseMin / PauseMax | 1.6 / 7.0 s |
| BP_Pedestrian | LookRange | 420 cm |
| BP_WalkRoute | MinSpawnDistance | 950 cm |
| BP_WalkRoute | ViewSpawnDistance | 3,400 cm |
| BP_Population | PromptRange | 270 cm |
| BP_Population | TalkDuration | 4.25 s |
| BP_Population | TalkLeaveRange | 395 cm |
| BP_Population | StripCount / DistrictCount | 16 / 12 |

### Automated checks

- Compiled the pedestrian, vehicle and third-person Blueprints in the open editor. Defaults matched the table above. Mesh tick was `ONLY_TICK_POSE_WHEN_RENDERED` and RVO avoidance was on.
- Rechecked prototype navigation. Nine of the original ten sidewalk queries succeeded. The east-side query from `(1600, -3600, 13)` to `(1600, -1500, 13)` failed because that sample height missed the mesh. Nearby queries at Z 111, including `(1600, -3500)` to `(1600, -1600)` and `(1650, -3600)` to `(1650, -1800)`, succeeded. Play sessions spawned and moved pedestrians on the east sidewalk.
- Headless play on a temporary prototype copy spawned 24 pedestrians, later 25. Walk paces and personalities varied. Some walkers were moving and some were standing. The nearest route to the player start stayed empty while the player stood there. WASD moved the character. F entered and exited a Silverline.
- A follow-up headless run teleported the player next to a spawned pedestrian. The caption became “Press E to Talk”, E started “Take a hike, wise guy.”, Talking became true, and a second E left the same line in place. Teleporting away cleared Talking. Walking into a pedestrian set reaction code 1. Entering the car cleared the talk caption. A moving car near pedestrians set reaction code 4.
- A stopped-car horn test set reaction code 2 on nearby pedestrians. After exit, the prompt returned and E started “They put a new sign up at the Comet.”
- `L_LasVegas_Prototype` loaded `BP_CityMode_C`. `Lvl_ThirdPerson` loaded `BP_ThirdPersonGameMode_C`. The prototype map file was not rewritten. Temporary playtest maps were removed.
- Headless runs could not bind MCP port 8000 because the editor already owned it. Gameplay still ran. No rendered play, audio check or packaged build was performed.

### Manual review still needed

1. Open `L_LasVegas_Prototype` and press Play. Confirm pedestrians appear on sidewalks rather than directly in front of the camera, then walk the Strip and watch walking, pauses and avoidance.
2. Approach a walker until “Press E to Talk” appears. Press E, read the line, press E again, then walk away. Repeat with a second pedestrian.
3. Enter a car, confirm the talk prompt stays hidden, honk near walkers, drive past them, park, exit and talk again.
4. Check mannequin animation, look-at, caption placement, and that the original third-person map still plays with the old game mode.
5. Vehicle handling review from earlier milestones is still open.

### User-reported gameplay testing

The user later reported that Milestone 5 was implemented and gameplay tested. The request did not include separate notes on animation, look-at, HUD placement or crowd feel. Those visual items remain unrecorded here.

Next milestone after that report: civilian traffic and AI driving. Combat, police, missions and story scenes stay out of scope.

## 2026-12-23 — Milestone 6, civilian traffic and AI driving

### What changed

- Kept the existing character, camera, input, vehicle, pedestrian and prototype map systems. `L_LasVegas_Prototype` still uses `BP_CityMode`. That mode now also spawns `BP_TrafficManager` at play start. Parked `BP_Silverline` cars remain the enterable vehicles. Traffic cars inherit `BP_VehicleAdvSportsCar` and do not auto-possess the player.
- Added Content/Traffic: `BP_TrafficLane`, `BP_TrafficLight`, `BP_StopSign`, `BP_TrafficCar` and `BP_TrafficManager`. The manager builds a runtime lane graph for the current 3-by-3 road grid: 48 directed lanes, right-hand offsets, Strip lights at the three Strip intersections, and stop signs at the six avenue intersections. Each intersection lane can continue straight or turn. Dead-end stubs U-turn. `VehicleRole` is 0 so later police, taxi or mission cars can reuse the same driving pawn.
- Traffic cars use Chaos throttle, brake and steering. Personalities 0–3 map to cautious, normal, impatient and aggressive cruise speeds, following gaps and horn patience. Paint tint and Quinn or Manny driver meshes vary when those assets allow it. Only the existing sports-car model was available.
- Cars slow for turns and intersection approaches, stop on red, creep on yellow, stop at stop signs, follow the car ahead, yield at crossings when a pedestrian is nearby, honk after waiting, reverse or recover if stuck, and despawn if overturned or stuck out of view. Distant cars tick less often.
- Pedestrians reuse reaction codes 2, 3 and 4 for AI horns, approaching cars and nearby impacts, then use the existing step-aside movement. Conversations stay on the Milestone 5 path.
- No paid assets or plugins were added. Traffic lights are sphere placeholders and stop signs are cube placeholders because the prototype had no existing signal assets.

### Tuning

Open the Blueprint class defaults:

| Asset | Setting | Default |
| --- | --- | --- |
| BP_TrafficManager | MaxActive / TargetCount | 20 / 18 |
| BP_TrafficManager | MinSpawnDistance | 4,200 cm |
| BP_TrafficManager | ViewSpawnDistance | 6,800 cm |
| BP_TrafficManager | CullRange | 17,500 cm |
| BP_TrafficManager | SpawnHeight | 68 cm |
| BP_TrafficLight | CycleNS / CycleEW | 8.0 / 8.0 s |
| BP_TrafficCar | Personality cruise speeds | 760 / 940 / 1,120 / 1,280 cm/s |

Spawn prefers Strip and nearby lanes, stays outside the minimum distance, and skips points in front of the camera unless they are beyond the view distance. A raised sphere trace rejects occupied spawn points. Cars beyond the cull range and not recently rendered are removed.

To extend the city, add lane actors or regenerate the manager graph from an updated road table, then connect `Next0`–`Next2`. Keep right-hand offsets and intersection insets.

### Automated checks

- Compiled the traffic, pedestrian, vehicle and third-person Blueprints in the open editor. All reported success. Manager defaults matched the table above. Traffic cars had player and AI auto-possess disabled. `BP_CityMode` still spawned population and now also spawned the traffic manager. The pedestrian graph still contained the traffic reaction path.
- Offline lane-table checks found 48 lanes, no missing exits, straight and turn connections at the 36 intersection approaches, and U-turns on the 12 dead-end stubs. An earlier 1,800 cm connection radius missed the 2,300 cm straight exits; the saved graph uses 2,500 cm.
- Headless play on a temporary prototype copy spawned 18 cars, 3 lights, 6 stop signs, 3 Silverlines and the existing pedestrians. Personalities and cruise speeds varied. Active count stayed 18. One car continued north on the Strip from lane 8 onto lane 10. Another car turned from the eastbound Y −12,400 street onto the southbound east avenue. Lights advanced from phase 0 to phase 2. Pedestrians set reaction codes 3 and 2 while the player remained on foot. The three Silverlines stayed present. The player pawn stayed `BP_ThirdPersonCharacter`. Two traffic spawn attempts failed collision checks and the manager kept the target count. No Blueprint runtime errors were logged.
- Headless Delay nodes did not wait, so the scripted stand-in-lane, F enter, H horn and drive steps were not a reliable interaction test. Yellow phases were not captured in the samples. Stop-sign holds, player obstruction, player horn response, collision recovery, stuck recovery, rendered driving, audio and a packaged build were not verified. Temporary playtest maps were removed. The prototype map had no leftover probe actor.

### Manual review still needed

1. Open `L_LasVegas_Prototype` and press Play. Confirm cars appear away from the camera, stay in lanes, and do not spawn inside other cars or buildings.
2. Watch a Strip light cycle. Confirm cars stop on red, wait or creep on yellow, and proceed on green when the intersection is clear. Watch an avenue stop sign for a full stop.
3. Stand in a lane and confirm nearby cars slow or stop, then honk if blocked. Drive a Silverline, brake in front of traffic, and honk with H.
4. Walk near a crossing and confirm cars yield and pedestrians still step aside, talk with E, and keep sidewalk routes.
5. Check driver meshes, placeholder lights and signs, traffic density, and that the original third-person map still plays with the old game mode.
6. Vehicle handling review from earlier milestones is still open.

Known limits: only the modern sports-car placeholder exists; lights and signs are simple shapes; cars stop and recover rather than overtaking; edge lanes U-turn. Police, pursuits, taxis, parked traffic, theft and wanted responses are not in this milestone.

Next milestone after this review: only after the traffic pass is accepted. Do not start Milestone 7 without approval.

## 2026-12-23 — Milestone 6 animation and seating bug fixes

### Bugs

Manual gameplay found two visual failures after civilian traffic was added.

1. AI drivers stood upright and stuck through the roofs of moving traffic cars.
2. Pedestrians slid across the sidewalks with no walk cycle.

### Root causes

- `BP_TrafficCar` spawned a mannequin mesh at `(18, -32, 62)` with scale `0.72`, no seat rotation, no collision disable, and no animation. The mesh stayed in the default standing pose, so the head sat well above the sports-car roof at Z 121.
- The player vehicle path hides the character, so there was no existing seated driver to copy. The project and engine content had no sit or drive animation.
- Pedestrians already used `ABP_Unarmed`. That Animation Blueprint sets `ShouldMove` only when ground speed is above a threshold **and** current acceleration is non-zero. AI `MoveToLocation` produced matching velocity, but the acceleration check left `ShouldMove` false, so the idle state played while the capsule moved. BeginPlay also swapped some meshes to Quinn without reinitializing the Animation Blueprint. Mesh tick was `ONLY_TICK_POSE_WHEN_RENDERED` with update-rate optimizations on.

### What changed

- Added `Content/Traffic/MM_DriverSit`, a seated placeholder baked from `MM_Idle` on `SK_Mannequin`. No paid assets or plugins were added.
- Traffic cars now attach a visible driver to the vehicle mesh, face yaw `-90`, use `SeatOffset` `(18, -36, 6)`, `SeatScale` `0.92`, disable driver collision, and loop the sit pose in single-node animation mode. Seat values are instance-editable for later vehicle models.
- Added `Content/Pedestrians/ABP_NPCLocomotion`, duplicated from `ABP_Unarmed`. It still reads character velocity and uses `BS_Idle_Walk_Run`, but `ShouldMove` is true when ground speed exceeds 8 cm/s. Walk, jog and idle samples stay on the existing blend space, so playback follows actual speed.
- Pedestrian BeginPlay reassigns Animation Blueprint mode and `ABP_NPCLocomotion` after the Quinn mesh swap. Nearby meshes now always tick pose and refresh bones, with update-rate optimizations off.
- Player `ABP_Unarmed`, Silverline entry, pedestrian talk and traffic graphs were otherwise left in place.

### Testing

Editor Play on `L_LasVegas_Prototype` with `BP_CityMode`:

- 16 sampled traffic cars all had a driver at the seat offset, yaw `-90`, scale `0.92`, no collision, and the sit clip playing. Driver heads sat about 106 cm above the car origin, below the 121 cm roof. Cars were moving, including one near 965 cm/s, and the drivers stayed attached.
- A side-window screenshot showed a mannequin inside the cabin and no standing figure through the roof. A later street screenshot showed no roof-standing drivers on nearby cars.
- 25 pedestrians all ran `ABP_NPCLocomotion`. Ground speed matched actor speed. `ShouldMove` matched idle versus moving for every sampled walker. Quinn and Manny both kept the NPC Animation Blueprint after spawn.
- Actor-space left-foot positions stayed still on idle pedestrians and changed on walking pedestrians. A sidewalk screenshot showed two walkers in stride poses rather than a standing slide.
- Flee reactions reached 510 cm/s with `ShouldMove` true and matching ground speed. After the flee ended, speed and `ShouldMove` returned to idle. Reaction codes 1, 2 and 3 still appeared. Active traffic returned to 18 cars and the three Silverlines stayed present. The player pawn stayed `BP_ThirdPersonCharacter` with `ABP_Unarmed`.
- The listed traffic, pedestrian, vehicle and third-person Blueprints compiled after Play. The prototype map was not dirtied.

Not repeated in this Play session: E conversation, Silverline enter/exit/drive, and `Lvl_ThirdPerson`. No packaged build.

### Known issues and manual steps

- `MM_DriverSit` is a generated placeholder pose, not a licensed driving animation. Hands and knees can still clip the cabin. Tinted glass makes the driver hard to see from some angles.
- Only the sports-car placeholder exists. If a later car needs a different seat, edit `SeatOffset`, `SeatRotation` and `SeatScale` on `BP_TrafficCar`.
- A dedicated sit/drive clip can replace `MM_DriverSit` later without changing the seat attachment.
- Manual review of talk, vehicle entry, original-map play, and longer traffic driving is still open.

Do not start Milestone 7 without approval. No commit or push was made.

## 2026-12-23 — Milestone 6 final camera and sphere bug fixes

### Bugs

Manual gameplay found two remaining issues after the seating and animation pass.

1. After entering a vehicle, the chase camera could orbit left and right but could not look up or down.
2. Random gray spheres floated around the city during normal play.

### Root causes

- Vehicle look used `IA_LookAround`, an Axis1D action. `IMC_Vehicle_MouseLook` mapped only Mouse X, and `IMC_Vehicle_Default` mapped only Gamepad Right X. `BP_VehicleAdvPawnBase` applied that value as spring-arm yaw only. Mouse Y was never bound while the vehicle mapping contexts were active. Recent traffic and NPC changes did not edit those camera graphs. This was a pre-existing vehicle-template limit.
- `BP_TrafficLight` spawned an unmaterialed `/Engine/BasicShapes/Sphere` at Z 420. `BP_TrafficManager` placed three of those lights at the Strip intersections. The level's other sphere meshes already had materials. Lanes, walk routes, and stop signs were not the gray spheres.

### What changed

- Added `Content/VehicleTemplate/Input/Actions/IA_LookPitch`. Mapped Mouse Y in `IMC_Vehicle_MouseLook` and Gamepad Right Y in `IMC_Vehicle_Default`.
- `BP_VehicleAdvPawnBase` now pitches the existing `BackSpringArm` from `IA_LookPitch`, clamps pitch with `LookPitchMin` `-35` and `LookPitchMax` `25`, and interpolates pitch back to the chase angle after idle. Horizontal yaw, spring-arm collision, camera lag, and Silverline chase distance were left in place. Pitch input is inverted so look-up raises the view.
- `BP_Silverline` still delays camera recenter from mouse delta, and now also delays recenter while Gamepad Right X or Y is held.
- Traffic lights still spawn the sphere component for optional debug viewing, but `DebugVisuals` defaults to false. The lamp has no collision and stays hidden unless debug is enabled. `BP_TrafficManager` copies its own `DebugVisuals` onto the three spawned lights.
- `Tools/BuildMilestone6.py` was updated so a later rebuild keeps the hidden-light behavior.
- No paid assets or plugins were added. Navigation lanes, light phases, stop signs, and traffic logic were not deleted.

### Testing

Editor Play on `L_LasVegas_Prototype` with `BP_CityMode`:

- Before the light fix, an earlier walk screenshot showed a gray sphere in the sky. After the fix, three runtime lights kept their sphere components and `DefaultMaterial`, but all three lamps were hidden. A city scan found no other visible unmaterialed spheres. Street, drive, talk, and exit screenshots showed no floating gray spheres.
- Setting one light's `DebugVisuals` to true made that lamp visible. The other two stayed hidden. Restoring the flag hid the lamp again. Light phases continued to cycle.
- F entered the nearest Silverline from the driver door. Vehicle mapping contexts were active at priority 10. Injected look pitch moved the spring arm both ways: look-up raised camera Z from 208 to 235, and look-down lowered the view onto the roof. Yaw look changed camera yaw. Roll stayed near 0. The camera did not flip. Pitch limits are `-35` and `25` on the live pawn. Injected look does not generate mouse delta, so the existing idle recenter pulled the arm back before a held clamp pose could be screenshotted. The clamp nodes and defaults were verified on the live Blueprint.
- W raised speed from 0 to 430 cm/s. A set steering input to `-1` and changed vehicle yaw from `-71.9` to `-67.3`. S and Left Shift reduced speed. F exited at 5 cm/s and restored `BP_ThirdPersonCharacter`, the enter prompt, and on-foot pitch/yaw look.
- 18 traffic cars kept seated drivers with the sit clip playing. 25 to 28 pedestrians used `ABP_NPCLocomotion`. Idle and walk `ShouldMove` matched speed. Two pedestrians set reaction code 3 near the driven car, and one reached 263 cm/s. E started a conversation with caption `Take a hike, wise guy.`
- Traffic stayed at 18 cars, 3 lights, 48 lanes, 6 stop signs, and 3 Silverlines. The listed vehicle, traffic, pedestrian, and third-person Blueprints compiled after Play. The prototype map was not dirtied. No Blueprint runtime errors were logged.

Not repeated in this Play session: a packaged build, `Lvl_ThirdPerson`, and a full manual mouse-feel pass by the user. Hands-on confirmation of mouse-up/mouse-down direction is still required.

### Known issues and manual steps

1. Open `L_LasVegas_Prototype` and press Play. Confirm no gray spheres appear over the Strip or elsewhere in the city.
2. Enter a Silverline with F. Move the mouse up, down, left, and right. Confirm the camera orbits smoothly, stays within a comfortable pitch range, and does not flip or bury itself in the road.
3. Drive with W, S, A, and D. Stop, exit with F, and confirm on-foot look still works.
4. Optional debug: set `DebugVisuals` on `BP_TrafficManager` or a `BP_TrafficLight` to show the sphere placeholders again.
5. `MM_DriverSit` is still a generated placeholder. Lights and signs are still simple shapes when debug visuals are enabled.

Do not start Milestone 7 without approval. No commit or push was made.

## 2026-12-23 — Milestone 6 gameplay sign-off

The user reported that Milestone 6 gameplay testing was complete. That report covers the traffic, seating, pedestrian animation, vehicle camera, and gray-sphere fixes from the previous passes. Detailed visual notes from that session were not included in the report. Milestone 7 work started after that confirmation.

## 2026-12-23 — Milestone 7, combat and weapons

### What changed

- Added a Blueprint combat folder under `Content/Combat`. `BP_CombatDirector` is the world danger bus. It records melee, gunfire, and armed-threat events, then clears them after a short timeout. Defeated NPCs are removed only when they are far from the player and not recently rendered.
- `BP_ThirdPersonCharacter` now owns health, melee, weapon slots, ammo, aim camera, holster state, and respawn. `ApplyCombatDamage` ignores repeat hits inside 0.08 seconds. Blocking reduces melee damage. Health at or below zero starts death and a prototype respawn at the Las Vegas start.
- Weapon slots are data on the character: 0 unarmed, 1 M1911, 2 revolver, 3 shotgun, 4 rifle. Each slot stores damage, fire rate, magazine, reserve, range, accuracy, recoil, and reload time. `SelectWeapon` writes the current magazine and reserve back to the previous slot before switching. The M1911 is the fully featured firearm. The other categories reuse the same fire path with different stats.
- `BP_Weapon` is a reusable data shell for later pickups and shops. Current gameplay stats live on the character slot data so the existing pawn did not need a full inventory rewrite.
- Equipped placeholder weapons attach to `HandGrip_R`. Holstered weapons use mesh-relative offsets. Firing is blocked while holstered, reloading, equipping, driving, or empty.
- Aiming uses the right mouse button. The existing `CameraBoom` interpolates to an over-shoulder offset, arm length 255, and FOV 72. Mouse look and sensitivity stay on the existing camera path.
- Firearm hits use weapon range, an aim cone, and `LineOfSightTo`. Melee hits use a short range and facing check. Shots do not damage targets behind solid buildings.
- `BP_StreetHUD` draws a health bar, equipped weapon, loaded and reserve ammo, reload/empty text, an aim crosshair, and a damage flash while the player character is possessed. Vehicle HUD, enter prompts, and talk captions stay on the existing drive/street HUD path.
- `BP_Pedestrian` now reacts to combat danger before talk and vehicle reactions. Gunfire sets reaction code 5, melee sets 6, and an armed player sets 7. Civilians stop conversations, flee at 510 cm/s, then return to normal after danger and a panic delay. Defeated pedestrians stop walking and talking.
- `BP_TrafficCar` reads the combat director. Nearby danger can stop, yield, or push a car to leave. Combat reactions expire so traffic can resume lane following, lights, and avoidance.
- `BP_HostileNPC` is a reusable hostile type. Three test hostiles spawn from `BP_CombatTestArea` beside the east avenue. They detect the player, approach, melee or fire with line of sight, reload, react to damage, and stop when defeated. Ordinary civilians stay non-hostile.
- `BP_ThirdPersonPlayerController` adds `IMC_Combat` at priority 1. Vehicle contexts still take priority 10 while driving.
- Combat montages and generated idle/block poses live under `Content/Combat/Anims`. Runtime playback uses the existing DefaultSlot sequences from the mannequin set where those clips already existed.
- No paid assets or plugins were added. Police reporting, wanted levels, vehicle shooting, grappling, and executions were left for later milestones.

### Controls

Existing movement, sprint, camera, vehicle, talk, and interaction controls are unchanged.

| Key | On foot | While driving |
| --- | --- | --- |
| Left Mouse | Punch, or fire if armed and drawn | Unused for combat |
| Right Mouse | Block if unarmed, aim if armed | Unused for combat |
| R | Reload | Vehicle recovery |
| H | Holster or redraw the last weapon | Horn |
| 1 | Unarmed | Unused |
| 2 | M1911 | Unused |
| 3 | Revolver | Unused |
| 4 | Shotgun | Unused |
| 5 | Rifle | Unused |
| F | Enter vehicle | Exit when nearly stopped |
| E | Talk if unarmed or holstered | Unused |

### Placeholder assets and limitations

- No licensed 1976 firearm meshes or gun audio were available. Weapons use BasicShapes with `M_LV_Metal`. Gunfire uses the existing Skid cue. Punch and empty clicks use `1kSineTonePing`. Reload uses `Click_on_Button`.
- Combat idle and block poses are generated placeholders. Punch, pistol, rifle, hit-react, and death clips come from the existing mannequin set.
- Combat montages play on DefaultSlot and can briefly override lower-body locomotion.
- Holster attach uses relative offsets because the mannequin has no dedicated holster socket.
- Hostile fire uses accuracy and line of sight rather than a camera-style ballistic trace.
- Health is not floored with an `FMax` clamp in the saved graphs. Defeat still triggers at health 0 or below.

### Testing

Editor Play on `L_LasVegas_Prototype` with `BP_CityMode`. These are automated editor and Play-in-Editor checks. The user has not yet reported a manual combat playthrough.

Automated editor verification:

- After Play, these Blueprints compiled: `BP_ThirdPersonCharacter`, `BP_ThirdPersonPlayerController`, `BP_Pedestrian`, `BP_StreetHUD`, `BP_CityMode`, `BP_Population`, `BP_TrafficCar`, `BP_TrafficManager`, `BP_TrafficLight`, `BP_Silverline`, `BP_Weapon`, `BP_CombatFX`, `BP_CombatDirector`, `BP_HostileNPC`, and `BP_CombatTestArea`. Compile failures: 0.
- `BP_StreetHUD` previously failed to compile because DrawText received float coordinates. Integer conversion repaired that. Later Play used the repaired HUD.

Play-in-Editor verification:

- The player started unarmed with health 100. Key 2 equipped the M1911 at 8/32. H holstered it and preserved loaded ammo. Reloading filled the magazine and consumed reserve ammo, including 4/32 to 8/28.
- Unarmed right mouse set blocking. Armed right mouse set aiming, boom 255, and FOV 72. On-foot W reached 600 cm/s with boom 400 and FOV 90.
- Street fire decremented ammo, spawned combat FX, set danger kind 2, damaged pedestrians, and set civilian reaction code 5. A later sample showed recovery to code 0. Melee punch set danger kind 1 and reaction code 6. An armed player near a civilian set code 7.
- Holstered E talk produced captions. A punch during talk later showed talking false during melee danger. The pedestrian also moved out of talk range, so conversation interrupt is only partly isolated.
- A shot through a nearby building kept line of sight false and left the far pedestrian at 60 health. The shot still consumed one round.
- An isolated unarmed hostile closed in and melee-damaged the player. M1911 hits reduced that hostile from 62 to 44, 26, 8, then 0. The defeated hostile had `dead` true, speed 0, `MOVE_NONE`, and single-node animation. Armed hostiles returned fire, reloaded from 1 to 4, and reduced player health to 0. Respawn restored health 100 at the start and kept weapon slot and ammo.
- Combat HUD screenshot showed the health bar, `M1911`, and `7 / 32`. Drive HUD screenshot showed the Silverline vehicle HUD and no combat ammo panel.
- F entered the nearest Silverline. The stored character kept slot 1 and loaded 3. W raised vehicle throttle and speed. Injected look pitch moved the chase arm both ways; pitch limits remained -35 and 25. After recovery and a full stop, F restored the character with M1911 3/28.
- After combat and driving, 28 pedestrians had sliding 0. 17 traffic cars kept driver seat Z 6. A city sphere scan found gray unmaterialed spheres 0. Traffic spawn collision warnings continued, and the car count stayed in the existing population range.

Not performed: a packaged build, `Lvl_ThirdPerson`, licensed weapon-art review, shotgun/rifle/revolver feel passes, aim-crosshair screenshot, death-pose screenshot, and a full manual combat playthrough by the user.

### Known issues and manual steps

1. Open `L_LasVegas_Prototype` and press Play. Walk the city, punch with Left Mouse, block with Right Mouse, then equip the M1911 with 2.
2. Aim with Right Mouse, fire with Left Mouse, reload with R, holster with H, and switch weapons with 1 through 5. Confirm ammo, empty clicks, and the over-shoulder camera.
3. Fight the three hostiles beside the east avenue. Confirm civilians flee, drivers react, and defeated characters stop moving.
4. Enter a Silverline with F, drive, exit, and confirm the weapon and ammo are unchanged. Confirm H is still the horn while driving and R is still recovery.
5. Confirm pedestrians still walk, drivers stay seated, vehicle look still pitches, and no gray spheres appear.
6. Placeholder weapons, sounds, combat idle, and block poses still need licensed 1976 replacements.
7. Combat montages can briefly override walk cycles because they play on DefaultSlot.
8. Traffic spawn collision warnings continue. Population recovered during Play.

Do not start Milestone 8 without approval. No commit or push was made.

## 2026-12-23 — Milestone 7, weapon models, audio, and NPC death

### What changed

- Replaced the cube and cylinder firearm placeholders with four distinct static meshes: `SM_M1911`, `SM_Revolver`, `SM_Shotgun`, and `SM_Rifle`. Each mesh has a `Muzzle` socket. Player and hostile weapons attach to `HandGrip_R`. Holstered player weapons attach to `pelvis`.
- Added PBR materials `M_M1911`, `M_Revolver`, `M_Rifle`, `M_ShotgunMetal`, and `M_ShotgunWood`. The shotgun uses separate metal and wood slots. The rifle uses `M_Rifle` on both slots.
- Added spatial firearm audio under `Content/Combat/Audio`: distinct near and far fire waves, reload stages, empty clicks, and available equip or holster handling waves. `SA_Weapon` is a spatial sphere attenuation with inner radius 280, falloff 4200, and -48 dB at max. `SC_Weapon` limits concurrent weapon sounds to 4.
- `BP_Weapon` and the child Blueprints `BP_Weapon_M1911`, `BP_Weapon_Revolver`, `BP_Weapon_Shotgun`, and `BP_Weapon_Rifle` now store mesh, material, sound, socket, attenuation, and holster references. Live firing still uses the existing character and hostile slot logic so damage, ammo, accuracy, recoil, and reload durations stay unchanged.
- Fire, reload, empty, equip, and holster sounds play with `PlaySoundAtLocation` only for the matching action. Fire pitch is randomized slightly. Reload start, mid, and finish sounds are timed from `ReloadTime`. Holster and weapon switching remain blocked while reloading, so reload audio is not left running after an interrupt.
- Muzzle flashes spawn from the equipped mesh `Muzzle` socket.
- Civilian and hostile death still play the existing fall clips `MM_Death_Front_02` and `MM_Death_Front_01`. After about 0.92 to 0.95 seconds the mesh stops animation, switches to the Ragdoll profile, simulates physics, and settles with gravity. The earlier freeze came from single-node death playback ending while physics stayed off.
- Dead NPCs keep `bDead`, stop movement, and do not return to locomotion. `BP_WalkRoute` releases a dead resident without destroying the body so a new walker can spawn. `BP_CombatDirector` still removes dead bodies only when they are farther than `CleanupRange` 4800 and not recently rendered. Extra bodies above `MaxBodies` 10 can be removed when they are farther than `MinBodyRange` 1600 and not recently rendered.

### Assets, sources, and licensing

- Handgun mesh and PBR maps: loafbrr pistol, OpenGameArt. The downloaded README lists Creative Commons Attribution 1.0. Credit loafbrr.
- Revolver mesh and PBR maps: loafbrr revolver, OpenGameArt. The downloaded README lists CC0. Credit loafbrr.
- Rifle mesh and PBR maps: loafbrr AK, OpenGameArt, used as a 1976-plausible semi-automatic rifle stand-in. The downloaded README lists Creative Commons Attribution 1.0. Credit loafbrr.
- Shotgun mesh: MikeMoon Remington 870, CC0. The source `rem870.jpg` texture was missing, so the shotgun uses solid metal and wood PBR materials.
- Firearm audio: Free Firearm Sound Library, CC0, from `buddingmonkey/FreeFirearmsSFXLibrary`. Near and far shots plus handling waves were prepared from the library masters.
- No paid assets or plugins were added.

### Files and assets modified

- Meshes, textures, and materials under `Content/Combat/Weapons`.
- Sound waves, `SA_Weapon`, and `SC_Weapon` under `Content/Combat/Audio`.
- `BP_ThirdPersonCharacter`, `BP_HostileNPC`, `BP_Pedestrian`, `BP_WalkRoute`, `BP_CombatDirector`, `BP_Weapon`, and the four weapon child Blueprints.
- Development roadmap, development log, and project overview.

### Testing

Editor Play on `L_LasVegas_Prototype`. These are Play-in-Editor checks. Firearm audio was not heard in this environment. The user has not yet verified the pass in gameplay.

- The player started unarmed. Key 2 equipped `SM_M1911` on `HandGrip_R` at 8/32. Aim screenshots showed a pistol mesh in the right hand. Firing reduced ammo from 8 to 7, then 6, 5, and 4. A muzzle flash spawned 0.9 cm from the M1911 muzzle socket. Two civilians entered reaction code 5. Reload restored 8/28.
- Key 3 equipped `SM_Revolver` at 6/24. Key 4 equipped `SM_Shotgun` at 5/20. Aim screenshots showed a wood-and-metal pump shotgun in the right hand. Key 5 equipped `SM_Rifle` at 20/60. Aim screenshots showed a wood-furniture rifle. Rifle fire reduced ammo to 19/60, and a muzzle flash spawned 1.2 cm from the rifle muzzle socket.
- H holstered the rifle onto `pelvis` and kept 19/60. A later empty shotgun trigger left loaded ammo at 0 and reserve at 20.
- A civilian killed near the start played the fall response, then ragdolled. The body stayed on the ground with pelvis height about 25, speed 0, and `MOVE_NONE`. The body remained visible while the player walked away at 600 cm/s. Walk routes were not holding the dead resident.
- An armed hostile killed beside the east avenue kept the fall clip, then ragdolled. A screenshot showed the body on the pavement while the other hostiles remained standing. After the player respawned at the start, that far body was eligible for the existing distance cleanup.
- After the polish pass, 18 traffic cars kept seated drivers with seat Z not high, three traffic-light lamps stayed hidden, and on-foot boom length remained 400 with FOV 90.
- These Blueprints compiled: character, controller, pedestrian, walk route, population, city mode, street HUD, hostile, combat director, weapon parent and children, combat FX, combat test area, traffic car, traffic manager, and Silverline. Compile failures: 0.

Not performed: listening checks for fire, reload, empty, and NPC gunfire; vehicle enter and exit during this pass; a packaged build; and a manual playthrough by the user.

### Remaining issues and manual steps

1. Open `L_LasVegas_Prototype` and press Play. Equip each firearm with 2 through 5. Confirm the models sit in the right hand, switch cleanly, and holster on the hip or back.
2. Fire, reload, and dry-fire each weapon. Confirm the four firearms sound different, nearby shots are louder than distant shots, and civilians still panic.
3. Defeat a civilian and a hostile. Confirm the existing fall animation plays, the body settles onto the ground, and the NPC does not stand up or resume walking.
4. Leave a body in view, then walk far enough away that cleanup can remove unseen bodies. Confirm bodies are not removed immediately in front of the player.
5. Recheck punching, blocking, aiming, vehicle enter and exit, seated drivers, pedestrian walking, and hidden traffic-light lamps.
6. Shotgun, rifle, and holster offsets may still need a small editor tweak after visual review. The shotgun still lacks its original texture sheet.
7. Reload audio is timed from reload duration rather than animation notifies.
8. Shotgun and rifle equip currently reuse the M1911 handling wave because dedicated long-gun equip files were not in the imported set.
9. Ragdoll bodies can still clip a limb into the road, and the death capsule stays at the original actor location while the mesh settles.
10. Traffic spawn collision warnings continue.

Do not mark Milestone 7 complete until the user verifies these improvements. Do not start Milestone 8 without approval. No commit or push was made.

## 2026-12-23 — Milestone 7, weapon handling, projectile fixes, blood, and combat realism

### What changed

- Reviewed the live combat graphs before editing. Firearm damage previously used a cone and line-of-sight check over every hostile and pedestrian, so one shot could damage every actor in the aim cone. `BP_CombatFX` spawned large yellow spheres at the muzzle and at every damaged NPC, and those spheres could linger.
- Replaced player and hostile firearm damage with `BP_CombatShot`. Each shot traces from the muzzle. Player shots first trace from the camera to find the aim point, then trace from the muzzle to that point so cover still blocks the shot. Shotgun fire spawns eight separate pellet traces. Each pellet applies `WeaponDamage / 8`.
- Civilian, hostile, and player capsules ignore the Visibility channel and block the Camera channel. Hitscan now uses `TraceTypeQuery2` so shots can hit characters and still stop on world geometry.
- CombatShot BeginPlay aborted when it cast the shooter or hit actor and then called `IsValid` on a failed cast. Owner and hit checks now use object names before any damage cast. Hostile shots use fixed range 2200 and damage 11 when the owner name contains `BP_HostileNPC`.
- Removed the lemon-sphere projectile visuals. `BP_CombatShot` now shows a short muzzle flash and a thin tracer, then destroys itself. Cosmetic FX actors do not apply damage.
- Added per-weapon grip offsets and handling profiles on the player: M1911, revolver, shotgun, and rifle. Hold montages switch between pistol and rifle idle, walk, jog, and ADS clips. Left-grip target values are stored per weapon for later IK work. Hostile pistols use the M1911 grip offsets.
- Added blood and wound handling. Valid damage increments `WoundCount` and can spawn blood mist plus a dark-red decal when `BloodLevel` is above Off. Death still plays the existing fall clip, then ragdoll. A blood stain is placed under the body. `BP_CombatDirector` defaults `BloodLevel` to 2.
- Added physical materials and impact sounds for concrete, asphalt, wood, metal, glass, dirt, and flesh. Surface FX currently choose decals and sounds from the physical-material name, with a ground-versus-wall fallback from the impact normal. Runtime `PhysicalSurface` enum assignment still failed, so named surface types are not yet driving the traces.
- Temporary development prints were used to find the aborted hitscan path, then removed from the live CombatShot graph.

### Files

- `Content/Combat/BP_CombatShot`, `BP_CombatFX`, `BP_CombatDirector`
- `Content/ThirdPerson/Blueprints/BP_ThirdPersonCharacter`
- `Content/Combat/BP_HostileNPC`
- `Content/Pedestrians/BP_Pedestrian`
- `Content/Combat/FX` materials, `Content/Combat/Physics` materials, `Content/Combat/Audio` impact waves
- `Config/DefaultEngine.ini` physical surface names
- Tools used for asset creation, graph writes, compile, and PIE sampling

### Actual tests

- Compile of the realism Blueprints reported failed=0. Director CDO `BloodLevel` is 2. `DebugDamage` stayed false.
- PIE started on `L_LasVegas_Prototype`. Baseline: unarmed, 25 civilians at 60 health, 3 hostiles, 18 traffic cars, no lemon FX.
- Key 2 equipped the M1911: slot 1, loaded 8/32, mesh `SM_M1911` on `HandGrip_R`, grip 1.4, 1.1, -0.6.
- Two civilians were frozen 420 cm ahead, 110 cm apart. A camera-channel trace from the muzzle to the left civilian hit that civilian.
- One aimed M1911 shot reduced the left civilian from 60 to 42 and raised wounds to 1. The adjacent civilian stayed at 60 with 0 wounds. Ammo went from 8 to 7. No lemon FX remained after the shot.
- Three more aimed M1911 shots killed the left civilian. Wounds reached 4. The adjacent civilian remained at 60 with 0 wounds. Only one civilian was dead.
- The death screenshot showed the body briefly above the nearby car during ragdoll start. About three seconds later the pelvis was at Z 20.9 with speed 0, so the body had settled near the ground. The adjacent civilian was still alive and standing.
- Keys 3, 4, and 5 equipped the revolver, shotgun, and rifle with the expected meshes, grip offsets, handling profiles, and shotgun pellet count 8. Lemon FX stayed at 0.
- One aimed revolver shot reduced the remaining clustered civilian from 60 to 32. Loaded ammo went from 6 to 5.
- Traffic car count moved between 15 and 18 during the session. Spawn collision warnings continued.

### Not performed

- Listening checks for fire, reload, impact, and blood audio.
- Shotgun pellet spread against a cluster, rifle fire against a target, and a dedicated wall-block shot after the camera-channel fix.
- BloodLevel Off, Low, and High visual comparison.
- Walk, run, reload, holster, melee, vehicle enter/exit, and conversation regression in this realism session.
- A user playthrough.

### Remaining issues and manual steps

1. Open `L_LasVegas_Prototype` and press Play. Equip each firearm and check grip, wrists, and two-handed holds while walking, aiming, firing, and reloading. Third-person screenshots from this pass still show the pistol hard to see from behind, and the ADS pose raises the hands high.
2. Fire at one civilian standing beside another. Confirm only the hit civilian loses health and shows blood.
3. Fire at a wall with a civilian behind it. Confirm the wall stops the shot.
4. Fire the shotgun at separated targets and confirm only legitimate pellet hits deal damage.
5. Defeat a civilian and a hostile. Confirm the fall animation, settle, and ground stain. The ragdoll can still launch upward before it settles.
6. Recheck punching, blocking, reload, holster, civilian panic, hostile fire, traffic, vehicle enter and exit, seated drivers, and hidden traffic-light lamps.
7. Physical surface types still need an editor reload or manual assignment before traces can report Concrete through Flesh by enum. Named physical-material assets are already assigned.
8. Left-hand IK is stored as per-weapon target offsets and is not yet driving a Control Rig or AnimBP IK node.
9. Blood mist currently uses short-lived mesh spheres rather than Niagara. The look is restrained, but it is not final particle quality.
10. Traffic spawn collision warnings continue.

Do not mark Milestone 7 complete until the user verifies these improvements. Do not start Milestone 8 without approval. No commit or push was made.

## 2026-12-23 — Milestone 7, left-hand IK, damage retest, and combat realism checks

### What changed

- Reviewed the live hold, hitscan, blood, and death graphs before editing. Shotgun and rifle grip sockets already sat on `HandGrip_R`. The remaining hold problem was the supporting hand.
- `CR_WeaponHold` drives left-hand TwoBone IK from `LeftHandGoal`. A later weight-variable rebuild had dropped the `LeftHandWeight` getter link, so the solver ran at weight 0 and the left hand stayed on the hold montage. The getter was recreated and linked back to `LeftHandIKSimple.Weight`.
- The player tick finds the live weapon Control Rig, writes `LeftHandWeight` from the equipped weapon, and writes the current `LeftHandGoal` from the weapon `LeftGrip` socket in mesh space. Unarmed, holstered, and reloading states keep the weight at 0.
- Added `CharacterHandlingStyle` on `BP_ThirdPersonCharacter` so Ryan Parker and Vincent Cross can later select different hold setups. Current weapons still use the existing per-slot `HandlingProfile`, grip offsets, and `LeftHandIK` values.
- Hitscan, muzzle flash, thin tracers, blood, and surface-impact graphs were left in place. Cosmetic shot and FX actors still apply no damage.

### Files

- `Content/Combat/Rigs/CR_WeaponHold`
- `Content/ThirdPerson/Blueprints/BP_ThirdPersonCharacter`
- Tools used for Control Rig repair, PIE sampling, screenshots, and regression checks

### Actual tests

- After the weight-link repair, Editor Play sampled unarmed weight 0. M1911 left-grip to left hand was 8.89 cm. Revolver was 7.98 cm. Shotgun was 11.96 cm. Rifle was effectively 0 cm. Grip sockets on the shotgun and rifle stayed on `HandGrip_R`.
- Hold screenshots showed the M1911, revolver, shotgun, and rifle in the right hand, with the supporting hand raised toward the weapon. Finger wrap and wrist angle still need a user review. These screenshots are not final animation sign-off.
- Two civilians were placed beside each other. One aimed M1911 shot reduced the hit civilian from 60 to 42 and raised wounds to 1. The adjacent civilian stayed at 60 with 0 wounds. Ammo went from 8 to 7. A blood FX actor spawned and then cleaned up. No yellow projectile blobs were visible.
- A later M1911 hit showed a small dark-red mark on the struck civilian. The same civilian later died from a fourth M1911 hit. The fall screenshot showed the existing falling pose. After settle, the pelvis was at Z 25.6 with speed 9.5. A second defeated civilian settled at pelvis Z 25.5 with speed 9.9. Nearby civilians stayed standing.
- An aimed rifle shot reduced the target from 60 to 38. The other civilian stayed at 60. Ammo went from 20 to 19.
- An aimed revolver shot reduced the target from 60 to 32. The other civilian stayed at 60. Ammo went from 6 to 5.
- A revolver shot at a wall left the civilian behind that wall at 39 health and 4 wounds. Ammo went from 5 to 4.
- An aimed shotgun blast reduced the target from 60 to 39 and raised wounds to 4, so 4 of 8 pellets hit. A distant civilian was not part of that aimed blast sample.
- BloodLevel Off still applied 18 M1911 damage and spawned no blood FX. Low spawned blood FX with blood 1. Medium spawned blood FX with blood 2. High spawned blood FX with blood 3 and a longer remaining life. Medium and High still applied 18 damage.
- Rifle walk and a later movement sample kept the left hand on the rifle grip. Reload dropped the left-hand IK while `Reloading` was true, then restored it after the rifle returned to 20 rounds. Holster attached the weapon and disabled left-hand IK. Unholster restored the M1911.
- An unarmed punch reduced the nearby civilian from 60 to 48. The other civilian stayed at 60. Right Mouse set blocking.
- E started a conversation. F entered the nearest Silverline from the driver door and F exited back to the character. Traffic count was 18. Leftover combat FX and shot actors were 0. `BloodLevel` was restored to 2. `DebugDamage` stayed false.
- M1911 reload after an empty magazine restored 8/24.

### Not performed

- Listening checks for fire, reload, impact, and blood audio.
- A user playthrough.
- Hostile NPC fire against the player in this session.
- Vehicle camera pitch, seated traffic drivers, and hidden traffic-light lamps in this session.
- Niagara blood or impact particles. Current blood and impact visuals still use short-lived mesh spheres and decals.

### Remaining issues and manual steps

1. Open `L_LasVegas_Prototype` and press Play. Equip each firearm and check grip, wrists, and two-handed holds while walking, aiming, firing, and reloading. The supporting hand now reaches the weapon targets, but finger pose and wrist rotation still need visual review.
2. Fire at one civilian standing beside another. Confirm only the hit civilian loses health and shows blood.
3. Fire the shotgun and confirm pellet hits, not a blast that damages everyone nearby.
4. Defeat a civilian and a hostile. Confirm the fall animation, settle, and ground stain.
5. Recheck punching, blocking, reload, holster, civilian panic, hostile fire, traffic, vehicle camera, seated drivers, and hidden traffic-light lamps.
6. Blood and impact effects remain short-lived mesh spheres and decals, not final Niagara quality.
7. Traffic spawn collision warnings continue.
8. `CharacterHandlingStyle` is present and defaults to 0. Unique Ryan Parker and Vincent Cross hold graphs are not authored yet.

Do not mark Milestone 7 complete until the user verifies these improvements. Do not start Milestone 8 without approval. No commit or push was made.

## 2026-12-23 — Milestone 7, critical combat system repair

### What changed

- Audited movement, input, hold montages, hitscan damage, and NPC health before editing. `BP_ThirdPersonCharacter` never set `MaxWalkSpeed`. The Character Movement default was 600, which is the jog sample on `BS_Idle_Walk_Run`. WASD therefore always ran. No Left Ctrl or sprint mapping existed. Combat hold treated speed above 350 as a jog.
- Made the player tick the single movement authority. `WalkSpeed` is 300, `RunSpeed` is 600, and `AimWalkSpeed` is 180. Left Ctrl sets `bRunning` unless the player is aiming. Releasing Left Ctrl restores walking immediately. Equip, fire, reload, switch, and holster do not set running.
- Hold montages now choose walk or jog from `bRunning`, loop, and refresh when Ctrl is pressed or released. Walk speed 300 matches the walk animation sample. Run speed 600 matches the jog sample.
- Left-hand IK weight is 1.0 on all four firearms. The shotgun `LeftGrip` socket was unreachable: it sat 67 cm from the left shoulder, and the arm is 55 cm long. The socket moved from X 14 to X 1 so the supporting hand can reach the forend. Idle, aim, and fire samples then put the left hand within 1 cm of that socket.
- Damage traces already applied full weapon damage. Civilians had 60 health and hostiles had 80, so an 18-damage M1911 needed four or five hits. Civilian health is now 40 and hostile health is 44. Weapon damage is M1911 22, revolver 30, shotgun 48 total across 8 pellets, and rifle 22.
- Hitscan, independent NPC health, wall blocking, blood, impact effects, ammo, holster, melee, falling animation, and ragdoll were left in place.

### Files

- `Content/ThirdPerson/Blueprints/BP_ThirdPersonCharacter`
- `Content/Pedestrians/BP_Pedestrian`
- `Content/Combat/BP_HostileNPC`
- `Content/Combat/Weapons/Meshes/SM_Shotgun`
- Tools used for Blueprint repair, PIE movement, hold, damage, and regression checks

### Actual tests

- Before the repair, armed WASD ran at 600 and Left Ctrl did nothing. Civilian health was 60 and hostile health was 80.
- After the repair, unarmed and armed idle stayed at max speed 300 with `bRunning` false. WASD walked near 300. Left Ctrl raised max speed to 600 and `bRunning` true. Releasing Ctrl restored max speed 300 and walking. Aiming while W was held used max speed 180 and speed 180. Releasing aim restored walking. Fire, reload, switch, and holster while walking did not set running.
- Hold screenshots were taken for idle, aim, walk, fire, and reload. M1911 idle left-grip distance was 0.15 cm. Revolver idle was 0.16 cm. Rifle idle was 0.08 cm. After the shotgun socket move, shotgun idle was 0.09 to 0.62 cm, aim 0.29 cm, and fire 0.17 cm. Shotgun walk still measured 10.21 cm because the walk pose pushed the target past arm reach. Reload disables left-hand IK so the reload clip can move the hands.
- M1911 cluster: aimed civilian 40 to 18, adjacent civilian stayed 40. Missed M1911 shot left the nearby civilian at 18. Wall-blocked revolver shot left the civilian behind the wall at 40.
- M1911 civilian 40, first hit applied 22, second hit defeated in 2 shots. M1911 hostile 44, two hits of 22. Revolver civilian 40 to 10 then defeat in 2 hits. Revolver hostile 44 to 14 then defeat in 2 hits. Rifle civilian and rifle hostile each took two 22-damage hits. Shotgun civilian and shotgun hostile each died from one solid blast.
- Defeated civilians and hostiles entered ragdoll and settled. Sampled pelvis heights were 13.5 to 34.4 with speed 0. The death screenshot showed bodies on the ground.
- Unarmed punch reduced a civilian from 40 to 28. The other civilian stayed at 40. Right Mouse set blocking. F entered the nearest Silverline and F exited back to the character.

### Not performed

- A user playthrough.
- Listening checks for fire, reload, impact, and blood audio.
- Hostile NPC fire against the player in this repair session.
- Vehicle camera pitch, seated traffic drivers, and hidden traffic-light lamps in this repair session.
- Finger-wrap close-ups. Current screenshots show overall hold pose, not finger contact.

### Remaining issues and manual steps

1. Open `L_LasVegas_Prototype` and press Play. Equip each firearm. Confirm WASD walks, Left Ctrl runs, and releasing Ctrl walks again. Repeat while aiming, firing, reloading, switching, and holstering.
2. Inspect each firearm from the side, rear, and three-quarter views while idle, aiming, walking, firing, and reloading. Idle still uses ADS clips because non-ADS pistol and rifle idle clips are not in the project. The shotgun still uses the rifle hold clips because no shotgun-specific clips are in the project. Finger wrap and wrist angle still need a user review.
3. Fire each firearm at a civilian and a hostile. Confirm about two hits for the M1911, revolver, and rifle, and that a solid shotgun blast is stronger.
4. Fire at one civilian beside another, fire a miss, and fire at a wall with a civilian behind it.
5. Defeat a civilian and a hostile. Confirm the existing fall animation and ragdoll settle.
6. Recheck punching, blocking, reload, holster, traffic, and Silverline enter and exit.
7. Blood and impact effects remain short-lived mesh spheres and decals, not final Niagara quality.
8. Traffic spawn collision warnings continue.

Do not mark Milestone 7 complete until the user verifies these repairs. Do not start Milestone 8 without approval. No commit or push was made.

## 2026-12-23 — Milestone 7 follow-up: armed movement after release and reversed support arm

This supersedes the movement and grip conclusions above. The first checks measured a speed cap while moving and distance to a socket. Neither test established that the capsule stopped after key-up or that the hand faced the correct way.

### Reproduction and changes

- In `L_LasVegas_Prototype` PIE, releasing W left acceleration at zero but the capsule still advanced at 322.5 cm/s with a handgun or 304.3 cm/s with a long gun. `ABP_Unarmed` accepts root motion from montages. Both families' walk and jog clips supplied it, and the previous velocity-based hold loop kept the montage alive.
- `BP_ThirdPersonCharacter` now uses input acceleration and actual horizontal speed for the moving/idle transition. Running requires movement input, Left Ctrl currently down and no aim. The hold changes on gait transitions instead of periodically restarting. Holster and switching to unarmed stop the armed slot. Equip, reload and recoil have priority over the loop.
- New `Content/Combat/Anims/Armed_{Pistol,Rifle}_{Walk,Jog,Fire}` copies keep the source assets intact. Walk and jog lock the root in place and use rates matched to the configured speeds. Fire plays the full source pose because its slot replaces the hold; an additive-only recoil in that slot used the unarmed pose as its base. No changes to Enhanced Input or the shared animation Blueprint.
- `Content/Combat/Rigs/CR_WeaponHold`: the old full-transform goal replaced the animated wrist rotation with identity. The long-gun solver now uses the current wrist orientation, the animated elbow as its pole and a wrist target relative to the current right hand. The mannequin's left bend axis is **−Y**. Using +Y rolled the shotgun upper arm to +153° versus −32° authored; the corrected sample was −27°. The wrist and palm are different points.
- `Content/Combat/Weapons/Meshes/SM_M1911`: levelled the tilted barrel through the attachment profile, moved grip and muzzle sockets, and seated the detached magazine island that appeared across the left hand. `SM_Revolver`: fitted the grip and muzzle to its own handle and barrel. Both use the pistol animation's two-hand clasp with no extra wrist constraint.
- `SM_Shotgun`: placed the wrist under the pump at local (−7, −5, 3.4) cm. `SM_Rifle`: moved the primary hand off the stock and the support hand forward of the magazine, wrist (23, −5, 6.3) cm. Both have individual `Grip`, `LeftGrip`, `SupportWrist` and `Muzzle` sockets. The solver releases during reload and equip.
- Editor tools: `AuditArmedPose.py`, `MeasureGripMeshes.py`, `BuildSupportWrist.py`, `RepairArmedMotion.py`, `SeatM1911Magazine.py`. The last two are one-time migrations, not startup scripts. No damage, health, fall, ragdoll, traffic, vehicle or camera asset changes in this follow-up.

### Play checks and remaining review

- `CheckArmedPose.py` repeated release checks. `InspectGripSource.py` and `InspectGripAxes.py` compared the authored and solved arm. `VerifyWeaponHands.py` exercised the actual number keys 2–5 on the prototype sidewalk. An early screenshot run was discarded: editing the boom with editor properties rebuilt the PIE components. The repeat used FOV only and checked that the weapon remained attached.
- All four: 0 cm/s equipped at rest, 300 with W, 600 with W+Left Ctrl, 180 with aim held over those keys, 600 on aim release with Ctrl still held, 300 on Ctrl release, 0 after W release. No displacement between stopped and Ctrl-only samples. No root motion at the sampled states. A second walking sequence fired, reloaded, holstered, redrew and switched guns at 300, then returned to 0 on key-up. Ammo dropped by one and refilled on reload for each weapon.
- Inspected left and three-quarter views of all four grips in PIE (`Saved/ArmedHands.png`). No forced identity wrist rotation. The long-gun wrist reached `SupportWrist` within the 0.1 cm measurement precision during the sampled holds. This is **not** a finger-contact test. The palm marker moves with the fingers and wrist; gaps up to 5.7 cm from the nominal `LeftGrip` marker were measured during recoil.
- `WatchArmedActions.py` captured A movement from the side (300 walking, 600 running), aim, slowed firing and reload on each firearm (`Saved/ArmedActions.png`). The game camera moved behind the player for aim and firing, so those images do not fully show finger placement. The first switch to rifle during shotgun reload was rejected; the rifle was captured separately after reload. The repeatable tool now waits for reload completion.
- Muzzle regression in PIE: M1911 and rifle (22 each) gave civilian 40 → 18 → 0, hostile 44 → 22 → 0; revolver (30) gave 40 → 10 → 0 and 44 → 14 → 0. Shotgun (48 across 8 pellets) gave 40 → 0 and 44 → 0 at close range. Death flags set at zero. Rifle hostile used a fresh Play session because the first three guns exhausted the map's hostiles. This pass did not separately validate the fall-to-ragdoll timing.
- Cluster: one M1911 shot took the target from 40 to 18 with one wound; neighbour remained at 40 with no wounds. Discarded the subsequent miss check in that same scene: the staged neighbour was at 18 by the next test and the shot path wasn't recorded. Repeated on a clean map: the deliberate miss spent one round and all 26 civilians remained at full health. A revolver shot into the wall left the civilian behind it at 40, zero wounds.
- For manual verification, press Play in `L_LasVegas_Prototype`, move to clear pavement and try 2, 3, 4 and 5. Repeat the key sequence above, then release W **before** Ctrl and wait several seconds. Repeat while switching guns and tapping H twice. Orbit the left side before aiming, check the thumb and elbow during movement, and watch the support hand return after R. The test clips are full-body; check foot sliding through recoil/reload at foreground frame rate. Dedicated relaxed pistol/rifle idles and shotgun-specific handling clips are still absent. Shotgun uses the rifle family; revolver uses the pistol family. Milestone 7 remains open for the user's gameplay review.
