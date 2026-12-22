# How the tests worked

## Chicken coops

Each model wrote a Blender script for a wooden coop, starting from an empty scene. Both got the same brief, hen measurements and pictures. After the first build they saw three renders and their own test results, then could revise once.

We built every script in a fresh Blender 5.3.1 process, reopened the saved file and measured it:

| Test | Points | What it checks |
|---|---:|---|
| Door | 15 | Covers the opening, hinges at the jamb, swings without hitting anything |
| Ramp | 15 | Supports the hen, stays under 18°, meets the ground and the doorway |
| Route | 20 | The hen gets in, turns round and gets out |
| Nests | 15 | Two separate nests she can reach and stand in |
| Roof | 15 | Sits properly, lifts off and goes back |
| Structure | 10 | Size, supports and walls |
| Looks | 10 | Charm, craft and readability, judged blind |

The hen is a rigid shape moved along a path in small steps. This is not a physics simulation, and it says nothing about real animals.

### What changed between rounds

- **Round 1:** no tools. One script, then one revision.
- **Round 2:** live Blender access, with 24 calls and 25 minutes per model.
- **Round 3:** the same, plus prompting advice from each model's maker.

Several things changed at once, so the rounds don't show what caused an improvement.

### Where the scoring is debatable

- **Looks were judged by Astra.** Each build had one anonymous Astra reviewer who didn't know who made it. That is the same model family as one contestant.
- **The round 3 result rests on a narrow rule.** Opus made each leg from wood standing on stone. They touch, but our rule wants one connected piece from ground to floor. The brief didn't spell that out. It cost three points, and Astra won by one.
- **One roof penalty looks wrong.** Opus's first round 3 build lost 10 points for a collision we couldn't reproduce as a real overlap. We froze the scores before the runs, so it stands.
- **Round 3 had a rule slip.** Opus imported Python's `time` module in two test probes, which wasn't allowed. Its submitted scripts didn't use it.

Before any model ran, review caught two bugs in the scorer: it failed a correct ramp and gave points for nests buried in the floor. Both were fixed first.

## Nono's Cookie Break

Both models received a scene with planted faults. They had to find the faults, rebuild positions from pictures and repair the animation. Of the 100 points, 82 were measured across 91 samples of the animation and 18 were judged blind.

Both scored 82 out of 82 on their first edit. The final edit counted. Opus's revision put the cookie's rim 1.26 cm into each mitten, over the 1 cm limit, and lost all 20 grip points. Both got 15 out of 18 for looks.

## Characters

Astra and Opus got the same three reference pictures of Miyabi. Opus declined to recreate the character and made its own. We compared craft and motion, not likeness, and gave no score.

Astra finished in 19 minutes and Opus in 4 hours 38 minutes. Those times include rendering, and the two used different renderers on a shared machine, so they are not a speed comparison.

The two Nono films are not a controlled test either. They differ in length, and Astra's version also changed the doll and rig.

## Unreal looks

One rigged character, 264 frames, Unreal Engine 5.9. Each figure is the median of 240 warmed samples on an RTX 5070 Ti, with no recording running. This was a lab scene, not a game level.

## Blender MCP servers

One scripted run each with [Blender Lab MCP](https://projects.blender.org/lab/blender_mcp) 1.0.3 and [Rust Blender MCP](https://github.com/EL4CTEO/rust-blender-mcp) 0.6.0, using the same starting file. No AI model was involved. Lab ran first, and rendering took most of the time. Treat the speed gap as noise until someone repeats it.
