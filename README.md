# Universal Local AI

**Native AI, any language.**

[vezz.io](https://vezz.io) is the home of Universal Local AI.

Universal Local AI is an open-source ecosystem that makes local and
operating-system-native AI accessible from the languages and frameworks
developers already use.

Instead of learning a different native AI API for every platform, use an
idiomatic library for your ecosystem.

> **Write for your language. Run AI locally.**

```text
                 Universal Local AI

     Dart      Flutter      Rust      Python
       │          │          │          │
       └─────┬────┘          └────┬─────┘
             │                    │
             │   TypeScript (React · Vue · Svelte · Next.js)
             │                    │
             └─────────┬──────────┘
                       │
                    Local AI Layer
                       │
           ┌───────────┼───────────┐
           │           │           │
         Apple      Windows      Other
      Foundation    Local AI     Native
        Models                    AI
```

## Projects

Every package remains independently versioned and publishable. The table shows stable releases from the public registries, not the versions pinned for integration testing in this repository. Registry sync proposes README changes for review; it never changes submodule pins or publishes packages.

<!-- registry-status:start -->
| Ecosystem | Package | Registry | Latest stable |
|---|---|---|---|
| Dart | `dart_local_ai` | [pub.dev](https://pub.dev/packages/dart_local_ai) | Planned |
| Flutter | `flutter_local_ai` | [pub.dev](https://pub.dev/packages/flutter_local_ai) | 0.6.0 |
| Rust | `rust_local_ai` | [crates.io](https://crates.io/crates/rust_local_ai) | 0.3.0 |
| Python | `python_local_ai` | [PyPI](https://pypi.org/project/python-local-ai/) | 0.2.1 |
| TypeScript | `typescript_local_ai` | [npm](https://www.npmjs.com/package/typescript_local_ai) | Prepared |
<!-- registry-status:end -->

`typescript_local_ai` is one npm package with an entry point per framework:
plain TypeScript, React (including Next.js client components), Vue, Svelte,
and `typescript_local_ai/next` for Next.js server route handlers. The
frameworks are optional peer dependencies, so each app pulls in only its own.
The separate `next_local_ai` package is no longer planned; the `/next` subpath
replaces it.

The Flutter package currently implements Apple Foundation Models, Android ML
Kit GenAI, Windows AI Foundry, and Chrome's Prompt API with different verified
capabilities on each platform. `typescript_local_ai` has a unit-tested Chrome
Prompt API adapter, and a Node adapter over the optional
`@typescript_local_ai/native` addon. See [platforms](docs/platforms.md) for the careful support matrix.

## One ecosystem, four principles

### Universal

One ecosystem spans multiple languages and frameworks. It shares vocabulary,
design lessons, and conformance expectations without forcing every language
into the same syntax.

### Local

Inference stays on the user's device whenever the selected platform backend
supports it. Availability is a runtime fact: hardware, OS version, user
settings, model readiness, and application configuration can all affect it.

### Native

Libraries prefer operating-system-native and on-device AI capabilities so
application developers do not have to manage model files when the platform
already provides a suitable model. A package must report what the running
backend can actually do.

### Open

Universal Local AI is developed in the open. Implementations and integrations
can evolve and release independently, with their own idiomatic APIs.

## Architecture

Share code only where it is genuinely natural:

```text
dart_local_ai             rust_local_ai ──────────────┐
      ↑                         ↑                     │ napi-rs (Node)
flutter_local_ai          python_local_ai (PyO3)      ↓
                                              typescript_local_ai
                                               ├── /react
                                               ├── /vue
                                               ├── /svelte
                                               └── /next
```

Pure Dart concepts and host-neutral behavior belong in `dart_local_ai`.
`flutter_local_ai` will depend on it transitively and retain only Flutter
integration and plugin packaging. In TypeScript, one framework-neutral core
owns the behavior; the React, Vue, Svelte and Next.js subpaths are thin
adapters over it inside the same package. Rust stays idiomatic Rust and is the
native core for the Python bindings and the Node backend.

The migration is incremental. Each repository keeps its public API, history,
tests, examples, release metadata, license, and CI. See the full
[architecture](docs/architecture.md), [API philosophy](docs/api-philosophy.md),
[project inventory](docs/projects.md), [releasing](docs/releasing.md), and
[roadmap](docs/roadmap.md).

## Repository layout

Each package lives in its own repository, with its own history, CI and
release workflow. This repository links them as git submodules at the top
level and pins a tested combination:

```text
flutter_local_ai/      kekko7072/flutter_local_ai, pinned at v0.2.1
rust_local_ai/         kekko7072/rust_local_ai, pinned at the 0.2.1 fix branch
typescript_local_ai/   kekko7072/typescript_local_ai, pinned at main
python_local_ai/       kekko7072/python_local_ai, pinned at the rust 0.2 branch
examples/              Consumer examples, separate from package implementation
docs/                  Architecture, support facts, and release process
.github/               Validation of the pinned packages; never publishes
```

## Showcase example

[HelioCanvas](examples/heliocanvas) is a runnable local-first solar telemetry
dashboard and GenUI showcase. It combines Flutter Web, `flutter_local_ai`, a
local Ollama fallback for Chrome, Grott, MQTT, FastAPI, SQLite, and Docker
Compose. It starts with mock Growatt data and includes a documented path for a
real ShineWiFi-X logger.

A new package (for example `dart_local_ai`) gets its own repository first and
is then added here with `git submodule add`.

Clone with `git clone --recurse-submodules`, or run
`git submodule update --init` in an existing checkout. Package code is never
copied into this repository; change it in the package's repository and re-pin
the submodule here.

## For AI assistants

[`llms.txt`](llms.txt) is a short index of the ecosystem, and
[`skills/universal-local-ai`](skills/universal-local-ai/SKILL.md) is an agent
skill that helps a coding assistant pick a package and use it correctly. To
install the skill in a project:

```sh
mkdir -p .claude/skills/universal-local-ai
curl -fsSL https://vezz.io/universal-local-ai/skill.md \
  -o .claude/skills/universal-local-ai/SKILL.md
```

Other assistants use the same file from their own skills folder. These two
files are the only copies to edit: vezz.io republishes them from `main` each
time it is deployed. Flutter setup has its own skill in `flutter_local_ai`.

## Contributing

Start with [CONTRIBUTING.md](CONTRIBUTING.md). New backends need an implemented
adapter, runtime capability reporting, tests, and precise documentation before
they are listed as supported.

## License

This umbrella repository is available under the [MIT License](LICENSE).
Imported projects retain their applicable license and attribution.

Universal Local AI is a [vezz.io](https://vezz.io) open-source project.
