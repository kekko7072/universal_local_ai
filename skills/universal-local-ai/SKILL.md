---
name: universal-local-ai
description: Add on-device or OS-native AI to an app with the Universal Local AI packages (flutter_local_ai, rust_local_ai, python_local_ai, typescript_local_ai). Use when code should run Apple Foundation Models, Gemini Nano, the Windows language model, Chrome's Prompt API, Ubuntu inference snaps or Ollama locally, or when choosing between these packages.
---

# Universal Local AI

These packages call the AI that the operating system, browser or a local server
already provides. They do not bundle a model.

## Choose the package

| App | Package | Install |
|---|---|---|
| Flutter (iOS, macOS, Android, Windows, Chrome) | `flutter_local_ai` | `flutter pub add flutter_local_ai` |
| Rust | `rust_local_ai` | `cargo add rust_local_ai` |
| Python | `python_local_ai` | `pip install python_local_ai` |
| Browser, React, Vue, Svelte, Next.js | `typescript_local_ai` | `npm install typescript_local_ai` |
| Node.js | `typescript_local_ai` and its addon | `npm install typescript_local_ai @typescript_local_ai/native` |

Pure Dart without Flutter has no package yet. Do not invent `dart_local_ai` or
`next_local_ai` imports; Next.js uses `typescript_local_ai/next`.

For Flutter, stop here and follow the
[Flutter skill](https://raw.githubusercontent.com/kekko7072/flutter_local_ai/main/skills/flutter-local-ai/SKILL.md),
which covers platform setup, cloud policies and privacy.

## Rules for every package

1. Check availability at runtime and show the reason when AI is unavailable.
   Never infer it from the platform or OS version.
2. Check capabilities before using structured output, token counting or other
   optional features. Unsupported calls fail with a typed error.
3. Ask the user before anything that can download a model: `prepare()` in Rust
   and Python, `createSession()` in TypeScript when availability is
   `downloadable`. Downloads can be several GB.
4. Run one generation at a time per session, and close or destroy the session.
5. Do not add a cloud fallback unless the user asks for one.
6. Test with the package's fake backend. CI machines have no system model.
7. Before using an API that is not shown here, read the package README. The
   packages do not share method names.

## Rust

```rust
use rust_local_ai::{detect, GenerationConfig};

#[tokio::main]
async fn main() -> rust_local_ai::Result<()> {
    let model = detect().await?;
    let availability = model.availability().await;
    if !availability.available {
        eprintln!("Local AI unavailable: {:?}", availability.reason);
        return Ok(());
    }
    let session = model.open_session(Some("Be concise.")).await?;
    session.add_query_chunk("What is on-device AI?").await?;
    println!("{}", session.generate(GenerationConfig::default()).await?.text);
    session.close().await
}
```

The example needs `tokio` with the `macros` and `rt-multi-thread` features; the
crate itself works with any async runtime. Use `ollama(Some("model"))` or
`openai_compatible(url, model)` for a server on this machine, and the `testing`
feature for `FakeBackend`.
[README](https://raw.githubusercontent.com/kekko7072/rust_local_ai/main/README.md)

## Python

```python
import python_local_ai as lai

model = lai.detect()
availability = model.availability_sync()
if not availability:
    print("unavailable:", availability.reason, availability.detail)
else:
    with model.open_session_sync("Be concise.") as session:
        print(session.generate_sync("What is on-device AI?").text)
```

Every `_sync` method has an awaitable twin without the suffix, and
`session.stream(prompt)` works with `for` and `async for`. Use `lai.ollama()` or
`lai.openai_compatible(url, model)` for a local server, and
`python_local_ai.testing.FakeBackend` in tests.
[README](https://raw.githubusercontent.com/kekko7072/python_local_ai/main/README.md)

## TypeScript

```ts
import { LocalAi } from 'typescript_local_ai';

const ai = LocalAi.create();
const { availability, reason } = await ai.availability();

if (availability === 'available') {
  const session = await ai.createSession({ systemPrompt: 'Be concise.' });
  for await (const delta of session.stream('What is on-device AI?')) {
    console.log(delta);
  }
  session.destroy();
} else {
  console.log(availability, reason);
}
```

Prefer the framework entry point when there is one: `useLocalAi` from
`typescript_local_ai/react` or `/vue`, `localAi` from `/svelte`, and
`createLocalAiRoute` from `/next` (server only). Browser code uses Chrome's
Prompt API. Node.js reports `unavailable` without the addon. Use `FakeBackend`
from `/testing` in tests.
[README](https://raw.githubusercontent.com/kekko7072/typescript_local_ai/main/README.md)

## When AI is unavailable

| Platform | Check |
|---|---|
| Apple | OS 26 or later, eligible hardware, Apple Intelligence turned on, model finished downloading |
| Windows | Supported hardware, and an app with package identity that declares `systemAIModels`. A plain `python.exe` or `node.exe` has neither |
| Linux | An inference snap that is running, or Ollama with a model pulled. Ubuntu preinstalls no model |
| Chrome | A desktop version that exposes the Prompt API |
| Android | A device with AICore and Gemini Nano |

Current limits and verification status:
[platform support](https://raw.githubusercontent.com/kekko7072/universal_local_ai/main/docs/platforms.md).
