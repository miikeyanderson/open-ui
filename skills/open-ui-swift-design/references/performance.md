# Performance

Measure, fix one thing, measure again the same way. A claim needs two numbers:
before and after.

## Measure on a device

The simulator uses the Mac's processor. It can find a wrong frame. It cannot tell
you if a screen is smooth. Use a Release build on the slowest iPhone you support.

| Question | Tool |
|---|---|
| Which views update, and why? | Instruments, **SwiftUI** template |
| Where does the scroll or animation hitch? | Same template, Hitches track |
| What is the main thread doing? | Time Profiler |
| How long is the launch? | App Launch template |
| What grows in memory? | Allocations and Leaks |
| Is it getting worse over time? | `XCTHitchMetric` (iOS 26), `XCTApplicationLaunchMetric`, Xcode Organizer |

From the command line, with the app already running on the device:

```bash
xcrun xctrace list templates      # names change between Xcode versions
xcrun xctrace record --template 'SwiftUI' --device "$DEVICE_UDID" \
  --attach MyApp --time-limit 15s --output research/scroll.trace
```

## Targets

| What | Target | Source |
|---|---|---|
| Hitch rate while scrolling or animating | Under 10 ms per second is good. Over 50 needs work at once | Apple |
| Response to a tap | Under 100 ms | Apple |
| Main-thread work per update while scrolling | Under about 5 ms | Apple |
| One frame at 120 Hz | 8.3 ms | Arithmetic |
| First useful screen after a cold launch | Under 2 s on your slowest device | A default in this skill |

## Too many updates

This is the usual SwiftUI problem. The Instruments cause graph shows what
triggered each update.

- **State is too high.** Move a value to the smallest view that reads it. Drag
  offsets, timers and text fields are the common cases.
- **A view reads more than it needs.** With `@Observable`, a view updates only for
  the properties that its `body` reads. Pass the value, not the whole model.
- **`body` does work.** Move sorting, filtering, date formatting and decoding into
  the model. `body` can run many times per second.
- **Unstable identity.** `id: \.self` on changing values, `UUID()` made in `body`, or
  an array index throws away state and animation. Use a stable id.
- **`AnyView`** in rows hides the structure from SwiftUI. Use `@ViewBuilder` or
  `Group`.

To see why one view updates, put `let _ = Self._printChanges()` at the top of its
`body`. It is for debugging only. Remove it before you commit.

## Lists

- `List` reuses its rows. `LazyVStack` creates rows as they appear, but does not
  reuse them in the same way. For thousands of rows, start with `List`.
- Give each `ForEach` element one row view. If one element can make 0 or 2 rows,
  SwiftUI has to build them all to count them.
- Do not put a `GeometryReader` in each row.
- Do not put a lazy stack in a second scroll view on the same axis. It stops being
  lazy.

## Images

A 12-megapixel photo needs about 48 MB once decoded, whatever its size on screen.

```swift
/// Decodes at display size, off the main actor.
func thumbnail(for image: UIImage, side: CGFloat, scale: CGFloat) async -> UIImage? {
    await image.byPreparingThumbnail(
        ofSize: CGSize(width: side * scale, height: side * scale)
    )
}
```

- Keep the aspect ratio of the source when you choose the size.
- Read `@Environment(\.displayScale)` for the scale.
- Put thumbnails in an `NSCache`. Load them with `.task(id:)`, so that a row that
  scrolls away cancels its work.
- `AsyncImage` does not resize, and it keeps a cache only from iOS 27. Use it for a
  few images of the right size.

## Typing

If a key press feels late, the text state sits too high. Put the `TextField` and its
`@State` in a small view. Send the text to the model on submit, or after a pause:

```swift
struct SearchField: View {
    let onSearch: (String) async -> Void
    @State private var text = ""

    var body: some View {
        TextField("Search", text: $text)
            .task(id: text) {
                try? await Task.sleep(for: .milliseconds(250))
                guard !Task.isCancelled else { return }
                await onSearch(text)
            }
    }
}
```

`.task(id:)` also runs when the field first appears, with empty text. Treat that as
"no search".

## Launch

- Do only what the first screen needs. Start analytics, sync and remote
  configuration after it appears.
- Never wait for the network before you show the first screen. Show stored data and
  update it.
- Keep work out of `App.init` and out of default values of `@State`. With Xcode 26
  and earlier, `@State private var model = Model()` creates a new object each time
  the parent makes the view, then throws it away.

## Memory

Open and close the same screen 10 times. Memory must return to about where it
started. If it grows, look for:

- An escaping closure or a long-running `Task` that holds `self`.
- A `for await` loop started with `Task {}`. In `.task`, it ends with the view.
- An observer or a timer that nobody removes.
- Full-size images in a cache with no limit.
