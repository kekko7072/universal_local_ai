# Platforms and backends

This page distinguishes implemented support from direction. A vendor API's
existence does not mean Universal Local AI supports it.

## Implemented today

`flutter_local_ai` has the broadest implementation. Its repository and
published package report these adapters:

| Platform | Implemented backend | Important qualification |
|---|---|---|
| iOS / macOS | Apple Foundation Models | Runtime requires eligible hardware, OS 26+ and ready assets (Apple Intelligence must be enabled on OS 26); individual capabilities vary |
| Android | Google ML Kit GenAI Prompt API / Gemini Nano | Runtime support depends on compatible devices and AICore; not every optional feature is bridged |
| Windows | Windows AI Foundry | Compiles in CI; qualifying-device inference remains documented as unverified and requires OS, hardware, runtime, identity, and packaging configuration |
| Web | Chrome Prompt API / Gemini Nano | Requires a compatible Chromium browser and API availability; capabilities differ from native hosts |

The detailed, version-specific matrix remains in the existing
`flutter_local_ai` repository until migration. Consumers must query
`LocalAi.capabilities()` and availability at runtime.


## Apple on-device model discovery

For apps adopting [Apple's model-discovery guidance](https://developer.apple.com/documentation/foundationmodels/detecting-available-apple-foundation-models), model identity is optional metadata, not a readiness signal. Check availability before invoking the model. Apple Intelligence is on by default and cannot be disabled on OS 27, but the model can still be downloading or preparing. Older OS versions can also report that Apple Intelligence is disabled.

| Apple OS | How to identify the ready on-device model |
|---|---|
| 27 and later, built with an SDK exposing `SystemLanguageModel.variant` | Read the runtime variant and display name. Known values are `core3` (AFM 3 Core) and `coreAdvanced3` (AFM 3 Core Advanced). Preserve the display name for unfamiliar variants; do not infer a known model. |
| 26.4 through 26.x | AFM 2.1 Core, inferred from the OS version. |
| 26.0–26.3 | AFM 2 Core, inferred from the OS version. |

A build without the variant API must not guess Core 3 on OS 27. The OS selects one on-device variant per device; apps cannot request a different one. Do not route an unrecognized variant to the cloud. Private Cloud Compute has separate availability and authorization, including `systemNotReady`; that is not an on-device variant or reason to enable an automatic fallback.

Capability labels in this section describe the Apple platform, not a promise that every package exposes this metadata. Flutter and Rust own their native adapters; Python can surface metadata from its Rust dependency when supported. Browser and planned native TypeScript integrations do not acquire this feature merely because they run on Apple hardware.

### Prompt regression acceptance

- Test known variants, the unknown/default path, OS-version inference and unavailable/no-metadata states deterministically.
- On a ready physical device for **each** AFM 3 variant, record the detected variant, display name, OS build, SDK and prompt-suite result separately. Use the same synthetic inputs and assert semantic output or schema validity, not identical wording. A missing or mismatched model is not a pass.
- Keep the Xcode 27.3 [Foundation Models coding skill](https://developer.apple.com/documentation/xcode-release-notes/xcode-27_3-release-notes) in the development-tooling category; it does not change runtime capabilities.

## Rust

`rust_local_ai` reports these adapters:

| Platform | Backend | Qualification |
|---|---|---|
| macOS | Apple Foundation Models | Tested against the real system model; macOS 26+ with Apple Intelligence; token counting on 26.4+ |
| Windows | Windows language model (Windows App SDK; Phi Silica, being replaced by Aion Instruct) | Beta; Copilot+ PC or supported GPU, Windows 11 25H2+, and an app with package identity declaring `systemAIModels` |
| Linux | Ubuntu inference snaps, else Ollama | Uses an installed, running snap such as `qwen3`, or a local Ollama with a model pulled; streaming supported |
| Any | Local OpenAI-compatible server | `openai_compatible()` for llama.cpp, Ollama, LM Studio or Foundry Local; `http://` on this machine only |

"Beta" means built and type-checked in CI but not yet run against a real
model. See that repository's support matrix for details.

## TypeScript

| Runtime | Adapter in `typescript_local_ai` | Qualification |
|---|---|---|
| Browser | Chrome Prompt API (`LanguageModel`) | Unit-tested against a simulated `LanguageModel`; not yet validated in a real Chrome build. Streaming and model download are bridged. Structured output and image input are not exposed, and the adapter reports them as unsupported. |
| Node.js | `@typescript_local_ai/native` (napi-rs over `rust_local_ai`) | Optional addon with prebuilt binaries for macOS, Windows and glibc Linux. Tested in CI against a local test server; not yet run against a real system model. Without the addon, Node reports `unavailable`. |
| Edge runtimes | none | Reports `unavailable`. |

React, Vue, Svelte and Next.js are supported as framework integrations
(entry points of the same package), not as separate backends.

## Python

`python_local_ai` binds `rust_local_ai` and adds no backend of its own, so its
support is exactly the Rust table above. CI tests it against the fake backend
and, end to end, against the OpenAI-compatible backend with a local test
server. The Apple, Windows and inference-snap paths haven't yet been run from
Python on real hardware. A plain `python.exe` has no package identity, so on
Windows it reports `provider_not_installed`.

## Not yet implemented

`dart_local_ai` does not yet claim a backend here. Apple,
Windows, Android, Linux, and browser integrations for those packages are
roadmap candidates, not support promises.

## Criteria for adding a backend

A backend becomes supported only when it has:

- a real adapter in the relevant package;
- availability and capability detection;
- unit tests plus appropriate native/build validation;
- an example or reproducible integration path;
- documented OS, hardware, SDK, packaging, and runtime constraints;
- clear notes for features that are missing or unverified on hardware.
