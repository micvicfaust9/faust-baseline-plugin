# The Faust Baseline - Release 2.4, Level Ground Edition (plugin)

**This plugin bundles Release 2.4.** For the standalone Release 2.6 Red Letters edition, see the [free download page](https://www.intelligent-people.org/free-file/). To compare sessions, try the [five-message test](https://github.com/micvicfaust9/Faust-Baseline/blob/main/FIELD-TEST.md).

A written conduct standard for one person and one AI in one session - session governance. The plugin carries the ratified Release 2.4 files unchanged and one skill, `open`, that loads them, proves the load from the files, and holds the stack as the working default for the session.

## Use

Start a conversation and run `/faust-baseline:open`, or say "open the Baseline." The AI computes a load proof from the files (it never recites one), answers a read-check from the rule text before seeing the key, and states every rule it is not holding, by ID, with the reason.

## What is inside

- `fb-upload/faust-baseline/` - the plugin folder.
- `skills/open/SKILL.md` - the open procedure.
- `skills/open/references/` - the ratified Release 2.4 package as published: Core, DerFaust Codex-1, Legend, SPS, Provision, Conduct Layer Template, master manifest, the Level Ground one-file form, the open script (`faust-open.py`), the scorer (`faust-score.py`), and the operational layer with its verifier.

## What it is not

Not a lock and not a certificate. The rules are chosen conduct, not self-enforcing architecture. Nothing in this plugin forces an AI to follow them. The verifier checks file integrity, not compliance. The open script's read-check makes order visible; it cannot prevent peeking.

## Data and privacy

The [opening script](fb-upload/faust-baseline/skills/open/references/faust-open.py) requests Eastern time from timeapi.io. The request specifies America/New_York. It does not include the conversation or the contents of your files.

## License

Copyright 2026 The Faust Baseline LLC. The Faust Baseline is a trademark of The Faust Baseline LLC.

**Personal use is free.** Any person may use this plugin and The Faust Baseline, Release 2.4 - Level Ground Edition, for their own personal use, free of charge.

**Commercial use is reserved.** Commercial use, resale, licensing, and integration into products or services are reserved to The Faust Baseline LLC and need its written permission.

Operator ruling, 2026-12-07, Michael S Faust Sr., in his words: "the license is claimed for commercial use only." This ruling extends free personal use to Release 2.4 as packaged here. The license record inside the ratified files (master manifest, license_record_2_4: "NOT EXTENDED") predates this ruling and is left unchanged until the next release build; where they differ, this ruling governs.

Publisher: The Faust Baseline LLC - Michael S Faust Sr. - https://www.intelligent-people.org/

## Add it to Claude

In Claude (paid plan): Customize > Plugins > Add > Add marketplace, then enter this repository. Or download the [plugin folder](fb-upload/faust-baseline), zip it, and use Add > Upload plugin. In Claude Code:

    /plugin marketplace add micvicfaust9/faust-baseline-plugin
    /plugin install faust-baseline@faust-baseline

Then start a new chat and run `/faust-baseline:open`.
