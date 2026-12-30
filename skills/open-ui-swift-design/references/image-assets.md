# Images and illustrations

Good app artwork is directed, chosen and cleaned. It is never one prompt and done.

## 1. Check that you need it

SF Symbols, a system material or a real photo from the user is often better than an
illustration. Do not add art to fill space.

## 2. Write the style once

Keep these four lines with the project and put them in every prompt:

- **Style:** flat two-tone, clay 3D, paper collage, ink drawing or photo. One only.
- **Palette:** 3 to 5 colors from the app's own tokens.
- **Light:** for example, "soft light from the top left, matte".
- **Subjects:** a mascot, objects, shapes or people, and how they are drawn.

This makes 12 images look like one set.

## 3. Generate

Use the best image tool that you have. If you have none, say so, give the user the
prompts and use a neutral placeholder. Do not draw a complex illustration in SwiftUI
shapes instead.

```
[subject], [style] illustration, [palette in words and hex],
[light], transparent background, centered, generous empty space,
no text, no letters, no watermark
```

- **Go large, then scale down.** At 3x, 200 pt is 600 px. Generate at 1200 px or
  more. Never scale up.
- **Make 3 or 4 of each** and choose one. If the best one drifts from the style,
  make the others again to match it.
- **Make small sets in one image,** then cut them. Color and light stay the same.
- **Leave room for the headline.** Say where: "subject in the lower half".
- **Keep empty states quiet.** One resting object, not a busy scene.
- **Never ask for another app's mascot, logo or characters.** Open UI clips are for
  interaction patterns, not for art to copy.

## 4. Add it to the asset catalog

| Asset | Format | Notes |
|---|---|---|
| Icon that is not in SF Symbols | SVG, as a custom symbol made in the SF Symbols app | Follows text weight and size |
| Flat vector art | SVG or PDF with **Preserve Vector Data** | Sharp at every size |
| Painted or 3D art | PNG at 2x and 3x, with transparency | |
| Photo | HEIC or JPEG | |

- Give every image a light and a dark version, or check that one works on both.
- Use `Image(.emptyInbox)`. Xcode makes the name from the catalog, so a typo fails
  the build.
- Hide decoration from VoiceOver: `Image(.emptyInbox).accessibilityHidden(true)`. If
  the image carries meaning, give it an `.accessibilityLabel`.
- Keep one illustration under about 200 KB. This is a target of this skill, not an
  Apple limit.

## 5. App icon

- 1024 × 1024 px, square corners, no transparency. The system cuts the shape.
- From Xcode 26, make a layered icon in Icon Composer, so that it has light, dark,
  clear and tinted versions.
- Look at it at 60 px. If the idea is gone, simplify it.

## 6. Reject an image if

- Its light, palette or line weight differs from the set.
- It has a halo at 400% zoom, on light or on dark.
- It contains letters or marks that you did not ask for.
- The safe area cuts it, or a button covers its subject.
- Hands, faces or perspective are wrong.
