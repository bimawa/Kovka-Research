## Same-proposal check

All **94/94** decoded proposals preserved their actions, samples and exact Hammer verdict through Rust, Human and Machine (282 evaluations). These comprise 82 READY and 12 ASK submissions, including duplicates and rejected proposals. There were 21 distinct task–proposal pairs.

Excluded 7 responses with no decoded proposal. They still count in the study denominators.

This post hoc check holds the proposed behavior fixed. It re-encodes each decoded submission in every vocabulary, decodes it again and replays the three adapters. It detects a changed action, trace or verdict on this corpus. It cannot establish general equivalence or reliably correct model answers.
