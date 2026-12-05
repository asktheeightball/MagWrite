# MagWrite MW-02 — Claude handoff

Extract the ZIP and give Claude the entire folder alongside the existing CAD project. Use IMPLEMENTATION_PROMPT.md as the task prompt. The written brief takes precedence over all illustrations.

## Reference hierarchy
1. `references/01_MagWrite_Design_Board.png`: approved aesthetic direction; NOT a dimensioned engineering drawing.
2. `references/02_Original_Anastasia_Inspiration.png`: original inspiration only; do not copy branding.
3. `references/03_Previous_Claude_CAD.png`: previous CAD appearance; audit existing source separately.
4. `references/04_Secondary_Styling_Reference.png`: secondary reference for materials, shutters and clamshell styling only. Ignore its Anastasia branding and inconsistent audio orientation.

No editable CAD files are included: Claude must recover these from its existing project. Actual component measurements, exact LCD variant, bank size and hinge selection remain open. Do not print full enclosure before review.
