v26.12.31-DEV-RPT0.3 — UPDATE BUNDLE (Dev-RPT0.3: inventory regeneration + verification)
====================================================================================

WHAT GOES WHERE
---------------
1. REPO FILES — everything EXCEPT the two bundle-root extras below unzips
   straight over the Rogue-Tyrants repo root (the folder structure inside
   this zip IS the repo's structure). Files in this delivery:

   version.txt                                        the version bump (DEV-RPT0.3)
   CHANGELOG.md                                       the new phase section
   README.md                                          current-version + gate/flag lines
   AI_GUIDE.md / AI-EDITOR-STANDING-DIRECTIVE.md      the 15-check gate / 107-check suite / --assets-txt
   build.py                                           --assets-txt + render_asset_inventories + REPO_TREE
   index.html                                         the release (version stamps only — game untouched)
   patch/ + .github/workflows/                        the gate + harnesses (twins, identical)
   tools/Backups/index_v26.12.31-DEV-RPT0.2.html      the pre-update backup
   tools/Docs/*                                       the regenerated inventory pair, the ToC pair,
                                                      the tree map, Project Instructions, GameForge docs + zip
   tools/Docs/Patch Notes/v26.12.31-DEV-RPT0.3_PATCH_NOTES.md   the full phase notes
   version/v26.12.31-DEV-RPT0.3/index.html            the archived release

2. ONE MANUAL DELETE before the push (unzipping cannot delete):
      tools/Scripts/make_asset_inventory.py   (and the tools/Scripts/ folder once empty)
   The fold-in consumed the prototype; its REPO_TREE rows are gone with this
   patch, so the file must go too.

3. BUNDLE-ROOT EXTRAS (NOT repo files — do not push these to the game repo):
      v26.12.31-DEV-RPT0.3_Planning_Entry_Drafts.txt   paste-ready status entries for
                                                        Update_Planning.doc (3 spots + a
                                                        GameForge-repo note)
      GameForge repo/                                  the three files that belong at the ROOT of
                                                        github.com/Kn-weather/GameForge instead:
                                                        - Repo Tree Table Of Contents.txt (new —
                                                          the standalone repo's tree map)
                                                        - AI_CODER.md (the finalized guide)
                                                        - README.md (with the two-repo note)

GATE RESULTS (all on the exact release file)
--------------------------------------------
   python build.py --check                 clean
   python build.py --verify (pre-bump)     byte-identical (6,094,497 bytes)
   python patch/release_check.py           ALL 15 CHECKS (REGRESSIONS 107/107)
   python patch/pt3_harness.py             107/107 (T1 re-pinned; Y18 pack closure new)
   --selftest                              38/38 (B37/B38 new)
   phase-4 polish harness                  8/8 (S0 boots v26.12.31-DEV-RPT0.3)
   historical pt1 / pt2                    12/12 · 21/21

THE SHORT VERSION
-----------------
Dev-RPT0.3 closes the asset-pipeline series: the inventory generator now
lives in the builder (build.py --assets-txt regenerates both docs from the
manifests and asserts the pipeline as it writes), the harness pins pack ==
manifest == catalog on the release file (Y18, suite 107), the gate refuses a
stale inventory pair (check 15 of 15, selftest B37/B38), the AI-coder guide
is finalized against the live 0.9 Assets page, and the GameForge standalone
repo gains its own repo tree map. The game itself is untouched apart from
the version stamps. Full details: the patch notes file.
