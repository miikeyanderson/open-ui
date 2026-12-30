# Build an app from scratch

The user says "build me a habit tracker". The goal is a finished app in which
every screen was checked in the simulator, not a scaffold.

## Phase 1: Find who to study

1. Turn the request into 2 or 3 searches: `apps habit`,
   `apps --category "Health & Fitness" --tag Streak`.
2. Shortlist about 5 apps. Choose by fit to the request and by clip count. An app
   with 1 clip teaches you 1 thing.
3. Add 1 or 2 apps from another category that do your core interaction well.
4. Record the list in `research/open-ui/notes.md`.

The library has no revenue or rating data. If the user wants proven earners, ask
which apps they admire, or look up App Store rankings yourself and cite them.

## Phase 2: Study the clips

For each shortlisted app, list every clip (`search --app NAME --limit 100`) and
take frames of the ones that matter to your app. For an app with many clips,
filter by tag. Look for:

- What happens in the first 5 seconds?
- What does each onboarding step ask for, and what does it give back?
- What does the home screen put first?
- How does the core action feel: tap, hold, swipe, drag?
- What happens on success? How long does the user wait?
- What do empty states, progress and streaks look like?

Write `patterns.md` with three lists:

1. **Everyone does it.** You need it too.
2. **Only the best do it.** Pick from these.
3. **Nobody shows it.** This is a gap in the library or an opening for the app.
   Say which one you think it is.

## Phase 3: Choose the signature interaction

Pick the one interaction the app will be remembered for. In a habit tracker it is
the check-in. Find 3 clips that solve it in different ways. Read each one at 30
fps. This interaction gets the most motion in the app. Everything else stays
quiet.

## Phase 4: Write the spec

- **Screens,** in the order the user meets them.
- **Navigation map.** For each screen: is it a tab root, a push, a sheet, a
  full-screen cover or an overlay? What does back do? Mark the one-way doors:
  sign-in, end of onboarding, purchase, finished session.
- **States.** Empty, loading, error and full for every screen with data.
- **Signature interaction,** with its reference codes.
- **Leave out.** Features you saw and rejected, and why.

The rules for navigation are in open-ui-swift-design. Get the user's approval of
the spec if they are present. If not, state your choices and continue.

## Phase 5: Build one screen at a time

For every screen, in order:

1. Open your references for it. Search again if you have a gap.
2. Build it with **open-ui-swift-design**: system controls, semantic colors,
   navigation laws, motion laws.
3. Make any artwork with its
   `references/image-assets.md`. One style for the whole app.
4. Run the simulator loop until you cannot find a flaw.

A screen that compiles is not finished.

## Phase 6: Walk the whole app

Walk it three times in the simulator:

1. **Happy path.** A new user who does everything right.
2. **Skeptic.** Skips everything that can be skipped and denies every permission.
3. **Abuse.** Bad input, no network, leaving mid-flow, and every way back: back
   button, edge swipe, swipe-down on a sheet, a tap on the active tab. Try to go
   back right after sign-in, onboarding, a purchase and a finished session. It
   must not reopen the old state.

Compare each main interaction with its best reference clip. If yours is worse,
the screen goes back to Phase 5.
