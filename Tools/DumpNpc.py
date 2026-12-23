"""Read pedestrian Blueprint graphs through the Blueprint DSL toolset. Does not save."""
import json
import unreal as u

out_path = r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\Tools\_npc_dsl.txt"
paths = [
    "/Game/Pedestrians/BP_Pedestrian.BP_Pedestrian",
    "/Game/Pedestrians/BP_Population.BP_Population",
    "/Game/Pedestrians/BP_CityMode.BP_CityMode",
    "/Game/Pedestrians/BP_StreetHUD.BP_StreetHUD",
    "/Game/Pedestrians/BP_WalkRoute.BP_WalkRoute",
]
names = [
    "BlueprintToolsets.BlueprintDslToolset",
    "BlueprintDslToolset",
]
chunks = []
registry = u.ToolsetRegistry
chunks.append("registry methods: " + ", ".join(x for x in dir(registry) if "tool" in x.lower() or "exec" in x.lower()))
probe = None
for name in names:
    try:
        probe = registry.execute_tool(name, "Docs", "{}")
        chunks.append("DOCS VIA " + name + " type " + str(type(probe)))
        chunks.append(str(probe)[:1500])
        tool_name = name
        break
    except Exception as exc:
        chunks.append("DOCS FAIL " + name + " " + repr(exc))
else:
    tool_name = None

if tool_name:
    for path in paths:
        payload = json.dumps({"assetPath": path, "scope": "", "bIncludePositions": False})
        chunks.append("\n======== " + path)
        try:
            result = registry.execute_tool(tool_name, "Read", payload)
            text = str(result)
            chunks.append("len " + str(len(text)))
            chunks.append(text)
        except Exception as exc:
            chunks.append("READ FAIL " + repr(exc))

with open(out_path, "w", encoding="utf-8") as handle:
    handle.write("\n".join(chunks))
u.log("DSL WROTE " + out_path)
