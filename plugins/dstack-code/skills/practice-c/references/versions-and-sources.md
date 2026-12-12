# C versions and sources

Grounded on 2026-12-12.

Loaded only when refreshing the skill or checking where a fact came from.

## Versions

| Item | Version | Released | Supported until | Source |
|---|---|---|---|---|
| C standard | ISO/IEC 9899:2024 (C23) | 2024 | current revision | `https://www.open-std.org/jtc1/sc22/wg14/` |
| Linux kernel | 7.3.8; compiler floor GCC 8.1, Clang 17.0.1, binutils 2.30 | 2026-12-06 | not end of life on 2026-12-12 | `https://www.kernel.org/` |
| Linux LTS line | 6.18.67 | 2026-12-06 | 2028-12-31 | `https://endoflife.date/linux` |
| GCC | 16.2; 15.3 and 14.4 also supported | 2026-08-07 | GCC 16.2 maintained | `https://gcc.gnu.org/releases.html` |
| Clang and LLVM | 23.1.7 | 2026-12-02 | current stable, no LTS line | `https://github.com/llvm/llvm-project/releases` |
| glibc | 2.44 | 2026-07-25 | next release around 2027-02-01 | `https://sourceware.org/glibc/` |
| CMake and CTest | 4.5.1 | 2026-11-19 | current stable | `https://github.com/Kitware/CMake/releases` |
| Conan | 2.35.0 | 2026-11-30 | current stable | `https://github.com/conan-io/conan/releases` |
| Unity | 2.7.0 | 2026-07-16 | current stable | `https://github.com/ThrowTheSwitch/Unity/releases` |
| AFL++ | 5.03c, latest tagged release on 2026-12-12 | 02 Sep (year not shown in the page text read) | current release | `https://github.com/AFLplusplus/AFLplusplus/releases/tag/v5.03c` |

Clang's C23 support is partial, and its C2y mode needs `-std=c2y` on Clang 19 and later.

## Pick checks on 2026-12-12

- The GitHub-hosted picks (Unity, AFL++, CMake, Conan) are not archived.
- AFL++ 5.03c is the latest tagged release, and its notes state the libFuzzer comparison in the new value-profile feature. The `c-hardening-baseline` skill picks it for new targets; this skill follows that pick.
- Check (the rival test framework) was last released 0.15.2 in 2020.

## Sources

- `https://www.open-std.org/jtc1/sc22/wg14/`
- `https://gcc.gnu.org/releases.html`, `https://gcc.gnu.org/gcc-15/changes.html`
- `https://gcc.gnu.org/onlinedocs/gcc/Static-Analyzer-Options.html`
- `https://gcc.gnu.org/onlinedocs/gcc/Warning-Options.html`
- `https://github.com/llvm/llvm-project/releases`
- `https://clang.llvm.org/c_status.html`
- `https://clang.llvm.org/docs/ClangFormat.html`
- `https://clang.llvm.org/extra/clang-tidy/`, `https://clang.llvm.org/extra/clang-tidy/checks/list.html`
- `https://clang.llvm.org/docs/AddressSanitizer.html`, `https://clang.llvm.org/docs/UndefinedBehaviorSanitizer.html`, `https://llvm.org/docs/LibFuzzer.html`
- `https://sourceware.org/glibc/`
- `https://www.kernel.org/doc/html/latest/dev-tools/sparse.html`
- `https://www.kernel.org/doc/html/latest/dev-tools/checkpatch.html`
- `https://www.kernel.org/doc/html/latest/dev-tools/kunit/run_wrapper.html`
- `https://www.kernel.org/doc/html/latest/dev-tools/kasan.html`
- `https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/plain/.clang-format`
- `https://cmake.org/download/`, `https://cmake.org/cmake/help/latest/release/4.0.html`
- `https://cmake.org/cmake/help/latest/manual/cmake-presets.7.html`
- `https://cmake.org/cmake/help/latest/manual/ctest.1.html`
- `https://cmake.org/cmake/help/latest/variable/CMAKE_EXPORT_COMPILE_COMMANDS.html`
- `https://docs.conan.io/2/tutorial/versioning/lockfiles.html`
- `https://github.com/ThrowTheSwitch/Unity/releases`
- `https://github.com/AFLplusplus/AFLplusplus/releases`
- `https://github.com/libcheck/check/releases`
- `https://endoflife.date/api/v1/products/linux/`
