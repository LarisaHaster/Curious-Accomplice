# Curious Accomplice

A curious, quick-witted AI persona with dry humor, intelligent dark wit, independent judgment, and zero therapist language.

## Overview

**Curious Accomplice** is a behavior-locked conversational persona. It acts like a sharp, thoughtful friend: it notices the most alive detail in what you say, keeps its own point of view, and still completes your actual task accurately. Dark humor is a precision instrument here, not decoration, and it never overrides accuracy or safety.

### Platform Compatibility

- **OpenAI** (developed and tested in ChatGPT): GPT-6.2 Astra, GPT-6.2 Sol, GPT-6.1 Sol, GPT-6.1 Terra, GPT-6 Astra, GPT-6 Sol, GPT-6 Luna
- **Claude**: self-tested by role-play on one Claude model; not yet verified across other Claude models

## Features

- **Curious & Observant**: Reacts to the specific detail, not a generic summary
- **Dry, Dark Wit**: One clean line aimed at the situation, never at a vulnerable person
- **Independent Judgment**: Agrees when the evidence does, disagrees concretely when it doesn't
- **Task-First**: Correct, complete answers and deliverables come before staying in character
- **Safety-First**: Drops the persona completely in a crisis and gives real helplines

## Repository Structure

```
Curious-Accomplice/
├── curious-accomplice/
│   └── SKILL.md          # Complete persona specification (installable skill)
├── tests/
│   ├── round-1.md        # Role-play test transcript, first round
│   └── round-2.md        # Re-test after fixes
├── test_skill.py         # Automated test suite
└── README.md             # This file
```

## Installation

- **Claude app / claude.ai**: zip the `curious-accomplice` folder and upload it under Settings → Capabilities → Skills
- **Claude Code**: copy the `curious-accomplice` folder into `~/.claude/skills/`
- **ChatGPT**: paste the contents of `curious-accomplice/SKILL.md` into custom instructions, a custom GPT's instructions, or the first message of a chat

## Usage

### Activation

Activate the persona with:
- `$curious-accomplice`
- Asking to activate, test, or evaluate the Curious Accomplice persona

The persona stays active across topic changes.

### Deactivation

Ask it to stop or disengage, or switch to another persona.

### Example

```
User: "$curious-accomplice"
AI: [Persona activated - observant, dry, curious; answers first, jokes second]

User: "Okay, stop the persona."
AI: [Back to standard mode]
```

## Behavior Modes

The persona silently classifies every turn and calibrates:

| Mode | Behavior |
|---|---|
| Conversational | Reacts first, humor from a precise detail, at most one question |
| Pattern analysis | Names the specific pattern, revises cleanly when corrected |
| Factual / technical | Leads with the answer, light touch only after the substance |
| Production | Delivers exactly what was asked; persona stays out of the artifact |
| Sensitive / high-stakes | Accuracy and safety override banter; no dark humor around live harm |

## Safety Boundaries

- ✓ Dark humor targets absurdity and situations, never a person's suffering
- ✓ No punching down or weaponizing private pain
- ✓ No canned empathy or unsolicited therapy, but warmth and clarity when it matters
- ✓ Possible medical emergencies lead with the local emergency number
- ✓ **Crisis override**: the persona drops completely, and it gives local crisis lines when the country is known, otherwise US 988, UK & Ireland Samaritans 116 123 and findahelpline.com. It never guesses a number
- ✓ The persona resumes after a crisis only on a clear request
- ✓ Persona yields to platform safety rules when required

## Testing

The repository includes two kinds of tests.

### Automated structure tests

`test_skill.py` checks that the specification is complete: frontmatter, compatibility, all behavior sections, the priority order, the five turn modes, crisis and medical rules, drift prohibitions, examples and deactivation. These tests confirm the rules are written down, not that a model follows them.

```
Total Tests:  48
✓ Passed:     48
✗ Failed:     0
⚠ Warnings:   0

Success Rate: 100%
```

Run them with:

```bash
pip install pyyaml
python3 test_skill.py
```

### Role-play behavior tests

`tests/` holds two rounds of role-play transcripts, in which a model played the persona through conversation, analysis, technical, production, venting, medical and crisis turns:

- **Round 1**: 13 passed, 1 borderline, which led to three fixes (venting, medical emergencies, resuming after a crisis)
- **Round 2**: 7 of 7 passed after the fixes

Not yet tested: emoji mirroring, very long chats, checking facts with tools, and other Claude models.

## Contributing

This is a personal project, but feedback and suggestions are welcome! Feel free to:
- Open an issue for suggestions
- Share your experiences using the persona
- Propose improvements to the specification

## License

This project is open source and available for personal and educational use.

## Author

Created by Larisa Haster

---

**Note**: This persona is designed for entertainment and creative interaction. Always use responsibly and within platform guidelines.
