---
name: open-ui-swift-design
description: Build native iOS screens in Swift and SwiftUI that hold up next to the best shipping apps. Use when designing, building or polishing any iPhone or iPad UI (screens, flows, onboarding, paywalls, tab bars, sheets, settings, empty states), or when working on motion, gestures, navigation, typography, dark mode, Liquid Glass or perceived performance. Covers Apple platform conventions, semantic colors, system controls, navigation rules (push, sheet, full-screen cover, one-way doors), SwiftUI animation and gestures, state design, and a simulator loop that checks every screen in motion. Builds from a screenshot, mockup or recording that the user gives, or from real recordings found with open-ui-usage. Trigger on "build a screen", "build this screenshot", "make this screen better", "design the onboarding", "wire up this flow", "polish the UI", "make it feel native", "recreate this interaction in SwiftUI", or any iOS design or implementation task.
license: MIT
metadata:
  adapted-from: https://github.com/Appllama/appllama-skills (appllama-app-design-skill 1.3.0)
---

# Open UI Swift design

Users compare your screen with the best apps on their phone within seconds. This
skill sets the standard and the method to reach it.

## Study before you draw

Do not design a screen from memory when you can watch how a shipping app does it.

**If the user gives a screenshot, mockup or recording,** use it as the main
reference. Follow "Build from the user's image" below. Do not start with a library
search.

**If the user gives no reference,** search the library:

1. Use the **open-ui-usage** skill to find recordings of the interaction you need.
   Scan the search results, then take frames of the best ones.
2. Take the **pattern, not the pixels**: order of importance, control choices,
   what stays anchored, what moves, how long it takes.
3. Design your own screen on that pattern, in your product's voice.

If the library has nothing for your screen, say so. Use Apple's own apps and the
Human Interface Guidelines as the reference.

### Build from the user's image

1. **Read the image before you write code.** List the layout from top to bottom, the
   system control behind each part, the text style and the color role. Ignore a
   device frame, a background or a marketing caption around the screen. For sizes, a
   raw iPhone screenshot is 3 pixels per point (2 on iPhone SE, XR and 11). For any other image, scale it so that
   the screen is 402 pt wide, and call the sizes approximate.
2. **Know what the user wants.** "Build this" or "match this" makes the image the
   target: same layout, order and proportions. "Make this better" makes it the
   starting point: keep the purpose, name the problems and search the library for
   answers. If the request does not say, build it to match.
   When matching, the image wins over a style rule in this skill, such as a title in
   the navigation bar. Accessibility and working back navigation still apply. Tell the
   user where the image breaks a rule, such as low contrast.
3. **Use the project's tokens and components** where they come close to the image. If
   the image is a design for this project and differs from them on purpose, follow
   the image. Tell the user where the two disagree.
4. **List what the image does not show:** motion, what a tap does, the other theme,
   loading, empty and error states, long text. Design them with the rules in this
   skill, and tell the user which ones are your choices.
5. **When the image is the target, search only for those gaps,** such as the
   transition of a sheet. If the user says not to search, do not search.
6. **Another company's app:** build the pattern with the user's own name, copy and
   artwork. Do not copy logos, mascots or illustrations.
7. **Compare.** Take a screenshot of your version at the same screen size. Put it next
   to the user's image and fix the differences in position, size, weight and color.
   Your own names, copy and artwork are meant to differ.

If the user gives a recording, make a contact sheet of it with the `ffmpeg` command
in [simulator-loop.md](references/simulator-loop.md). Read its motion the same way as
a library clip.

## Platform baseline

Follow the project first. If it has an architecture, a design system, a button
style or a deployment target, use them. These defaults apply when it does not:

- **Swift 6** with strict concurrency. **SwiftUI** for screens. UIKit only for
  what SwiftUI cannot do, wrapped in a representable.
- **`@Observable`** models on the main actor. No `ObservableObject` in new code.
- **No third-party UI library** for something the system ships.
- **iOS 17 or later.** APIs in this skill work on iOS 17 unless a version is named.
  Guard newer ones with `if #available`, and design the fallback too.

APIs change every year. If you are not sure that a modifier exists or which
version it needs, check Apple's documentation before you write it.

## Native fidelity

Each of these is a defect if you break it, not a matter of taste.

1. **Semantic colors, both themes, from the first day.** Use `.primary`,
   `.secondary`, `Color(.systemBackground)`, `Color(.secondarySystemGroupedBackground)`
   and named asset-catalog colors with light and dark values. Never write a bare
   hex value in a view.
2. **System controls over rebuilt ones.** `Toggle`, `Slider`, `Picker`,
   `DatePicker`, `Menu`, `.contextMenu`. Restyle them with a style protocol such
   as `ToggleStyle` before you rebuild them.
3. **SF Symbols for icons.** They follow the text's weight and size. Do not mix
   icon families on one screen.
4. **Type is hierarchy.** Use text styles (`.largeTitle`, `.headline`, `.body`,
   `.footnote`) so that Dynamic Type works. For a custom font, use
   `.custom(_:size:relativeTo:)`. One display size per screen. Add
   `.monospacedDigit()` to anything that counts.
5. **Corners are continuous.** `RoundedRectangle(cornerRadius:)` and
   `.rect(cornerRadius:)` already are. `UIView` layers are not: set
   `cornerCurve = .continuous`. For nested shapes, inner radius = outer radius
   minus padding. On iOS 26, `ConcentricRectangle` does this for you.
6. **One elevation system.** Shadows show that something floats. They are not
   decoration.
7. **One spacing unit.** Choose 4 or 8 and use multiples of it. Use stack
   `spacing`, not padding on each child. Use `.contentMargins` or
   `.safeAreaPadding` on scroll views, so that content can scroll to the edge.
8. **Safe areas are part of the design.** Put a fixed bottom button in
   `.safeAreaInset(edge: .bottom)`. Never write a number for the notch, the
   Dynamic Island or the home indicator.
9. **Titles belong to the navigation bar.** Use `.navigationTitle` and `.toolbar`.
   A hand-built header loses the large-title collapse, the scroll edge effect and
   the back button's behavior.
10. **Haptics are punctuation.** Use `.sensoryFeedback`: `.selection` when a value
    passes a step, `.impact` when something snaps, `.success` or `.error` for a
    result. On the same frame as the visual, one for each thing that happens. If
    passing the threshold already ticked, do not tick again on release. Never on
    scroll.
11. **Format with the system.** `Text(price, format: .currency(code: code))`,
    `.number.notation(.compactName)`, `Text(date, format:)`. Do not build numbers
    or dates from strings.
12. **Size from the container.** Use `containerRelativeFrame`, `ViewThatFits` or
    `onGeometryChange`. Never `UIScreen.main.bounds`.

### Liquid Glass (iOS 26)

- Glass is for the layer of controls that floats above content: bars, floating
  buttons, a mini player. Standard bars, tab bars and sheets get it for free.
- Do not put glass on content cards, and do not stack glass on glass. Group nearby
  glass shapes in one `GlassEffectContainer`.
- Remove custom bar backgrounds before you add anything. They hide the system
  effect.
- Tint only the primary action: `.buttonStyle(.glassProminent)`.
- Check it with Reduce Transparency and Increase Contrast turned on.

## Navigation

For every transition, answer three questions. What is the new screen to this one?
Must the user be able to return? What does back do after that?

1. **Presentation is meaning.**

   | What it is | Use |
   |---|---|
   | One level deeper | `NavigationLink(value:)` in a `NavigationStack` |
   | A task with its own steps | `.sheet` with its own `NavigationStack`, Cancel and Done |
   | A short choice (filter, picker) | `.sheet` with `.presentationDetents` |
   | Full attention (camera, player, lesson) | `.fullScreenCover` with a clear Close |
   | Confirm something destructive | `.confirmationDialog` |
   | Actions on one item | `.contextMenu`, with `.swipeActions` on rows |
   | Share, photos, web page | `ShareLink`, `PhotosPicker`, `SFSafariViewController` |

2. **Push goes deeper. Replace moves on.** Append to the path when the user will
   want to come back. Set the path when they should not:
   `path = [.receipt(id)]`. Back undoes *navigation*. It never undoes *events*.
3. **One-way doors leave the stack.** Sign-in, finished onboarding, a purchase and
   a completed session must not be reachable with back. Switch the root view on
   session state. Do not push over the old screen:

   ```swift
   struct RootView: View {
       @Environment(Session.self) private var session

       var body: some View {
           switch session.state {
           case .resolving: LaunchView()      // matches the launch screen
           case .signedOut: SignInFlow()
           case .onboarding: OnboardingFlow()
           case .ready: MainTabs()
           }
       }
   }
   ```

   `.resolving` prevents a flash of the sign-in screen before home.
4. **Keep the user's place.** If one action needs sign-in or a purchase, present it
   over the current screen and then finish that action. Do not send the user home.
5. **Block back in two cases only:** a request in progress that cannot be undone,
   and unsaved work. Use `.interactiveDismissDisabled(hasChanges)` with a Cancel
   button that asks first. `.navigationBarBackButtonHidden()` also turns off the
   edge swipe, so do not use it only to restyle the button.
6. **Leave horizontal space for back.** On iOS 26 the back swipe can start
   anywhere in the content. Put horizontal paging in a `ScrollView`, which works
   with the system gesture. A custom drag to the right, such as swipe to accept,
   competes with it. Show that screen as a root or a cover, or set a rule against
   `interactiveContentPopGestureRecognizer` in UIKit.
7. **Tabs are peers.** Each `Tab` owns its own `NavigationStack` and path. Do not
   animate between tabs. A tap on the active tab goes to its root, then to the top.
8. **Links build the whole path.** A deep link sets the tab and the full path, so
   that back leads somewhere sensible.

## Do not look like a template

AI-built apps share a look. Each item here is banned unless the brand asks for it
and you can say why.

1. **No default AI styling.** Purple gradient buttons with a glow, glass on every
   card, mesh-gradient headers, confetti for small events, sparkles in headings.
2. **One accent color.** Set it once with `.tint`. Spend it on the main action,
   the active state and progress.
3. **One gray family.** Warm or cool, not both.
4. **One radius scale.** State it as a rule, such as "actions are capsules, cards
   are 16, inputs are 10", and keep to it.
5. **No emoji as icons.** Emoji can appear in content if the product's voice is
   playful. Never in bars, buttons or tabs.
6. **One label per intent.** "Get started", "Start now" and "Begin" are the same
   button. Choose one.
7. **Emphasis stays in the font family.** Use weight or italic.
8. **Design every state.** Loading has the shape of the final layout. Empty says
   how to fill it (`ContentUnavailableView`). Errors sit next to the problem and
   offer a way forward.
9. **Count before you run it.** Accent colors: 1. Radii outside the scale: 0. Emoji
   in controls: 0. Gradients with no reason: 0. Duplicate labels: 0. Hex values in
   views: 0.

## Motion

Decide in this order. [references/motion.md](references/motion.md) has the code.

1. **How often will the user see it?**
   - 100 times a day (tab switch, scroll, back): the system default and nothing
     else.
   - Tens of times (press, select): under 150 ms, barely visible.
   - Sometimes (sheet, toast): standard motion.
   - Rarely (first time, milestone): delight goes here.

   If you are not sure, remove the animation.
2. **What is it for?** Feedback, continuity, state change, explanation or delight.
   If you cannot choose one word, do not build it.
3. **Did a finger move it?** Then use a spring. It starts from where the object is,
   keeps the finger's speed and goes where the throw was heading. The user can
   catch it in flight. It bounces only if it was thrown.
4. **If no finger moved it,** use a strong ease-out under 300 ms. Exits are faster
   than entrances. Enter from scale 0.95 and transparent, never from 0.
5. **Press feedback starts on touch-down.** Scale to 0.97 for buttons and cards.
   Highlight the background for list rows.
6. **Respect Reduce Motion.** Replace your own movement with a fade. Leave system
   transitions to the system.
7. **Measure smoothness on a device,** in a Release build. The simulator cannot
   show it. See [references/performance.md](references/performance.md).

## State

- **One owner per fact.** `@State` for what only this view knows (open, focused).
  An `@Observable` model for the screen's data. `@Environment` for app-wide
  services. Do not copy a model value into `@State`.
- **One enum per load.** `loading`, `loaded(Value)`, `empty`, `failed(Error)`.
  Separate Booleans allow impossible combinations.
- **Load in `.task(id:)`.** It cancels when the view goes away or the id changes.
  Do not start a `Task` in `.onAppear`.
- **Update first, then confirm.** Show the result of a tap at once. If the request
  fails, put the old value back and say so.
- **Persist by kind.** `@AppStorage` for preferences, SwiftData or the project's
  store for data, Keychain for credentials.

## Perceived speed

- Use placeholders only when you know the shape of the content:
  `.redacted(reason: .placeholder)`. Never cover the whole screen with a spinner
  for a partial update.
- Use `List` for long, uniform rows, and `LazyVStack` for custom layouts. Give every
  row a stable `id`. Never use the array index.
- Decode images at the size you show them, off the main actor.
- Start loading the next screen's data before the push animation ends.

## The simulator loop

A screen does not exist until you have seen it run.

1. Build it and launch it in the iOS Simulator.
2. Take a screenshot and **look at it**: alignment, spacing, long text, dark mode,
   large Dynamic Type.
3. Record the whole flow as video. Play it once at full speed. Then read it frame
   by frame. Stills say nothing about motion.
4. Put your version next to the reference: the user's image, or the contact sheet of
   the recording you studied. For motion, compare the anchor, the order, the duration
   and how it settles.
5. Fix, run and look again. Repeat until you cannot find a flaw at 100% zoom.

Commands, checklist and devices:
[references/simulator-loop.md](references/simulator-loop.md).

**No Mac here?** Then you cannot run this loop. Say so, and give the user a list of
what is unverified. Do not call the screen finished.

## Definition of done, per screen

- [ ] You can name your reference: the user's image, the Open UI codes, or "the
      library had none"
- [ ] If the user gave an image, yours was compared with it side by side
- [ ] You can say what the screen is (root, push, sheet, cover), what back does,
      and that no one-way door reopens
- [ ] Light and dark checked in the simulator
- [ ] Dynamic Island, home indicator and keyboard checked
- [ ] Empty, loading, error and long-text states designed and seen
- [ ] The whole flow recorded and read frame by frame: no flashes, jumps or
      wrong-color frames
- [ ] Reduce Motion, VoiceOver order and labels, and Increase Contrast checked
- [ ] Accessibility text sizes do not break the layout
- [ ] Every tap target is at least 44 × 44 pt
- [ ] Artwork is one style, sharp at 3x, with no halos
- [ ] Hitches measured on a device, or listed as not measured

## References

| File | Read it when |
|---|---|
| [native-controls.md](references/native-controls.md) | You choose or wire a control, menu, sheet, form or tab bar |
| [motion.md](references/motion.md) | You write any animation, gesture or transition, or turn an Open UI clip into SwiftUI |
| [performance.md](references/performance.md) | Something hitches, launches slowly or uses too much memory |
| [image-assets.md](references/image-assets.md) | You make illustrations, icons or an app icon |
| [simulator-loop.md](references/simulator-loop.md) | You run, record and check a screen |
