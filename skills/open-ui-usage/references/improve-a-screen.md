# Make an existing screen better

The user has a screen and wants it better. "Better" means closer to the best
matching interactions in the library, in hierarchy, motion and feel. Prove it in
the simulator.

## 1. Diagnose before you search

Run the screen and check it against the definition of done in
open-ui-swift-design. Name the top 3 problems precisely:

- "No hierarchy. Three rows of text have the same weight."
- "The sheet appears with no transition."
- "The segmented control is hand-built and feels slow."

Search for answers to these problems, not for inspiration.

## 2. Build a reference board

Run several kinds of search. They find different clips.

- **By content:** `search workout summary`
- **By component and input:** `search --tag Graph --tag Scrub`
- **By app:** `search --app "Gentler Streak"`
- **By neighbor category:** a banking app's chart can teach a fitness app

Read 20 to 30 results as text. Take frames of the best 10. Keep the best 3 to 5
and write one line on why each one stays.

## 3. Write the target

Turn the board into a spec you can check against a screenshot or a recording:

| Part | Write down |
|---|---|
| Layout | Skeleton, order of importance, spacing unit |
| Controls | Which system control each one is |
| Color | Which semantic color plays which role |
| Motion | Trigger, anchor, what moves, duration, overshoot, reduced-motion version |
| States | Empty, loading, error, long text |
| Source | The reference code for each line you took from a clip |

Fit the spec to the project's own components and tokens. If the project has a
button style, use it.

## 4. Build and compare

1. Build it with **open-ui-swift-design**.
2. Run its simulator loop.
3. Record your version. Make a contact sheet of it at the same frame rate as your
   reference sheet. Put the two next to each other.
4. Compare anchor, order, duration and settling. Name the gap, fix it and record
   again.

Do not stop at "better than before". Stop when your version holds up next to the
best reference. If you cannot run a simulator here, say so and list what is
unverified.

## 5. Check the screens on each side

Walk one step before and one step after. Check the entrance, the exit, the state
that carries across and what back does. A screen can look right and still be
presented the wrong way.
