# Development roadmap

## Milestone 1 — One playable Las Vegas block in 1976

1. **Check the existing level.** Test walking, turning, jumping and landing. Keep the original map as a reference.
2. **Create a separate test map.** Use simple shapes for a road, sidewalks, a motel and a parking lot. Walk the entire block and check for gaps, blocked paths and camera clipping.
3. **Add a driveable car.** Enter from the sidewalk, steer around the block, brake, reverse, park and exit. Confirm that walking controls return.
4. **Add an interactive pedestrian.** Show a prompt nearby, trigger a greeting and hide the prompt when the player leaves. Repeat after driving.
5. **Give the block its period setting.** Add original motel signage, neon lighting and 1970s street details. Check visibility on foot and from the car.

The milestone passes when a player can walk to the car, drive a loop, park, get out and greet the pedestrian twice without restarting. Retest the original level afterward. Story missions are outside this milestone.

## Milestone 2 — Driveable vehicles

The [development log](DevelopmentLog.md) contains the implementation, controls, assets, handling values and test results. The Silverline prototype now uses Chaos Vehicles and three runtime parking positions in Las Vegas. Scripted gameplay checks passed. Visual, audio and driving-feel review remains open.

For sign-off, enter at Lucky Slice with F, accelerate with W, steer with A/D, stop and reverse with S, and test Left Shift for handbraking. Check the mouse camera, H horn, L lights and R recovery. Exit at low speed with F, walk to a different car and repeat. Confirm the old car stays parked and the original third-person map still plays normally.

## Milestone 3 — Pedestrian interaction

After vehicle sign-off, place one pedestrian near a safe sidewalk. Test a short greeting on foot, suppress it while driving and repeat after parking. Keep story progression out of this test.

## Milestone 4 — Vehicle handling refinements

Steering, handbrake and rear-grip changes are recorded in the [development log](DevelopmentLog.md). Hands-on driving review from Milestone 2 remains open.

## Milestone 5 — Pedestrians and NPC interactions

Las Vegas play now uses civilian pedestrians on sidewalk routes. Walkers spawn out of the player's immediate view, follow navigation, pause, and vary pace, mesh and greeting. On foot, approach a pedestrian until “Press E to Talk” appears, press E, then walk away to end the conversation. Driving suppresses the prompt. Horns, close passes and bumps make nearby pedestrians step aside. Mission NPCs, combat, police and story scenes are outside this milestone.

Headless gameplay checks passed for spawning, walking, talking, walk-away, vehicle entry and exit, horn reactions and bump reactions. The user later reported that Milestone 5 gameplay testing was complete. Detailed visual notes from that session were not included in the report.

## Milestone 6 — Civilian traffic and AI driving

Las Vegas play now includes civilian traffic on the existing road grid. `BP_CityMode` still starts pedestrians and the three Silverline cars, and it also starts `BP_TrafficManager`. About 18 AI cars spawn away from the player, follow right-hand lanes, choose straight, left or right exits, stop for Strip lights and avenue stop signs, and yield to nearby vehicles and pedestrians. Driver personality changes cruise speed, following gap and patience. Parked Silverlines remain the cars the player can enter.

The [development log](DevelopmentLog.md) records the lane graph, traffic rules, spawn settings and test results. Headless checks confirmed spawning, lane following, a straight intersection exit, a turn, light cycling, pedestrian reactions and a stable car count.

Manual play then found two visual bugs. Civilian drivers stood through the car roofs, and pedestrians slid without walk cycles. Those bugs are fixed: drivers now use a seated placeholder pose on configurable seat offsets, and pedestrians use `ABP_NPCLocomotion` driven by actual ground speed. Editor Play confirmed seated drivers, idle/walk/flee locomotion, traffic reactions, and player idle animation.

A later Milestone 6 pass fixed two more bugs. Vehicle mouse look could orbit left and right but not up or down, because `IMC_Vehicle_MouseLook` mapped only Mouse X. The chase camera now also pitches from Mouse Y, with limits of -35 to 25 degrees. Floating gray spheres were the unmaterialed traffic-light placeholders at the three Strip intersections. Those spheres stay hidden unless `DebugVisuals` is enabled on `BP_TrafficManager` or `BP_TrafficLight`. Editor Play confirmed vertical and horizontal vehicle look, enter and exit, on-foot look, driving, seated drivers, pedestrian idle/walk/run, talk with E, vehicle reactions, traffic spawning, hidden light spheres, and Blueprint compiles. The user later reported that Milestone 6 gameplay testing was complete.

## Milestone 7 — Combat and weapons

Las Vegas play now includes a reusable combat layer on the existing character, pedestrian, and traffic systems. The player can punch, block, equip distinct 1970s-style firearms, aim, fire, reload, and fight hostile NPCs spawned beside the east avenue. Health and damage are shared by the player, civilians, and hostiles. Civilians panic and flee from gunfire, melee, and an armed player. Civilian drivers stop, yield, or leave a danger area, then return to normal traffic.

A later Milestone 7 pass replaced the cube and cylinder weapon placeholders with separate M1911, revolver, shotgun, and rifle meshes, added spatial firearm audio, and changed NPC death so the existing fall animation leads into ragdoll. Defeated bodies stay on the ground until the population cleanup rules remove them.

A later Milestone 7 realism pass replaced cone firearm damage with per-shot hitscan traces, removed the oversized yellow projectile visuals, and added configurable blood, wound, and surface-impact effects. Each firearm keeps its own grip offsets and hold profile. Camera-channel traces now hit characters and stop on solid cover. A single shot damages only the actor actually hit.

The original left-hand IK pass measured wrist position only. It forced a fixed wrist rotation and twisted the left arm. The follow-up preserves the pistol animation's two-hand clasp for the M1911 and revolver. The shotgun and rifle use separate wrist targets, animated wrist rotation and the mannequin's left elbow plane. All four meshes have individual grip and muzzle fits. The M1911's loose magazine was seated in the grip.

The first speed-cap repair missed movement after key release. Armed walk and jog montages were applying root motion even after input stopped. Combat uses in-place copies now; `BP_ThirdPersonCharacter` controls walk (300 cm/s), Left Ctrl plus movement (600), and aim (180). PIE verified zero velocity and no continued displacement after W release on all four guns, including with Ctrl alone. Repeat the release test whenever changing armed locomotion assets.

Civilian health is 40 and hostile health is 44. The M1911, revolver, and rifle defeat those NPCs in two successful hits. A solid shotgun blast can defeat them in one hit.

The [development log](DevelopmentLog.md) records the combat architecture, controls, weapon assets, audio, death physics, hitscan damage, blood, surface impacts, left-hand IK, movement repair, damage rebalance, and test results. Editor Play confirmed walk and Left Ctrl run for every firearm, two-hit M1911, revolver, and rifle defeats, a one-hit solid shotgun blast, cluster and wall hit checks, melee, Silverline enter and exit, and ragdoll settle after death.

Manual gameplay review of weapon placement, firearm audio, death physics, blood, and combat feel is still open. The available hold clips are still ADS, walk, jog, fire, reload, and equip. There are no non-ADS pistol or rifle idle clips and no shotgun-specific hold clips. Do not mark Milestone 7 complete, and do not start Milestone 8, until that review is recorded.
