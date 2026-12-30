# Agent skills

Two skills that let a coding agent study the Open UI recordings and build what it
learns in native Swift.

| Skill | What it does |
|---|---|
| [open-ui-usage](open-ui-usage/SKILL.md) | Finds recordings, turns them into frames that an agent can read, and gives playbooks for a new app, an existing screen, and flow or gesture research |
| [open-ui-swift-design](open-ui-swift-design/SKILL.md) | Rules and SwiftUI code for native iOS screens: system controls, navigation, motion, performance and a simulator loop |

```mermaid
flowchart LR
    A[Your request] --> B[open-ui-usage<br/>search and read frames]
    B --> C[Spec with<br/>reference codes]
    C --> D[open-ui-swift-design<br/>build in SwiftUI]
    D --> E[Run, record,<br/>compare frames]
    E -->|flaw found| D
    E -->|no flaw| F[Done]
```

## Install

**Inside this repository,** Claude Code finds both skills through `.claude/skills`.
There is nothing to install.

**For your own projects,** get the skills and the index without the videos. This
downloads about 30 MB. The full repository is more than 5 GB.

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/miikeyanderson/open-ui ~/open-ui
git -C ~/open-ui sparse-checkout set skills library/index tools

mkdir -p ~/.claude/skills
ln -s ~/open-ui/skills/open-ui-usage ~/.claude/skills/open-ui-usage
ln -s ~/open-ui/skills/open-ui-swift-design ~/.claude/skills/open-ui-swift-design
```

For another agent, link the two folders into the place where it looks for skills. To
update, run `git -C ~/open-ui pull`.

You need Python 3.9 or later. `ffmpeg` makes the frame sheets. The simulator loop
needs a Mac with Xcode.

## Try it

```text
Use open-ui-usage to find how three apps handle a streak milestone. Then build ours in SwiftUI.
```

```text
Recreate 1889105194 in our player screen.
```

Or paste a screenshot. The agent builds from it, and searches the library only for what
the image does not show:

```text
Build this screen in SwiftUI.
```

## Credit

Adapted from [appllama-skills](https://github.com/Appllama/appllama-skills) by
Appllama, under the MIT License. Each skill folder holds the license and the original
copyright notice. The changes:

- The Open UI library replaces the Appllama MCP server. A script does the search.
- Swift and SwiftUI replace React Native and Expo. The skill covers iOS only.
- The parts about revenue, downloads and ratings are gone. Open UI has no such data.

The license covers the skills only. The recordings belong to the apps they show.
