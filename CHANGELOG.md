# Changelog

## [1.9.0](https://github.com/fjcloudaiconsulting/.github/compare/v1.8.0...v1.9.0) (2027-01-01)


### Features

* **pr-title:** optional runner input (INFRA-270) ([#55](https://github.com/fjcloudaiconsulting/.github/issues/55)) ([09b7ad3](https://github.com/fjcloudaiconsulting/.github/commit/09b7ad389cdaaddae4ee0a7ead82ddaf7aba2f82))
* **promote-release:** check the repo's own image signature (INFRA-302) ([#54](https://github.com/fjcloudaiconsulting/.github/issues/54)) ([380541a](https://github.com/fjcloudaiconsulting/.github/commit/380541afc3807e10372c95af9dbfc7890e7abbaf))

## [1.8.0](https://github.com/fjcloudaiconsulting/.github/compare/v1.7.4...v1.8.0) (2026-12-31)


### Features

* **build-image:** sign images with the caller's own key (INFRA-299) ([#52](https://github.com/fjcloudaiconsulting/.github/issues/52)) ([922b485](https://github.com/fjcloudaiconsulting/.github/commit/922b4851fae8fca13b0c01187fada0c3d60d1ee1))

## [1.7.4](https://github.com/fjcloudaiconsulting/.github/compare/v1.7.3...v1.7.4) (2026-12-23)


### Bug Fixes

* **conformance:** accept shared workflows pinned to a release commit ([#49](https://github.com/fjcloudaiconsulting/.github/issues/49)) ([b4201d4](https://github.com/fjcloudaiconsulting/.github/commit/b4201d4ed8074bd6468f450ac034c716920fda05))

## [1.7.3](https://github.com/fjcloudaiconsulting/.github/compare/v1.7.2...v1.7.3) (2026-12-23)


### Bug Fixes

* **actions:** skip GitHub's package cache on self-hosted runners ([#45](https://github.com/fjcloudaiconsulting/.github/issues/45)) ([e2abbeb](https://github.com/fjcloudaiconsulting/.github/commit/e2abbebf23a59a63256858e6083e764a9aae3c8b))

## [1.7.2](https://github.com/fjcloudaiconsulting/.github/compare/v1.7.1...v1.7.2) (2026-12-20)


### Bug Fixes

* **deps:** update github-actions non-major ([#42](https://github.com/fjcloudaiconsulting/.github/issues/42)) ([d1b9239](https://github.com/fjcloudaiconsulting/.github/commit/d1b92390669d895cf1039314f3f475ce3759a58d))

## [1.7.1](https://github.com/fjcloudaiconsulting/.github/compare/v1.7.0...v1.7.1) (2026-12-14)


### Bug Fixes

* **deps:** update github-actions non-major ([#39](https://github.com/fjcloudaiconsulting/.github/issues/39)) ([74476d9](https://github.com/fjcloudaiconsulting/.github/commit/74476d92bd1fd6eee98b294ed56515f00e484b55))
* **provenance:** accept build-image pinned to a v1.X.Y release commit (INFRA-292) ([#43](https://github.com/fjcloudaiconsulting/.github/issues/43)) ([cf19d61](https://github.com/fjcloudaiconsulting/.github/commit/cf19d615f3701dd9b6bc31d70a7b137a650386be))

## [1.7.0](https://github.com/fjcloudaiconsulting/.github/compare/v1.6.2...v1.7.0) (2026-11-03)


### Features

* **renovate:** weekly window and ecosystem groups for non-major updates (INFRA-143) ([#37](https://github.com/fjcloudaiconsulting/.github/issues/37)) ([789f466](https://github.com/fjcloudaiconsulting/.github/commit/789f466f43b0d87d670896ad4ff0251bebcc6919))

## [1.6.2](https://github.com/fjcloudaiconsulting/.github/compare/v1.6.1...v1.6.2) (2026-11-01)


### Bug Fixes

* **deps:** update astral-sh/setup-uv action to v10.3.3 ([#35](https://github.com/fjcloudaiconsulting/.github/issues/35)) ([01fd554](https://github.com/fjcloudaiconsulting/.github/commit/01fd5547222c85c7837ae092b6b987e7c8828b75))

## [1.6.1](https://github.com/fjcloudaiconsulting/.github/compare/v1.6.0...v1.6.1) (2026-10-21)


### Bug Fixes

* release a tagged version whose images were never promoted ([#33](https://github.com/fjcloudaiconsulting/.github/issues/33)) ([c9d40d0](https://github.com/fjcloudaiconsulting/.github/commit/c9d40d0f6e172cb4d425689c6cbbb4efa4417bc3))

## [1.6.0](https://github.com/fjcloudaiconsulting/.github/compare/v1.5.0...v1.6.0) (2026-10-21)


### Features

* attest image provenance and verify it before skipping a build or promoting (INFRA-107) ([#31](https://github.com/fjcloudaiconsulting/.github/issues/31)) ([be9cff1](https://github.com/fjcloudaiconsulting/.github/commit/be9cff170dba8ba9801e8a50aa36f1d73377e479))


### Bug Fixes

* **deps:** update actions/create-github-app-token action to v3.3.0 ([#29](https://github.com/fjcloudaiconsulting/.github/issues/29)) ([ff0f64f](https://github.com/fjcloudaiconsulting/.github/commit/ff0f64f75daef11ee05b1464ccd4f5b64ba4f38b))
* **deps:** update github artifact actions (major) ([#28](https://github.com/fjcloudaiconsulting/.github/issues/28)) ([f3bff60](https://github.com/fjcloudaiconsulting/.github/commit/f3bff60732cde98e832de0427599626545475209))

## [1.5.0](https://github.com/fjcloudaiconsulting/.github/compare/v1.4.0...v1.5.0) (2026-10-12)


### Features

* **workflows:** build app images for linux/amd64 and linux/arm64 (INFRA-164) ([#26](https://github.com/fjcloudaiconsulting/.github/issues/26)) ([732cdbe](https://github.com/fjcloudaiconsulting/.github/commit/732cdbe0f86fef94f16115ed4ddb50afcd92945f))

## [1.4.0](https://github.com/fjcloudaiconsulting/.github/compare/v1.3.1...v1.4.0) (2026-10-11)


### Features

* **conformance:** probe enforces the shared CI standard (INFRA-160) ([#22](https://github.com/fjcloudaiconsulting/.github/issues/22)) ([26969df](https://github.com/fjcloudaiconsulting/.github/commit/26969df6bafe6a729b851cc49c4b9ca75fef9b2b))
* **renovate:** app-stack preset with the rules every app shares (INFRA-156) ([#23](https://github.com/fjcloudaiconsulting/.github/issues/23)) ([5ae186b](https://github.com/fjcloudaiconsulting/.github/commit/5ae186bf5642a87c5abb180964e3573e0ae84fb3))

## [1.3.1](https://github.com/fjcloudaiconsulting/.github/compare/v1.3.0...v1.3.1) (2026-10-10)


### Bug Fixes

* **deps:** update astral-sh/setup-uv action to v10.3.0 ([#15](https://github.com/fjcloudaiconsulting/.github/issues/15)) ([96c0956](https://github.com/fjcloudaiconsulting/.github/commit/96c0956f63d434089950d4c197a6eba5a07d5e7d))
* **renovate:** action bumps in this repo commit as fix(deps) so they release (INFRA-161) ([#19](https://github.com/fjcloudaiconsulting/.github/issues/19)) ([21ac866](https://github.com/fjcloudaiconsulting/.github/commit/21ac86639379a3a5e58728df214789f288def943))

## [1.3.0](https://github.com/fjcloudaiconsulting/.github/compare/v1.2.1...v1.3.0) (2026-10-10)


### Features

* **publish:** release-please tags vX.Y.Z and moves the major tag (INFRA-161) ([#17](https://github.com/fjcloudaiconsulting/.github/issues/17)) ([bc84f35](https://github.com/fjcloudaiconsulting/.github/commit/bc84f358818d8101ec69526c74f3cf20ae23fb1d))
