# System controls

Most of a good iOS app is made of controls that the system already ships. They
bring haptics, VoiceOver, Dynamic Type, right-to-left layout and next year's
design for free. Rebuild one only when the design needs something it cannot do.

## Choose the control

| Need | Use | Notes |
|---|---|---|
| On or off | `Toggle` | Takes effect at once. If it needs a Save button, it is not a toggle |
| One of 2 to 5, all visible | `Picker` with `.pickerStyle(.segmented)` | One word per option |
| One of many | `Picker` with `.menu` or `.navigationLink` | Menu up to about 10. Above that, push a list |
| A value in a range | `Slider` | Show the number next to it. For exact steps, add `Stepper` |
| Date or time | `DatePicker` | `.graphical` for a calendar, `.compact` in a form |
| Actions on one item | `.contextMenu` | Every action must also exist somewhere visible |
| A few actions behind a button | `Menu` | |
| Quick actions on a row | `.swipeActions` | The full swipe runs the first action. Outside a `List`, needs iOS 27 and `.swipeActionsContainer()` |
| Confirm something destructive | `.confirmationDialog` | Name the result: "Delete 3 photos" |
| Something the user must read now | `.alert` | Rare. Never for success |
| Search | `.searchable` | |
| Refresh | `.refreshable` | Shows its own spinner until the work ends |
| Nothing to show | `ContentUnavailableView` | Add the button that fills it |
| Share | `ShareLink` | |
| Pick a photo | `PhotosPicker` | Needs no permission |
| Show a web page | `SFSafariViewController`, wrapped | Use `openURL` to leave the app |
| Sign in with Apple | `SignInWithAppleButton` | |
| Subscribe | `SubscriptionStoreView`, or StoreKit 2 with your own layout | |
| Haptics | `.sensoryFeedback` | |

## Destructive actions

A menu item with `role: .destructive`, then a confirmation. If the action can be
undone, skip the confirmation and offer Undo.

```swift
struct NoteCard: View {
    let note: Note
    let onDelete: () -> Void
    @State private var asksToDelete = false

    var body: some View {
        NoteSummary(note: note)
            .contextMenu {
                ShareLink(item: note.text)
                Button("Delete", systemImage: "trash", role: .destructive) {
                    asksToDelete = true
                }
            }
            .confirmationDialog(
                "Delete this note?",
                isPresented: $asksToDelete,
                titleVisibility: .visible
            ) {
                Button("Delete note", role: .destructive, action: onDelete)
            }
    }
}
```

## Sheets

- **Detents** follow the content: `.medium`, `.large`, or `.height(_:)` from a
  measured height. A guess like 37% looks like a guess.
- **Scrolling inside a sheet.** At a smaller detent, a swipe up makes the sheet
  bigger first. If the content should scroll first, use
  `.presentationContentInteraction(.scrolls)` (iOS 16.4).
- **Use the screen behind.** `.presentationBackgroundInteraction(.enabled(upThrough: .medium))`
  (iOS 16.4) keeps a map usable behind its sheet.
- **Show the grabber** with `.presentationDragIndicator(.visible)` when there is
  more than one detent.
- **On iOS 26,** a sheet at a partial height has a glass background. Remove your own
  `.presentationBackground`, or the glass does not show.
- **One sheet at a time.** Drive it with `.sheet(item:)` and an enum, not with
  several Booleans. A second step belongs in a `NavigationStack` inside the sheet.
- **Test with the keyboard open.** Many sheet bugs are keyboard bugs.

## Forms and text

```swift
struct SignInForm: View {
    enum Field { case email, code }

    @State private var email = ""
    @State private var code = ""
    @FocusState private var focus: Field?
    let onSubmit: (String, String) -> Void

    var body: some View {
        Form {
            LabeledContent("Email") {
                TextField("name@example.com", text: $email)
                    .textContentType(.emailAddress)
                    .keyboardType(.emailAddress)
                    .textInputAutocapitalization(.never)
                    .autocorrectionDisabled()
                    .focused($focus, equals: .email)
                    .submitLabel(.next)
                    .onSubmit { focus = .code }
            }
            LabeledContent("Code") {
                TextField("6 digits", text: $code)
                    .textContentType(.oneTimeCode)
                    .keyboardType(.numberPad)
                    .focused($focus, equals: .code)
            }
        }
        .scrollDismissesKeyboard(.interactively)
        .safeAreaInset(edge: .bottom) {
            Button("Continue") { onSubmit(email, code) }
                .buttonStyle(.borderedProminent)
                .controlSize(.large)
                .disabled(email.isEmpty || code.isEmpty)
                .padding()
        }
        .onAppear { focus = .email }
    }
}
```

- Set `textContentType` and `keyboardType` on every field. AutoFill depends on them.
- Give a field a visible label. A placeholder disappears when the user types.
- Check a field when the user leaves it or submits, not on each key. Keep the error
  under the field until it is fixed.
- SwiftUI moves content away from the keyboard by itself. Do not observe keyboard
  notifications. A `.safeAreaInset` button rides on top of the keyboard.
- `.numberPad` has no return key. The button must stay visible above it.

## Tab bar

```swift
struct MainTabs: View {
    enum Section: Hashable { case today, library, search }
    @State private var selection: Section = .today

    var body: some View {
        TabView(selection: $selection) {
            Tab("Today", systemImage: "sun.max", value: .today) { TodayTab() }
            Tab("Library", systemImage: "books.vertical", value: .library) { LibraryTab() }
            Tab(value: .search, role: .search) { SearchTab() }
        }
    }
}
```

- `Tab` needs iOS 18. Use `.tabItem` and `.tag` for iOS 17.
- Use 3 to 5 tabs, each with a short label. A tab goes to a place. It never runs an
  action such as "New".
- Give the plain symbol. The system chooses the filled variant.
- Each tab view owns its `NavigationStack`. Do not wrap the `TabView` in one.
- On iOS 26, `.tabBarMinimizeBehavior(.onScrollDown)` shrinks the bar, and
  `.tabViewBottomAccessory` holds a mini player.

## If you do rebuild a control

1. Keep a real control under the design. A custom `ToggleStyle` is still a `Toggle`
   for VoiceOver.
2. If that is not possible, use `.accessibilityRepresentation { Slider(…) }`, so
   assistive technology sees the standard control.
3. Match the system's haptic and timing. Record the real control in the simulator,
   make a contact sheet and copy its numbers.
4. Keep the tap target at 44 × 44 pt or more, even if the drawing is smaller. Use
   `.contentShape` to extend it.
