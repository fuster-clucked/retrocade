# Retro Gaming Platform Specification

## Objective

Develop an extensible, cross-platform retro gaming application using Rust and WebAssembly, with minimal infrastructure costs and replaceable external integrations.

Deliver a playable browser session through the application with one console and one engine before expanding support.

## Functional Requirements

- **FR-001:** Support NES, SNES and Sega Genesis emulation.
- **FR-002:** Load ROMs from authorized external URLs.
- **FR-003:** Support third-party ROM providers.
- **FR-004:** Support saving and restoring emulator execution states. Reject invalid or incompatible states before restoration. Preserve live gameplay if saving or restoration fails.
- **FR-005:** Support persistent battery saves where available.
- **FR-006:** Support Bluetooth gamepads through standard browser interfaces.
- **FR-007:** Support modern desktop and mobile browsers.
- **FR-008:** Persist libraries, settings and saves locally.
- **FR-009:** Support portable data import and export.
- **FR-010:** Support offline gameplay for locally available content where permitted.
- **FR-011:** Support authorized server-side ROM retrieval when CORS prevents direct browser retrieval.
- **FR-012:** Support loading ROMs from archives.
- **FR-013:** Synchronize saves automatically across devices only while the user has opted in.
- **FR-014:** Detect synchronization conflicts and preserve conflicting saves until the user resolves them.
- **FR-016:** Support gameplay without a gamepad using keyboard controls on desktop and touch controls on mobile. Make control mappings available during play.

## Non-Functional Requirements

- **NFR-001:** Maintain playable emulation speed, responsive input and continuous audio.
- **NFR-002:** Maintain stable resource usage during sustained gameplay.
- **NFR-003:** Preserve existing user data when operations fail.
- **NFR-004:** Prevent unauthorized transmission of user data.

## Architectural Constraints

- **AR-001:** Use Rust wherever technically feasible. Session orchestration and save compatibility decisions MUST be implemented in Rust.
- **AR-002:** Shared application logic MUST support native and WebAssembly execution.
- **AR-003:** Use hexagonal architecture with explicit ports and adapters.
- **AR-004:** Domain and application logic MUST remain independent of browser APIs, operating systems, UI frameworks and hosting infrastructure.
- **AR-005:** ROM provider resolution and ROM transport MUST be separate responsibilities.
- **AR-006:** ROM providers, transports, emulator engines, console definitions, controller mappings, input providers, persistence, synchronization and external integrations MUST be replaceable.
- **AR-007:** Platform-specific and hosting-specific implementations MUST be isolated.
- **AR-008:** Integration contracts MUST support versioning and capability discovery where necessary for compatibility or interchangeability.
- **AR-009:** Prefer configuration-driven composition.
- **AR-010:** Preserve compatibility with future plugin implementations without requiring a runtime plugin system initially.
- **AR-011:** Emulator save states MUST contain valid metadata sufficient to establish compatibility before restoration.
- **AR-012:** The architecture MUST permit additional platforms, consoles, providers, engines and hardware without modifying unrelated application logic.

## Deployment and Operational Constraints

- **DR-001:** Support public web deployment. Prefer static hosting.
- **DR-002:** Core gameplay MUST NOT require cloud services or remote accounts.
- **DR-003:** Personal use SHOULD incur no recurring infrastructure costs.
- **DR-004:** Use portable deployment artifacts and standard network protocols.
- **DR-005:** Retrieval services MUST prevent SSRF, unrestricted proxying, unauthorized retrieval and resource abuse.
- **DR-006:** Prefer solutions that minimize dedicated backend infrastructure.

## Project-Specific Verification

- **VR-001:** Verify shared application logic on native and WebAssembly targets.
- **VR-002:** Use appropriately licensed diagnostic or homebrew ROM fixtures.
- **VR-003:** Verify emulator lifecycle, output, input delivery and save-state restoration through the application with a real engine for each supported console.
- **VR-004:** Verify gameplay across representative supported browsers and devices. Check the expected display output before, during and after a button press.
- **VR-005:** Verify Bluetooth gamepad operation using physical hardware, distinguishing it from simulated input tests.
- **VR-006:** Verify that hosting, provider and emulator engine implementations can be replaced without changing core application logic.
- **VR-007:** Verify secure retrieval and archive processing against malformed and unauthorized inputs.
- **VR-008:** Evaluate technology candidates against applicable licensing, distribution, platform, capability and performance constraints before adoption.
- **VR-009:** Measure the time from application launch to the first usable interface and from starting a game to its first displayed frame. During representative real-time gameplay, verify emulation speed, displayed frame cadence, input-to-display latency, audio continuity and resource usage over time.
- **VR-010:** Verify that synchronized saves resume gameplay across supported browsers and devices. Test conflict resolution by reconnecting devices with divergent offline progress.
- **VR-011:** Restart the application and restore a local save. Verify that the same input produces the same sequence of frames as uninterrupted play. Repeat without restoring the save and verify that the sequence differs.
- **VR-012:** Verify that serialization produces restorable emulator states for each supported format version and rejects unsupported versions.
- **VR-013:** Verify that save and restore failures preserve gameplay and the last valid save. Include failed writes, malformed states and states from a different ROM.

## Candidate Technologies

These candidates are non-binding. Alternative technologies MAY be selected when they better satisfy the requirements and architectural constraints.

- **Leptos:** Rust/WASM frontend.
- **EmulatorJS:** Initial browser emulator integration.
- **Libretro:** Alternative and native emulator integration.
- **IndexedDB:** Browser persistence.
- **Gamepad API:** Browser controller input.
- **Cloudflare Workers:** Serverless retrieval.
- **Axum:** Portable retrieval service.
- **Cloudflare static hosting:** Initial web deployment.

## Project-Specific Technical Risks

- Native and WASM interoperability.
- Emulator integration capabilities.
- External ROM provider compatibility.
- CORS and authorized retrieval.
- Save-state compatibility.
- Cross-device save synchronization and conflict resolution.
- Mobile controller support.
