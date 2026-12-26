# Terminus build for iPhone 13 Pro (iPhone14,2 / A15 / 24B156)

Tiny builder repo. The **Build Terminus for iPhone 13 Pro** workflow:

1. clones `c22dev/Terminus` branch `offsetfinder2` (PR #6 of Revealer-team/Terminus:
   OffsetFinder2 + `read_s5_template.hwx` / `zero_s5_template.hwx`);
2. patches the Xcode project so the A15 templates are bundled;
3. downloads the iPhone14,2 iOS 27.2.1 (24B156) kernelcache from Apple's IPSW
   with `ipsw` (HTTP ranges, not the full IPSW), and runs OffsetFinder2 to
   derive the exact-build target profile row;
4. inserts the row into `sources/krw/target_profile.m`;
5. builds an **unsigned arm64e IPA** with Xcode and publishes it to Releases.

## How to use

1. Actions tab → **Build Terminus for iPhone 13 Pro** → Run workflow (also runs on push).
2. Wait ~10–20 min; download `Terminus-iPhone14.2-24B156-unsigned.ipa` from the Release.
3. Sign it on-device (轻松签 / ESign / Feather …) and install.
4. Open Terminus → RUN TESTS → send the log.

## Risk

A15 is HWX subtype 5. The official README says subtypes 4/5/6/9/10 have no
runtime-validated carrier yet; `read_s5` / `zero_s5` are compiler-generated
candidates, and write/exact templates are subtype-7 templates retargeted at
runtime. First run may simply fail, hang ANE, or kernel panic the device.
Back up and don't run it at an important moment.
