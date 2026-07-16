# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2025-07-16

### Added
- Initial release of the CTF skill collection for pi: 11 progressive-disclosure
  skills under `skills/`.
  - `solve-challenge` — the dispatcher: first-pass triage, category routing,
    and a recon workflow that wires in the Caido/Ghidra/VPN tool integrations.
  - 10 category specialists: `ctf-web`, `ctf-pwn`, `ctf-reverse`, `ctf-crypto`,
    `ctf-forensics`, `ctf-malware`, `ctf-misc`, `ctf-osint`, `ctf-ai-ml`,
    `ctf-writeup`.
- Each skill is a directory with a `SKILL.md` (frontmatter + instructions) plus
  on-demand reference documents (e.g. `solve-challenge/caido.md`,
  `ctf-crypto/rsa-attacks.md`, `ctf-pwn/heap-techniques.md`).
- `pi.skills`/`skills/` discovery: installable as a pi package; pi auto-discovers
  the `skills/` directory.
- README, MIT license, `.gitignore`, `package.json`.

### Tool integrations (consumed, not bundled)
These skills reference — and pre-approve in `allowed-tools` — the companion pi
packages when present:
- **Caido** (`pi install git:github.com/not-narleeek/pi-caido`) — web traffic
  capture/replay/search. `ctf-web` + `solve-challenge` prefer `caido_request`
  over raw `curl`.
- **Ghidra** (`pi install git:github.com/not-narleeek/pi-ghidra`) — headless
  decompilation/disassembly. `solve-challenge` + `ctf-reverse` drive it.
- **VPN** (`pi install git:github.com/not-narleeek/pi-vpn`) — OpenVPN for lab
  access. `solve-challenge` has an explicit "connect to the lab VPN" recon step.

[Unreleased]: https://github.com/not-narleeek/ctf-skills/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/not-narleeek/ctf-skills/releases/tag/v0.1.0
