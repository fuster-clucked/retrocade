# Retro Gaming Platform Specification

## Objective

Develop an extensible, cross-platform retro gaming application using Rust and WebAssembly, with minimal infrastructure costs and replaceable external integrations.

## Functional Requirements

- **FR-001:** Support NES, SNES and Sega Genesis emulation.
- **FR-002:** Load ROMs from authorized external URLs.
- **FR-003:** Support interchangeable third-party ROM providers.
- **FR-004:** Support saving and restoring emulator execution states.
- **FR-005:** Support persistent battery saves where available.
- **FR-006:** Support Bluetooth and USB game controllers through platform-appropriate interfaces.
- **FR-007:** Support keyboard and touchscreen input.
- **FR-008:** Support mobile browser usage.
- **FR-009:** Support native desktop applications.
- **FR-010:** Persist libraries, settings and saves locally.
- **FR-011:** Support portable data import and export.
- **FR-012:** Support offline gameplay for locally available content where permitted.
- **FR-013:** Support optional server-side ROM retrieval when authorized direct browser retrieval is prevented by CORS.
- **FR-014:** Native clients SHOULD support direct authorized HTTP retrieval without requiring a relay.
- **FR-015:** Support loading ROMs from archives.

## Architectural Constraints

- **AR-001:** Rust MUST be the primary implementation language.
- **AR-002:** Shared application logic MUST support native and WebAssembly execution.
- **AR-003:** Use hexagonal architecture with explicit ports and adapters.
- **AR-004:** Domain and application logic MUST remain independent of browser APIs, operating systems, UI frameworks and hosting infrastructure.
- **AR-005:** ROM provider resolution and ROM transport MUST be separate responsibilities.
- **AR-006:** ROM providers, transports, emulator engines, console definitions, controller mappings, input providers, persistence and external integrations MUST be replaceable.
- **AR-007:** Platform-specific and hosting-specific implementations MUST be isolated.
- **AR-008:** Integration contracts MUST support versioning and capability discovery where required.
- **AR-009:** Prefer configuration-driven composition.
- **AR-010:** Preserve compatibility with future plugin implementations without requiring a runtime plugin system initially.
- **AR-011:** Emulator save states MUST include sufficient compatibility metadata to reject incompatible states safely.
- **AR-012:** The architecture MUST permit additional platforms, consoles, providers, engines and hardware without modifying unrelated application logic.

## Deployment and Operational Constraints

- **DR-001:** Prefer static web deployment.
- **DR-002:** Support an optional serverless retrieval service.
- **DR-003:** Support portable, self-hosted retrieval services.
- **DR-004:** No cloud service or remote account may be mandatory for core gameplay.
- **DR-005:** Target zero recurring infrastructure costs for personal use where feasible.
- **DR-006:** Use portable deployment artifacts and standard network protocols.
- **DR-007:** Retrieval services MUST prevent SSRF, unrestricted proxying, unauthorized retrieval and resource abuse.

## Project-Specific Verification

- **VR-001:** Verify shared application logic on native and WebAssembly targets.
- **VR-002:** Use appropriately licensed diagnostic or homebrew ROM fixtures.
- **VR-003:** Verify emulator lifecycle, input delivery and save-state restoration.
- **VR-004:** Verify mobile browser compatibility.
- **VR-005:** Distinguish simulated controller tests from physical hardware validation.
- **VR-006:** Verify that hosting and provider implementations can be replaced without changes to core application logic.
- **VR-007:** Verify secure retrieval and archive processing against malformed and unauthorized inputs.

## Candidate Technologies

These candidates are non-binding. Alternative technologies MAY be selected when they better satisfy the requirements and architectural constraints.

- **Leptos:** Rust/WASM frontend.
- **Tauri:** Native desktop shell.
- **EmulatorJS:** Initial browser emulator integration.
- **Libretro:** Alternative and native emulator integration.
- **IndexedDB:** Browser persistence.
- **Filesystem or SQLite:** Native persistence.
- **Gamepad API:** Browser controller input.
- **Gilrs:** Native controller input.
- **Reqwest:** Native HTTP transport.
- **Cloudflare Workers:** Serverless retrieval.
- **Axum:** Portable retrieval service.
- **Cloudflare static hosting:** Initial web deployment.

## Project-Specific Technical Risks

- Native and WASM interoperability.
- Emulator integration capabilities.
- External ROM provider compatibility.
- CORS and authorized retrieval.
- Save-state compatibility.
- Mobile controller support.
