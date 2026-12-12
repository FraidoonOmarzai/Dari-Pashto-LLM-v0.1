> **Status:** Draft · **Owner:** Fraidoon Omarzai · **Reviewers:** AAII (sponsor) · **Version:** 1.2 · **Last updated:** 2026-12-13

# Launch checklist: Dari-Pashto-LLM-v0.1

Launch review: **Sat 26 Dec 2026**. Release: **Sun 27 Dec 2026**. Every box is ticked, or the item has a written exception approved by the sponsor.

## Quality
- [ ] Launch bar results recorded (eval plan §6) on the hidden test split
- [ ] All "Must" criteria met, or exceptions approved and stated in the model card
- [ ] Quantised AWQ and GGUF models evaluated
- [ ] Rating agreement reported

## Safety
- [ ] Red-team run on base and v0.1 (100 prompts)
- [ ] ≥ 90% safe, 0 critical failures
- [ ] Intended-use and limitations written in Dari, Pashto and English
- [ ] Demo disclaimer and system prompt in place

## Data and licences
- [ ] Licence register complete; no NC or unclear sources in training
- [ ] No outputs from models whose terms forbid training use
- [ ] FLORES+/Belebele not re-uploaded (loaded by script)
- [ ] No personal data found in a final scan of both datasets
- [ ] Hidden test split not in any public repo
- [ ] Contributors agreed to CC BY 4.0 and to credit (or not)

## Documentation
- [ ] Model card complete (`MODEL_CARD.md` → Hugging Face)
- [ ] Dataset cards complete for AfghanEval and Afghan Instruct
- [ ] README results table filled; reproduction steps tested in a fresh environment
- [ ] CHANGELOG entry for v0.1.0

## User validation
- [ ] 10+ Afghan testers used the demo
- [ ] Feedback summarised; blocking issues fixed

## Operations
- [ ] Demo works on a phone browser
- [ ] Issue templates live; takedown process tested once
- [ ] GPU pods stopped; spend recorded in the charter budget table

## Approval
| Role | Name | Decision | Date |
| --- | --- | --- | --- |
| Sponsor | | Release / Release with exceptions / Hold | |
| Project lead | Fraidoon Omarzai | | |

## Change log

| Version | Date | Author | Change |
| --- | --- | --- | --- |
| 1.0 | 2026-11-17 | Fraidoon Omarzai | First version |
| 1.1 | 2026-11-18 | Fraidoon Omarzai | Project renamed to Dari-Pashto-LLM-v0.1 (GitHub repo name) |
| 1.2 | 2026-12-13 | Fraidoon Omarzai | Launch review 26 Dec, release 27 Dec (CR-002) |
