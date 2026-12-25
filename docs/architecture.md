# Architecture

## Purpose

Universal Local AI is an umbrella for independently publishable libraries. It
is not a model, inference engine, cross-language RPC protocol, or synchronized
release train.

The stable boundary is a set of recognizable concepts:

- model availability and runtime capability detection;
- a model or provider entry point;
- stateful sessions;
- prompts and system instructions;
- text responses and streaming;
- structured output and tools where the backend truly supports them;
- typed errors and platform/backend information;
- explicit resource lifecycles where the language needs them.

Names such as `LocalAiModel`, `LocalAiSession`, `LocalAiCapabilities`, and
`LocalAiResponse` should be recognizable, but spelling, ownership, async
patterns, and error handling remain idiomatic to each ecosystem.

## Ownership rule

> Fix once, test once, benefit every dependent package.

Code belongs in the lowest natural layer that can own it without importing a
higher-level framework. A framework adapter may re-export or wrap the shared
API; it may not keep a second copy.

### Dart and Flutter

```text
Application
    │
    ├── pure Dart ────────> dart_local_ai
    │                            │
    └── Flutter ──────────> flutter_local_ai
                                  │
                                  └── depends on dart_local_ai

dart_local_ai
  ├── public model/session/capability/response contracts
  ├── host-neutral orchestration, schemas, tools, errors, fakes
  └── native host mechanisms usable without Flutter

flutter_local_ai
  ├── Flutter plugin registration and platform channels
  ├── Flutter-only facade or UI integrations
  └── native plugin packaging (Android, Apple, Windows, web registration)
```

The pure-Dart package must resolve in a normal Dart project. It cannot import
`flutter`, `flutter/services.dart`, `flutter_web_plugins`, or Flutter plugin
interfaces. Native Assets, build hooks, `dart:ffi`, and native interop should
be evaluated per backend, but adoption follows a working prototype rather than
an architecture assumption.

The current Flutter implementation already has a useful internal seam:
`LocalAiHost` separates host-neutral Dart behavior from Pigeon, EventChannel,
and browser hosts. Phase 3 turns that seam into package ownership without
copying files. Details are in [Dart migration](dart-migration.md).

### TypeScript and its frameworks

`typescript_local_ai` is one npm package. Its framework-neutral core (the
contracts, the `LocalAiController` state machine, the backend adapters and
validation) is written once, and each framework gets a thin subpath over it:

```text
typescript_local_ai            core; browser → Prompt API, node → native addon
typescript_local_ai/react      useLocalAi() hook, shipped with "use client"
typescript_local_ai/vue        useLocalAi() composable
typescript_local_ai/svelte     localAi() store (Svelte 4 and 5)
typescript_local_ai/next       Next.js route handlers, guarded by server-only
typescript_local_ai/testing    deterministic FakeBackend
```

The frameworks are optional peer dependencies. Adapters import the core
through the package name, so every subpath shares a single copy of it. Server,
browser and edge runtimes are selected with export conditions and are never
treated as interchangeable. Adapters never probe availability during server
rendering. If an adapter grows enough to need its own release cadence, it can
move to a scoped package, and the old subpath can keep re-exporting it.

### Rust, the shared core

`rust_local_ai` is where shared behavior lives: backend selection,
availability, sessions, streaming, cancellation, errors and safety rules. A
package reaches native AI by the shortest route that loses nothing:

| Route | Used for | Why |
|---|---|---|
| Rust core | macOS, Windows, Linux, local servers | One adapter per platform, shared by every language |
| Native bridge (Swift, Kotlin) | iOS and macOS in Flutter; Android | The vendor API exists only in that language, or offers features the core does not expose |
| Browser API | Chrome | Already a JavaScript API |

A vendor's own SDK for a language is worth supporting when it offers something
the core cannot, as an opt-in next to it. `python_local_ai` does this with
Apple's Python SDK.

Bindings reach the core in one of two ways:

- **Directly**, in Rust: `python_local_ai` with PyO3.
- **Through `rust_local_ai/bridge`**: JSON requests over one function, with a
  three-function C ABI. `@typescript_local_ai/native` uses it, and
  `dart_local_ai` will. A new core feature becomes a new method or field there,
  not a new native function in each language.

Packages still release independently. Updating the core does not update them:
each one moves to the new version, runs its own tests and releases.

| Step | State |
|---|---|
| Bridge and Node addon | Written, not released |
| `dart_local_ai` over the bridge | Planned |
| Flutter on Linux, then Windows, over `dart_local_ai` | Planned; replaces Flutter's C++ service |
| One Swift library for Flutter and the Rust core | Planned; last, because Flutter's Swift service has features the core lacks |

## Backend adapters

Each package selects an appropriate backend at runtime or through an explicit
configuration natural to that ecosystem. An adapter must expose availability
and capabilities rather than inferring them only from the OS name.

```text
idiomatic public API
        │
host-neutral orchestration
        │
backend adapter contract
        │
implemented native/on-device API
```

Capabilities can differ across adapters and OS releases. Unsupported features
must be reported or fail explicitly; prompt emulation is not silently
equivalent to native tool calling or schema-constrained output.

## Package and release boundaries

- Each package has its own manifest, changelog, tests, examples, and registry
  release.
- Dependency ranges allow related packages to move independently.
- Coordinated versions are allowed but never structurally required.
- Root CI detects affected families; package workflows own detailed checks.
- No root workflow publishes automatically.

## Repositories and submodules

Every package is its own repository and stays there: history, tags, issues,
CI and releases all live with the package. This umbrella repository does not
import package code. It links each repository as a top-level git submodule,
pins a combination that passed its CI, and hosts the shared architecture,
platform facts and release process. Moving code between packages (for
example, Flutter's host-neutral Dart into `dart_local_ai`) happens between
those repositories, never by copying it into this one.
