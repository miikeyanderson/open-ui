# Motion in SwiftUI

Every example works on iOS 17 unless a version is named.

## Two kinds of motion

| Kind | What drives it | Use | Examples |
|---|---|---|---|
| **Direct** | A finger | A spring that keeps the finger's speed | Sheet drag, card swipe, slider snap |
| **Narrated** | The app | Ease-out, 150 to 300 ms | Toast, reveal, state change |

Do not mix them. A thrown card that closes on a fixed curve feels dead. A button
that springs for 800 ms feels like a toy.

## One vocabulary per app

Define the curves once and use the names everywhere:

```swift
extension Animation {
    /// Comes to rest without overshoot. The default for anything touched.
    static let settle = Animation.spring(duration: 0.4, bounce: 0)
    /// One small overshoot. Only after a throw.
    static let toss = Animation.spring(duration: 0.3, bounce: 0.2)
    /// Entrances that the app starts.
    static let enter = Animation.timingCurve(0.23, 1, 0.32, 1, duration: 0.25)
    /// Exits. Faster than entrances.
    static let exit = Animation.timingCurve(0.23, 1, 0.32, 1, duration: 0.18)
}
```

`duration` in a spring is how long it feels, not when it stops. These values are
starting points. Tune them against the clip you studied.

## Drag, throw and catch

A card that sits on the bottom edge and can be thrown away. For a real sheet, use
`.sheet`: it already does all of this.

```swift
struct DismissibleCard<Content: View>: View {
    let onDismiss: () -> Void
    @ViewBuilder let content: Content

    @State private var height: CGFloat = 0
    @State private var isDismissed = false
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @GestureState(resetTransaction: Transaction(animation: .settle))
    private var drag: CGFloat = 0

    var body: some View {
        content
            .onGeometryChange(for: CGFloat.self) {
                $0.size.height + $0.safeAreaInsets.bottom
            } action: {
                height = $0
            }
            .offset(y: isDismissed && !reduceMotion ? height : resisted(drag))
            .opacity(isDismissed && reduceMotion ? 0 : 1)
            .gesture(
                DragGesture()
                    .updating($drag) { value, state, _ in
                        state = value.translation.height
                    }
                    .onEnded { value in
                        if value.predictedEndTranslation.height > height / 2 { dismiss() }
                    }
            )
            .accessibilityAction(.escape) { dismiss() }
    }

    private func dismiss() {
        guard !isDismissed else { return }
        withAnimation(.settle) {
            isDismissed = true
        } completion: {
            onDismiss()
        }
    }

    /// Follows the finger downward. Resists when pulled up, and never passes 200 pt.
    private func resisted(_ distance: CGFloat) -> CGFloat {
        distance >= 0 ? distance : distance / (1 - distance / 200)
    }
}
```

Why it works:

- **`@GestureState` resets by itself,** also when the system cancels the gesture.
  With `@State` and `.onEnded`, a cancelled drag leaves the card stuck.
- **The speed carries over.** SwiftUI measures the speed inside `.updating` and
  `.onChanged`, and the release spring starts with it. Do not animate the drag
  itself. The card would trail the finger, and SwiftUI would stop measuring.
- **`predictedEndTranslation` decides.** It includes the speed, so a short flick
  commits and a slow drag that goes back does not.
- **SwiftUI state holds the destination,** not the value on screen. A new drag
  takes over smoothly because the spring retargets. Do not try to read the
  on-screen offset.

`onDismiss` runs last because it removes the view. If the gesture decides something,
such as archive or accept, save that in `dismiss()` before the animation.

A vertical drag inside a `ScrollView` competes with scrolling. Put the gesture on a
handle, or use a sheet.

### A stack of cards

A deck needs four things that one card does not:

1. **Two lists.** Keep the waiting cards and the cards that are leaving. On commit,
   move the item from one to the other in the same `withAnimation`. Remove it in
   `completion`.
2. **One identity.** Draw both lists in one `ForEach`, with the item's own id. Then
   the leaving card continues from the finger instead of starting again.
3. **No waiting.** Save the decision at commit. The next card takes a drag while the
   first one is still leaving.
4. **Buttons that do the same.** Call the same function from the drag, from two
   visible buttons and from two `.accessibilityAction(named:)`.

Commit when `abs(predictedEndTranslation.width)` passes half of the width, in the
direction of the drag. Show the result on the card before release. Clips
`1281036628` and `1303477407` show the full pattern, with a cancel.

## Press feedback

```swift
struct PressScaleStyle: ButtonStyle {
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(configuration.isPressed && !reduceMotion ? 0.97 : 1)
            .opacity(configuration.isPressed ? 0.9 : 1)
            .animation(.easeOut(duration: 0.12), value: configuration.isPressed)
    }
}
```

Use a `Button` with a style. `.onTapGesture` has no press state, no VoiceOver
button trait and no keyboard support.

## Enter and exit

```swift
struct ToastHost: View {
    let message: String?
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    private var transition: AnyTransition {
        if reduceMotion { return .opacity }
        return .asymmetric(
            insertion: .scale(scale: 0.95).combined(with: .opacity).animation(.enter),
            removal: .opacity.animation(.exit)
        )
    }

    var body: some View {
        ZStack(alignment: .bottom) {
            if let message {
                Toast(message: message).transition(transition)
            }
        }
        .animation(.enter, value: message)
    }
}
```

- **Let the container that stays own the animation.** A curve set on the view inside
  the `if` leaves the tree together with that view.
- **Grow from the source.** For a menu or a popover, set the scale anchor to the
  corner nearest to the button.
- **Limit a stagger.** Delay each item by about 40 ms, for the first 8 items. Show
  the rest together. Run it on first appearance only.
- **Animate a value, not the world.** Use `.animation(_:value:)` or
  `withAnimation`. `.animation(_:)` without a value is deprecated.

## Shared elements

**Between screens,** iOS 18 has the zoom transition. The user can drag it back:

```swift
@Namespace private var photos

NavigationLink(value: photo) {
    Thumbnail(photo: photo)
        .matchedTransitionSource(id: photo.id, in: photos)
}

// On the destination:
PhotoDetail(photo: photo)
    .navigationTransition(.zoom(sourceID: photo.id, in: photos))
```

**Inside one screen,** use `matchedGeometryEffect`. Keep one source per id. Match
the corner radius and the aspect ratio of both shapes, or the eye sees two
objects.

## Scroll-linked effects

Use the lightest tool that works:

| Need | Use | From |
|---|---|---|
| Fade or scale rows at the edges | `.scrollTransition` | iOS 17 |
| Parallax or stretch, based on position | `.visualEffect` | iOS 17 |
| Something changes after a threshold | `.onScrollGeometryChange`, returning a `Bool` | iOS 18 |
| Something changes while scrolling | `.onScrollPhaseChange` | iOS 18 |
| Snap to items | `.scrollTargetLayout()` and `.scrollTargetBehavior(.viewAligned)` | iOS 17 |
| Large title, bar blur, tab bar that shrinks | The system. Do not rebuild them | |

```swift
// Stretches a header image when the user pulls down.
HeaderImage()
    .visualEffect { content, proxy in
        let pull = max(0, proxy.frame(in: .scrollView).minY)
        return content.scaleEffect(1 + pull / max(proxy.size.height, 1), anchor: .bottom)
    }

// Sets state once per crossing, not on every frame.
ScrollView { content }
    .onScrollGeometryChange(for: Bool.self) { geometry in
        geometry.contentOffset.y + geometry.contentInsets.top > 8
    } action: { _, isScrolled in
        showsDivider = isScrolled
    }
```

Never store the raw scroll offset in `@State`. It runs `body` on every frame.

## Small state changes

```swift
Text(score, format: .number)
    .monospacedDigit()
    .contentTransition(.numericText(value: Double(score)))
    .animation(.settle, value: score)

Image(systemName: isSaved ? "bookmark.fill" : "bookmark")
    .contentTransition(.symbolEffect(.replace))
    .animation(.default, value: isSaved)     // without an animation, it just cuts
    .sensoryFeedback(.selection, trigger: isSaved)

Image(systemName: "bell")
    .symbolEffect(.bounce, value: unreadCount)
```

## From an Open UI tag to SwiftUI

Take the timing and the anchor from the clip. Take the tool from here.

| Open UI tag | Start with |
|---|---|
| Bottom Sheet, Modal | `.sheet`, `.presentationDetents`, `.presentationBackgroundInteraction` (16.4) |
| Drag, Swipe, Flick | `DragGesture` and `@GestureState`. For rows, `.swipeActions` |
| Card Stack | See "A stack of cards" above |
| Carousel, Gallery | Horizontal `ScrollView`, `.scrollTargetBehavior(.viewAligned)`, `.scrollTransition` |
| Shared Element, Zoom | `.navigationTransition(.zoom)` (18), `matchedGeometryEffect` |
| Morph | `matchedGeometryEffect`, an animated `Shape`, `glassEffectID` (26) |
| Counter, Ticker | `.contentTransition(.numericText(value:))` |
| Checkmark, Draw | `.trim(from:to:)` on a `Shape`, or a symbol effect |
| Sequence | `.phaseAnimator`, or `.keyframeAnimator` for exact times |
| Stagger, Reveal | `.transition` with a delay per index |
| Pulse, Wiggle, Bounce, Icon | `.symbolEffect` for symbols, `.phaseAnimator` for other views |
| Progress, Graph, Scrub | `ProgressView`, Swift Charts, `.chartXSelection(value:)` |
| Slider, Picker | `Slider`, `Picker`. Restyle before you rebuild |
| Flip, 3D | `.rotation3DEffect`. RealityKit for a real model |
| Parallax, Scroll | `.visualEffect`, `.scrollTransition` |
| Particles, Confetti | `TimelineView(.animation)` and `Canvas`. Stop it when it ends |
| Long Press, Hold | `LongPressGesture`, or `.onLongPressGesture(…onPressingChanged:)` for hold progress |
| Pinch | `MagnifyGesture` |
| Pull | `.refreshable` |
| Shimmer, Loading | `.redacted(reason: .placeholder)` first. Add shimmer only if the wait is long |
| Tooltip | TipKit, or `.popover` |
| Navigation Bar, Tabs | `.toolbar`, `TabView`. Do not rebuild them |
| Liquid Glass | `.glassEffect`, `GlassEffectContainer` (26) |
| Gyroscope | Core Motion. Off when Reduce Motion is on |

## Worked example: from a clip to code

Clip `1889105194`, the Apple Music queue. The frames show that the controls slide
down by about half of their height and fade out in 0.2 s. They return in 0.3 s.
They leave when the user picks up a row to reorder it, and return when the row drops.

`.onMove` reports only the drop, not the pick-up. So this example hides the controls
while the list scrolls. That is a change from the clip, and your notes must say so. It
needs iOS 18.

```swift
struct QueueScreen: View {
    let tracks: [Track]

    @State private var isScrolling = false
    @State private var controlsHeight: CGFloat = 0
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.accessibilityVoiceOverEnabled) private var voiceOver

    private var controlsAway: Bool { isScrolling && !voiceOver }

    var body: some View {
        List(tracks) { track in
            TrackRow(track: track)
        }
        .contentMargins(.bottom, controlsHeight, for: .scrollContent)
        .onScrollPhaseChange { _, phase in
            // `phase.isScrolling` is also true for a finger that only rests on the list.
            isScrolling = phase != .idle && phase != .tracking
        }
        .overlay(alignment: .bottom) {
            PlaybackControls()
                .onGeometryChange(for: CGFloat.self) { $0.size.height } action: { controlsHeight = $0 }
                .offset(y: controlsAway && !reduceMotion ? controlsHeight / 2 : 0)
                .opacity(controlsAway ? 0 : 1)
                .allowsHitTesting(!controlsAway)
                .animation(.easeOut(duration: controlsAway ? 0.2 : 0.3), value: controlsAway)
        }
    }
}
```

- **The margin is constant,** so the list does not jump when the controls leave.
- **With Reduce Motion,** the controls only fade.
- **With VoiceOver,** the controls stay. A control that vanishes while someone
  moves through a list cannot be found again.

## Reduce Motion

Read `@Environment(\.accessibilityReduceMotion)`. Remove movement, scale, rotation
and parallax. Keep a short fade, so that the change is still visible. Do not remove
haptics or progress. This is an accessibility requirement.

## Keep it smooth

- Animate `offset`, `scaleEffect`, `rotationEffect` and `opacity`. Animating
  `frame`, `padding` or font size runs layout on every frame.
- Keep the changing value in the smallest view that draws it. If a drag offset
  lives in the screen, the whole screen updates on every frame.
- Large blurs and shadows on moving views are expensive. So are masks.
- If it hitches, measure first: [performance.md](performance.md).
