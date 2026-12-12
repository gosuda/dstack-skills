# Haskell versions and sources

Grounded on 2026-12-12.

## Versions

| Item | Version | Released | Supported until | Source |
|---|---|---|---|---|
| GHC `9.14` (LTS line) | `9.14.2` | 2026-12-01 | At least 2027-12 by LTS policy (2 years guaranteed from `9.14.1` on 2025-12-19, 3 years target, no fixed date) | https://www.haskell.org/ghc/blog/20261201-ghc-9.14.2-released.html |
| GHC `9.12` | `9.12.4` | 2026-03-27 | See endoflife.date | https://endoflife.date/api/v1/products/ghc/ |
| GHC `9.10` | `9.10.3` | 2025-09-11 | See endoflife.date | https://endoflife.date/api/v1/products/ghc/ |
| `cabal-install` | `3.18.2.0` | 2026-09-30 | Current release | https://github.com/haskell/cabal/releases |
| HLS | `2.15.0.0` | 2026-09-03 | Current release | https://github.com/haskell/haskell-language-server/releases/tag/2.15.0.0 |
| Fourmolu | `0.21.1.0` | 2026-12-08 | Current release | https://github.com/fourmolu/fourmolu/releases |
| Ormolu (rival) | `0.9.0.0` | 2026-10-01 | Current release | https://github.com/tweag/ormolu/releases |
| HLint | `3.11` (Hackage; `3.10` on GitHub from 2025-02-02) | 2026-12-09 | Current release | https://hackage.haskell.org/package/hlint |
| Hspec | `2.11.18` | 2026-10-01 | Current release | https://hackage.haskell.org/package/hspec |
| Tasty (rival) | `1.5.5` | 2026-10-20 | Current release | https://hackage.haskell.org/package/tasty |
| QuickCheck | `2.19.0.0` | 2026-09-16 | Current release | https://hackage.haskell.org/package/QuickCheck |
| `aeson` | `2.3.3.0` | 2026-11-23 | Current release | https://hackage.haskell.org/package/aeson |
| `stm` | `2.5.3.1` | 2024-04-12 (Hackage revision 2025-06-12) | Ships with GHC `9.14.2` | https://hackage.haskell.org/package/stm |

Boot libraries shipped with GHC `9.14.2`: `base` `4.22.1.0`, `bytestring` `0.12.2.0`, `containers` `0.8.1`, `text` `2.1.4`, `transformers` `0.6.3.0`, `exceptions` `0.10.12`, `stm` `2.5.3.1`, `template-haskell` `2.24.0.0`, `mtl` `2.3.1`, `Cabal` `3.16.1.0`.

GHCup is the documented installer for GHC, Cabal, HLS, and Fourmolu; on 2026-12-12 its support page lagged upstream releases and listed `cabal-install` `3.16.1.0`, HLS `2.13.0.0`, and GHC `9.14.1` as latest.

## Pick maintenance checks

| Pick | Latest release | Archive status | Advisory status |
|---|---|---|---|
| `cabal-install` `3.18.2.0` | 2026-09-30 | Repository live, not archived | No GitHub advisory; HSEC-2025-0005 (`<3.4.0.0`) and HSEC-2026-0006 (`Cabal <3.18.1.0`) do not affect `3.18.2.0` |
| Fourmolu `0.21.1.0` | 2026-12-08 | Repository live, not archived | No published advisory |
| HLint `3.11` | 2026-12-09 | Repository live, not archived | No published advisory |
| Hspec `2.11.18` | 2026-10-01 | Repository live, not archived | No published advisory |
| QuickCheck `2.19.0.0` | 2026-09-16 | Repository live, not archived | No published advisory |
| `aeson` `2.3.3.0` | 2026-11-23 | Repository live, not archived | HSEC-2026-0007 fixed in `2.3.0.0`; nothing open against `2.3.3.0` |
| `stm` `2.5.3.1` | 2024-04-12 (revision 2025-06-12) | Repository live, not archived | No published advisory |

## Sources

- https://www.haskell.org/ghc/blog/20261201-ghc-9.14.2-released.html
- https://www.haskell.org/ghc/blog/20250702-ghc-release-schedules.html
- https://downloads.haskell.org/ghc/9.14.2/docs/users_guide/9.14.2-notes.html
- https://downloads.haskell.org/ghc/9.14.2/docs/users_guide/9.14.1-notes.html
- https://downloads.haskell.org/ghc/9.12.4/docs/users_guide/9.12.1-notes.html
- https://downloads.haskell.org/ghc/9.14.2/docs/users_guide/exts/type_abstractions.html
- https://endoflife.date/api/v1/products/ghc/
- https://hackage.haskell.org/package/base-4.22.1.0/base.cabal
- https://hackage.haskell.org/package/base-4.22.1.0/changelog
- https://github.com/haskell/cabal/releases
- https://raw.githubusercontent.com/haskell/cabal/master/release-notes/cabal-install-3.18.2.0.md
- https://cabal.readthedocs.io/en/stable/getting-started.html
- https://cabal.readthedocs.io/en/stable/cabal-project-description-file.html
- https://cabal.readthedocs.io/en/stable/cabal-commands.html
- https://github.com/haskell/haskell-language-server/releases/tag/2.15.0.0
- https://haskell-language-server.readthedocs.io/en/latest/configuration.html
- https://github.com/fourmolu/fourmolu/releases
- https://raw.githubusercontent.com/fourmolu/fourmolu/main/README.md
- https://fourmolu.github.io/config/
- https://github.com/tweag/ormolu/releases
- https://github.com/ndmitchell/hlint/releases
- https://raw.githubusercontent.com/ndmitchell/hlint/master/CHANGES.txt
- https://hackage.haskell.org/package/hlint
- https://hackage.haskell.org/package/hlint-3.11/hlint.cabal
- https://hackage.haskell.org/package/hspec
- https://github.com/hspec/hspec/releases/tag/2.11.18
- https://hackage.haskell.org/package/tasty
- https://hackage.haskell.org/package/tasty-1.5.5/revisions/
- https://hackage.haskell.org/package/QuickCheck
- https://github.com/nick8325/quickcheck/releases/tag/2.19
- https://hackage.haskell.org/package/aeson
- https://raw.githubusercontent.com/haskell/aeson/master/changelog.md
- https://hackage.haskell.org/package/stm
- https://hackage.haskell.org/package/stm-2.5.3.1/revisions/
- https://www.haskell.org/ghcup/install/support/
- https://github.com/fourmolu/fourmolu/security/advisories
- https://github.com/ndmitchell/hlint/security/advisories
- https://github.com/haskell/cabal/security/advisories
- https://github.com/hspec/hspec/security/advisories
- https://github.com/nick8325/quickcheck/security/advisories
- https://github.com/haskell/aeson/security/advisories
- https://github.com/haskell/stm/security/advisories
- https://haskell.github.io/security-advisories/
