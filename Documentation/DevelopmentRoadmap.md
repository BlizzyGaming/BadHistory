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
