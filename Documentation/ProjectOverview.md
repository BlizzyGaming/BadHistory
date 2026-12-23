# The Life We Left Behind

A third-person open-world crime game set in Las Vegas in 1976. The gameplay prototype will test walking, driving and talking to people on a single city block.

## Open the project

Open [MyProject.uproject](../MyProject/MyProject.uproject) in Unreal Engine 5.9. The internal project name is MyProject. The project uses Blueprints and has no project C++ module.

## Existing controls and assets

The editor and game start in `/Game/ThirdPerson/Lvl_ThirdPerson`. In the Content Browser, open ThirdPerson → Blueprints.

- **BP_ThirdPersonGameMode** selects the player character and controller.
- **BP_ThirdPersonPlayerController** adds the default and mouse-look input mappings.
- **BP_ThirdPersonCharacter** handles movement, jumping and camera input. Input actions and mappings live under Content → Input.

Press Play, click inside the game view, then try WASD, mouse look and Space. Press Esc to stop. Record any issues in the [development log](DevelopmentLog.md).

For Las Vegas, open Content → LasVegas → Maps → `L_LasVegas_Prototype`. Pedestrians walk the sidewalks. Civilian traffic uses the road lanes. On foot, approach a pedestrian until “Press E to Talk” appears, then press E. Vehicle controls are unchanged: F to enter or exit a parked Silverline, and H for the horn.

On foot, Left Mouse punches or fires, Right Mouse blocks or aims, R reloads, H holsters or redraws the last weapon, and 1 through 5 select unarmed, M1911, revolver, shotgun, or rifle. Each firearm uses its own mesh, grip offsets, and spatial fire, reload, and empty sounds. Firearm shots are hitscan traces from the muzzle toward the camera aim point. A normal shot damages only the actor it hits. Valid hits can spawn short blood or surface-impact effects. Talk with E while unarmed or holstered. Three hostile test NPCs stand beside the east avenue. Defeated NPCs keep the existing fall animation, then settle with ragdoll physics and remain on the ground.

## Version control

Keep the project descriptor, Config and all Content together, including external actors and objects. Git LFS handles binary assets when staged. Generated files in Saved and Intermediate stay local. On a new computer, install Git LFS before cloning and run `git lfs pull` inside the clone before opening the editor.
