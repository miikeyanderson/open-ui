# The simulator loop

A screen is finished when it passes this list in a running app, not when it
compiles. You need a Mac with Xcode. If you do not have one, stop here and tell the
user what is unverified.

## Run it

If the project has its own build script or tool, use that. If not:

```bash
xcrun simctl list devices available          # copy one UDID
UDID=<that value>

xcrun simctl boot "$UDID"; open -a Simulator
xcodebuild build -scheme MyApp -destination "id=$UDID" -derivedDataPath build
xcrun simctl install "$UDID" build/Build/Products/Debug-iphonesimulator/MyApp.app
xcrun simctl launch "$UDID" com.example.MyApp
```

Use the UDID in every command. `booted` picks any simulator that is running, so it
can pick the wrong one.

## Look at it

```bash
xcrun simctl status_bar "$UDID" override --time 9:41 --batteryLevel 100
xcrun simctl io "$UDID" screenshot shot.png

xcrun simctl ui "$UDID" appearance dark      # or light
xcrun simctl ui "$UDID" content_size accessibility-extra-large   # reset with: large
xcrun simctl ui "$UDID" increase_contrast enabled                # or disabled
xcrun simctl openurl "$UDID" "myapp://item/42"
```

Turn on Reduce Motion and Reduce Transparency in the simulator's Settings app, under
Accessibility.

**Open each screenshot.** Do not trust your memory of the code. Fix a few things,
then look again. Do not collect 10 fixes for one look.

## Record it

```bash
xcrun simctl io "$UDID" recordVideo --codec h264 --force flow.mp4
```

Start it, use the app, then stop it with Control-C. From a script, send `SIGINT`.
Any other signal leaves a broken file.

`simctl` cannot tap or swipe. Drive the flow with an XCUITest, a UI tool that you
have, or ask the user to do it while you record. A UI test also repeats the flow the
same way each time.

Then make the same kind of contact sheet as `openui.py frames`:

```bash
ffmpeg -ss 1.0 -t 0.4 -i flow.mp4 -vf "fps=30:round=down,scale=360:-1,tile=4x3" sheet-%02d.png
```

Set `-ss` and `-t` to one transition. Use the same frame rate as your Open UI sheet,
then compare the two side by side.

Record all of this:

- Every push, sheet, cover and tab change.
- Every way back: button, edge swipe, swipe-down, tap on the active tab.
- After each one-way door, an attempt to go back. It must fail.
- A sheet that is dragged and let go before it commits.
- The keyboard, opening and closing.
- Fast taps, interrupted gestures and hard flings at both ends of a list.

Watch it twice: at full speed for feel, then frame by frame. Look for flashes,
wrong-theme frames, jumps, content that moves after it appeared, and springs that
overshoot into other content.

**What the simulator cannot show:** real frame rate, haptics, camera, and how it
feels under a thumb. Test those on a device, or report them as not tested.

## Checklist

**Layout**
- [ ] Content passes under the bars with the system effect, not a hard edge
- [ ] The bottom button clears the home indicator and the keyboard
- [ ] Icons and text line up. Centered things look centered at 200% zoom
- [ ] All spacing comes from one unit
- [ ] Text at twice the length wraps or truncates on purpose
- [ ] German and a right-to-left language work, if you localize
- [ ] Empty, loading and error states were forced and seen

**Theme and type**
- [ ] Light and dark
- [ ] Dynamic Type at `large` and `accessibility-extra-large`
- [ ] Increase Contrast and Reduce Transparency
- [ ] Contrast of at least 4.5 to 1 for body text (WCAG AA)

**Motion, from the recording**
- [ ] An entrance plays once, and not again after going back
- [ ] Dragged objects stay under the finger. Release keeps the speed. Cancel settles
- [ ] Nothing pops at the start or the end of an animation
- [ ] The layout moves with the keyboard, and the focused field stays visible
- [ ] With Reduce Motion, movement becomes a fade

**Interaction**
- [ ] Tap targets are at least 44 × 44 pt, and every press shows
- [ ] Two fast taps do not open two screens or send two requests
- [ ] The edge swipe works on every pushed screen
- [ ] VoiceOver reads each control once, in order, with a useful label

**State**
- [ ] Leave the app mid-flow and return: nothing is lost
- [ ] Quit and relaunch: saved data returns, open sheets do not
- [ ] With no network, an action waits or fails with a message. It never fails
      silently

## Devices

| Simulator | Why |
|---|---|
| The newest iPhone Pro | Main target |
| The smallest iPhone that your deployment target supports | Tight layout |
| The oldest iOS version that you support | `#available` fallbacks |
| iPad, if the app supports it | Split view, regular width |
| iPhone Duo, open and closed, if you target iOS 27.1 or later | The size changes while the app runs |

Run the full list on the first one. On the others, check layout, safe areas and the
main flow.
