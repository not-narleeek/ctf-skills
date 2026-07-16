# ctf-skills

> **A CTF skill collection for [pi](https://pi.dev).** Eleven progressive-disclosure skills — a triage dispatcher plus ten category specialists — that turn pi into a capture-the-flag player. Give it a challenge bundle, a remote service, or a vague description and it triages, routes to the right techniques, and drives your tools to the flag.

`ctf-skills` is a [pi package](https://pi.dev/packages) of [Agent Skills](https://agentskills.io/). Each skill is a directory with a `SKILL.md` plus on-demand reference docs. Only the short descriptions live in the agent's context at startup; the full playbook loads when a task matches — so you get deep, category-specific expertise without paying for it on every turn.

---

## Table of contents

- [The skills](#the-skills)
- [How it works](#how-it-works)
- [Tool integrations](#tool-integrations)
- [Requirements](#requirements)
- [Install](#install)
- [Repository layout](#repository-layout)
- [License](#license)

---

## The skills

| Skill | Invoke | When the agent loads it |
|-------|--------|-------------------------|
| **solve-challenge** | `/skill:solve-challenge` | The **dispatcher**. First-pass triage, category routing, and a recon workflow. Start here when the category isn't obvious. |
| **ctf-web** | `/skill:ctf-web` | HTTP apps, APIs, browsers, template engines, auth flows — XSS, SQLi, SSTI, SSRF, XXE, JWT, file upload, smuggling, OAuth/SAML, prototype pollution. |
| **ctf-pwn** | `/skill:ctf-pwn` | Binary exploitation once a vuln is understood — buffer overflows, format strings, heap bugs, ROP, ret2libc, shellcode, kernel, seccomp/sandbox bypass. |
| **ctf-reverse** | `/skill:ctf-reverse` | Understanding compiled/obfuscated/packed/VM targets before exploiting — binaries, APKs, WASM, firmware, custom VMs, anti-debug. |
| **ctf-crypto** | `/skill:ctf-crypto` | Cryptanalysis — RSA, AES, ECC, lattices/LWE, CVP, Coppersmith, Wiener, padding oracles, GCM, KDF, PRNG, ZKP. |
| **ctf-forensics** | `/skill:ctf-forensics` | Disk images, memory dumps, event logs, PCAPs, steganography, registry, Volatility, DTMF/side-channel, deleted-file recovery. |
| **ctf-malware** | `/skill:ctf-malware` | Obfuscated scripts, custom crypto protocols, C2 traffic, PE/.NET, RC4/AES comms, YARA, shellcode, anti-analysis, IOC extraction. |
| **ctf-misc** | `/skill:ctf-misc` | The fallback for cross-category puzzles — encodings, pyjails/bashjails, RF/SDR, DNS oddities, unicode, esolangs, QR/audio, constraint solving. |
| **ctf-osint** | `/skill:ctf-osint` | Open-source intelligence — social media, geolocation, DNS, username enumeration, reverse image search, dorking, Wayback, identifying unknown data. |
| **ctf-ai-ml** | `/skill:ctf-ai-ml` | ML attacks — adversarial examples, model extraction, prompt injection, membership inference, training-data poisoning, LLM jailbreaking. |
| **ctf-writeup** | `/skill:ctf-writeup` | Generates a standardized submission-style writeup after a solve (steps, tools, lessons learned). |

The specialists carry dozens of on-demand reference docs (e.g.
`ctf-crypto/rsa-attacks.md`, `ctf-pwn/heap-techniques.md`,
`ctf-forensics/steganography.md`, `solve-challenge/caido.md`) that the agent
reads with `read` only when the technique is needed.

---

## How it works

These are standard **Agent Skills**:

1. At startup pi scans `skills/`, extracts each skill's `name` + `description`,
   and lists them in the system prompt (progressive disclosure).
2. When a task matches a description, the agent `read`s the full `SKILL.md`.
3. It then follows the playbook, loading sibling reference docs on demand and
   invoking tools listed in the skill's `allowed-tools`.

You can also force a skill with its command, e.g. `/skill:ctf-web`. The
`solve-challenge` dispatcher is the natural entry point — it triages and routes
to the right specialist.

> Skill names may differ from their parent directory (pi is lenient here), but
> in this repo they match, so `/skill:solve-challenge` etc. work as expected.

---

## Tool integrations

These skills are written to **drive companion pi packages** when installed. They
are optional — skills degrade gracefully (e.g. fall back to `curl` if Caido is
absent) — but together they form a complete CTF toolchain:

| Companion package | What the skills use it for | Install |
|-------------------|----------------------------|---------|
| **[pi-caido](https://github.com/not-narleeek/pi-caido)** | Capture/replay/search web traffic. `ctf-web` + `solve-challenge` prefer `caido_request` over bare `curl`, route scanners via `caido_proxy`, and grep history with `caido_search`. | `pi install git:github.com/not-narleeek/pi-caido` |
| **[pi-ghidra](https://github.com/not-narleeek/pi-ghidra)** | Headless decompilation/disassembly. `solve-challenge` + `ctf-reverse` call `ghidra_analyze` then `ghidra_decompile`/`ghidra_strings`/`ghidra_xrefs`. | `pi install git:github.com/not-narleeek/pi-ghidra` |
| **[pi-vpn](https://github.com/not-narleeek/pi-vpn)** | OpenVPN for lab access. `solve-challenge` has an explicit "connect to the lab VPN first" recon step (`vpn_list` → `vpn_connect`). | `pi install git:github.com/not-narleeek/pi-vpn` |

The relevant tool names are pre-approved in each skill's `allowed-tools`.

---

## Requirements

- **pi** — the agent that loads skills (`npm i -g @earendil-works/pi-coding-agent`).
- **A filesystem-based agent environment** with bash, Python 3, and internet
  access (for installing CTF tools). Individual skills declare their needs in
  `compatibility` frontmatter.
- The CTF tooling itself (Ghidra, Caido, openvpn, pwntools, volatility, etc.) —
  each skill's `## Environment Setup` covers installation.

---

## Install

`pi install` writes to user settings (`~/.pi/agent/settings.json`) by default;
add `-l` for project-local settings.

### 1. From git (recommended)

```bash
pi install git:github.com/not-narleeek/ctf-skills
```

Pin a tag/commit for reproducibility:

```bash
pi install git:github.com/not-narleeek/ctf-skills@v0.1.0
```

### 2. From npm (once published)

```bash
pi install npm:ctf-skills
```

### 3. From a local clone (for development)

```bash
git clone https://github.com/not-narleeek/ctf-skills
cd ctf-skills
pi install .
```

Verify the skills loaded:

```bash
pi list                 # ctf-skills should appear under packages
/skill:solve-challenge  # inside a pi session
```

### Migrating from a manual `~/.agents/skills/` copy

If you previously kept these skills in `~/.agents/skills/` (the global,
non-version-controlled location), installing this package will create a
**duplicate** — pi warns on name collisions and keeps the first found. To make
the package the single source of truth:

```bash
# after `pi install git:github.com/not-narleeek/ctf-skills`:
rm -rf ~/.agents/skills/ctf-* ~/.agents/skills/solve-challenge
```

Now `pi update --extensions` keeps the skills in sync with the repo, and your
edits happen here (version-controlled) rather than in the global dir.

---

## Repository layout

```
ctf-skills/
├── skills/                  # auto-discovered by pi (the package payload)
│   ├── solve-challenge/     # dispatcher: triage + routing + recon workflow
│   │   ├── SKILL.md
│   │   └── caido.md         # Caido web-proxy workflow reference
│   ├── ctf-web/             # + 18 reference docs (auth, ssti, sqli, deser, …)
│   ├── ctf-pwn/             # + 16 reference docs (rop, heap, kernel, …)
│   ├── ctf-reverse/         # + 15 reference docs (anti-analysis, platforms, …)
│   ├── ctf-crypto/          # + 17 reference docs (rsa, ecc, lattices, …)
│   ├── ctf-forensics/       # + 13 reference docs (disk, network, stego, …)
│   ├── ctf-malware/         # + 3 reference docs
│   ├── ctf-misc/            # + 11 reference docs (jails, encodings, …)
│   ├── ctf-osint/           # + 3 reference docs
│   ├── ctf-ai-ml/           # + 3 reference docs
│   └── ctf-writeup/         # SKILL.md only
├── package.json             # pi package manifest
├── README.md
├── CHANGELOG.md
├── LICENSE
└── .gitignore
```

Each skill is self-contained and portable — copy any single directory out and
drop it into `~/.agents/skills/` (or `.pi/skills/`) and pi will discover it.

---

## License

[MIT](LICENSE) — free to use, modify, and distribute. Attribution appreciated but not required.
