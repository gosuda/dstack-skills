# Java versions and sources

Grounded on 2026-12-12.

## Versions

| Item | Version | Released | Supported until | Source |
|---|---|---|---|---|
| JDK, stable | 27 | 2026-09-15 | 2027-03-31 | `openjdk.org/projects/jdk/27`, endoflife.date `oracle-jdk` |
| JDK, LTS | 25 | 2025-09-16 | 2030-09-30 | `openjdk.org/projects/jdk/25`, endoflife.date `oracle-jdk` |
| JDK 21, LTS | 21 | not recorded | 2028-09-30 | endoflife.date `eclipse-temurin` |
| JDK 26 | 26 | not recorded | end of life since 2026-09-18 | endoflife.date `oracle-jdk` |
| JDK 17, LTS | 17 | not recorded | premier support ended 2026-09-30; extended support now | endoflife.date `oracle-jdk` |
| Gradle | 9.9.4 | 2026-12-10 | maintained, no fixed end date | endoflife.date `gradle`, `docs.gradle.org` compatibility |
| Maven | 3.10.3 | 2026-12-07 | maintained, no fixed end date | `maven.apache.org` history |
| Maven 4 | 4.0.0-rc-7 | not GA | release candidate; reject for new projects | `maven.apache.org` |
| JUnit | 6.1.3 | 2026-08-07 | maintained | `junit.org`, `junit-framework` releases |
| JUnit, latest 5.x patch | 5.14.5 | not recorded | maintained | `junit-framework` releases |
| Mockito | 5.25.0 | 2026-11-26 | maintained | `mockito` releases |
| AssertJ | 3.27.7 | 2026-01-24 | maintained | `assertj` releases |
| Error Prone | 2.53.0 | 2026-11-18 | maintained | `error-prone` releases |
| NullAway | 0.14.4 | 2026-11-16 | maintained | `apache/nullaway` releases |
| JSpecify | 1.0.1 | 2026-07-29 | maintained | `jspecify` releases |
| Spotless | 8.12.0 Gradle, 3.12.0 Maven | 2026-11-21 | maintained | `spotless` releases |
| palantir-java-format | 2.103.0 | tag 2026-10-27 | maintained | Spotless default Java engine |
| google-java-format | 2.0.0 | not recorded | maintained | alternative Spotless engine, cleanup pass on by default |
| ph-unittest-property | 12.9.1 | 2026-12-07 | maintained | `ph-commons` releases, `repo1.maven.org/maven2/com/helger/commons/ph-unittest-property/` |
| Jackson | 3.3.0 and 2.23.0 | 2026-11-07 | 3.1 and 2.21 are LTS | FasterXML `jackson` releases |

## Build and format notes

- Gradle 9.9.4 runs on JVM 17 to 27, tests Java 8 to 27, and is tested against Kotlin 2.0 through 2.5.
- Maven 3.10.3 needs Java 8. The team maintains the 3.10.x and 3.9.x series.
- Spotless runs `spotlessCheck` and `spotless:check` as build-failing checks.
- NullAway is developed under `apache/nullaway`. JSpecify ships as `org.jspecify:jspecify`.
- Error Prone is a `javac` plugin; its findings are compile errors.

## Test and library notes

- JUnit 6.1.3 needs Java 17 or newer. 5.14.5 is the latest 5.x patch.
- `mockito-junit-jupiter` resolves with JUnit 6, including OSGi.
- AssertJ 3.27.7 fixes CVE-2026-24400 in XML assertions.
- ph-unittest-property 12.9.1 is framework-independent, with shrinking, and needs Java 17 or newer.
- Jackson 3.3.0 is the current branch. 2.23.0 is the current 2.x branch. 3.1 and 2.21 are the LTS lines for projects that pin older majors.
- `java.net.http.HttpClient` gained HTTP/3 support in JDK 26 (JEP 517).
- Dependency scanning: OSV-Scanner, unconfirmed on 2026-12-12. No scan tool could be confirmed that day; confirm before relying on this row.

## Pick checks

For each pick in SKILL.md, open its release page, confirm the repository is not archived, read its published advisories, and confirm that the version in the table is the current stable one. Record the rows that changed in the report.

## Sources

- https://openjdk.org/projects/jdk/
- https://openjdk.org/projects/jdk/27/
- https://openjdk.org/projects/jdk/26/
- https://openjdk.org/projects/jdk/25/
- https://openjdk.org/projects/jdk/24/
- https://openjdk.org/jeps/444
- https://openjdk.org/jeps/491
- https://openjdk.org/jeps/506
- https://openjdk.org/jeps/484
- https://openjdk.org/jeps/485
- https://openjdk.org/jeps/500
- https://docs.oracle.com/en/java/javase/26/language/java-language-changes-release.html
- https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Optional.html
- https://endoflife.date/api/v1/products/eclipse-temurin/
- https://endoflife.date/api/v1/products/oracle-jdk/
- https://endoflife.date/api/v1/products/gradle/
- https://endoflife.date/api/v1/products/apache-maven/
- https://maven.apache.org/docs/history.html
- https://docs.gradle.org/current/userguide/compatibility.html
- https://junit.org/
- https://github.com/junit-team/junit-framework/releases
- https://github.com/mockito/mockito/releases
- https://github.com/assertj/assertj/releases
- https://github.com/phax/ph-commons/releases
- https://repo1.maven.org/maven2/com/helger/commons/ph-unittest-property/
- https://github.com/google/error-prone/releases
- https://github.com/apache/nullaway/releases
- https://github.com/jspecify/jspecify/releases
- https://github.com/diffplug/spotless/releases
- https://github.com/google/google-java-format/releases
- https://github.com/FasterXML/jackson/wiki/Jackson-Releases
- https://repo1.maven.org/maven2/
