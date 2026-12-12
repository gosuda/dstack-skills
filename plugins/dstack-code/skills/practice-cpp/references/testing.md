# C++ testing

Grounded on 2026-12-12.

Read this file when the task writes or repairs tests. FuzzTest is the picked property testing framework; plain unit tests use GoogleTest, which FuzzTest already pulls in.

| Practice | Detail |
|---|---|
| Write the property as a function, register it with `FUZZ_TEST` | `void IntegerAdditionCommutes(unsigned a, unsigned b)` plus `FUZZ_TEST(MyTestSuite, IntegerAdditionCommutes)` turns the property into a fuzz test; the parameters are `unsigned` because the default integer domain includes `INT_MAX` and signed overflow in the property itself is undefined behavior |
| Link the test binary with `link_fuzztest` and register with `gtest_discover_tests` | the FuzzTest quickstart calls both on the test target; the cases are then registered with CTest |
| Run unit mode first, fuzzing mode second | unit mode builds without coverage and runs each `FUZZ_TEST` briefly on random inputs; fuzzing mode needs `-DFUZZTEST_FUZZING_MODE=on` plus `fuzztest_setup_fuzzing_flags()` after `add_subdirectory` on FuzzTest |
| Fuzz one property with `--fuzz=` | `./first_fuzz_test --fuzz=MyTestSuite.IntegerAdditionCommutes` runs that property until it finds a crash or stops |
| Keep the property function pure and fast | the fuzzer reports runs per second, and I/O or sleeps in the property stall exploration |
| Give each `TEST` its own state | shared statics and wall clock sleeps make tests order dependent and flaky; reset state in the test body |

```cpp
void IntegerAdditionCommutes(unsigned a, unsigned b) {
    EXPECT_EQ(a + b, b + a);
}
FUZZ_TEST(MyTestSuite, IntegerAdditionCommutes);
```

## Sources

- `FUZZ_TEST`, `link_fuzztest`, `gtest_discover_tests`, unit versus fuzzing mode, `--fuzz=`, Clang and Linux requirement: <https://github.com/google/fuzztest/blob/main/doc/quickstart-cmake.md>
- FuzzTest is the picked framework: versions-and-sources.md in this skill
