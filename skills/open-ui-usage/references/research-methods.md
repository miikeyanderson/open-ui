# Research a flow, a component or a gesture

## Rules for every study

- **Start with a question.** "Where does the Skip button go in onboarding?" gives
  you a spec. "Onboarding inspiration" gives you a folder of images.
- **Compare apps before you go deep on one.** One app shows its taste. Five apps
  show the convention. Where they agree, break the convention only on purpose.
  Where they differ, you have a real choice to make.
- **Pick one close match and one that disagrees.** The second one shows you
  which parts of the pattern matter.
- **Weigh the evidence.** A clip proves that an app shipped an interaction. It
  does not prove that the interaction works well or makes money.
- **Stop when new clips no longer change your spec.**

## Study a flow

The library has no ordered flows. Build one from single clips.

1. Find the apps with the most clips for that flow:
   `apps --tag Onboarding --category "Health & Fitness"`.
2. List each app's clips: `search --app ShutEye --tag Onboarding`.
3. Take frames of each one. Work out the order from the content: progress bars,
   step counts, back buttons. Mark the order as your inference.
4. Chart 3 to 5 apps side by side:

| Step | App A | App B | App C | What the step asks for | What it gives back |
|---|---|---|---|---|---|

5. Note how each step appears: push, sheet, full-screen cover or overlay. The
   transition shows you. A screen that slides in from the right is a push. A
   screen that rises over a dimmed one is a sheet.

Tags that match common flows:

| Flow | Tags |
|---|---|
| First launch | `Splash`, `Intro`, `Get Started` |
| Onboarding | `Onboarding`, `Setup`, `Permissions` |
| Paywall | `Pricing`, or the words `paywall`, `trial`, `subscribe` |
| Success and reward | `Success State`, `Reward`, `Streak`, `Confetti` |
| Look back | `Recap`, `Story`, `Stats` |
| Nothing there, or something broke | `Empty State`, `Error State`, `Loading` |

## Study a component

1. Search its tag: `Bottom Sheet`, `Picker`, `Slider`, `Tabs`, `Segmented Control`,
   `Tooltip`, `Toast`, `Menu`, `Calendar`, `Graph`, `Card Stack`.
2. Add a second tag for the input or effect: `--tag Slider --tag Drag`.
3. Take frames of 5 to 8 clips and record numbers: item count, label length,
   placement, active state, what gets an icon and what gets text.
4. Convert sizes only when the full device width is in frame. Divide the
   component's width by the screen's width, then multiply by 402 pt (iPhone 17
   Pro). Call the result approximate. The clips come from different iPhones.

## Study a gesture

A gesture has six parts. Look for a clip that shows each one.

| Part | What to look for |
|---|---|
| Rest | Does anything hint that you can drag it? |
| Track | Does the object stay under the finger? What else moves with it? |
| Threshold | Does something change before release: color, size, a label? |
| Release | Can you see it? If not, your duration includes finger time. Say so |
| Commit | Where does it go after release, and how long does it take to settle? |
| Cancel | What happens on a short drag? |

Look for a cancel first. Some clips show one between two commits. If yours does not,
design the cancel yourself and say in your notes that you did.
