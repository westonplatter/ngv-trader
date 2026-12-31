# Changelog

## [0.3.2](https://github.com/westonplatter/ngv-trader/compare/v0.3.1...v0.3.2) (2026-12-31)


### Bug Fixes

* **trades:** keep the trades table header and scrollbar on screen ([#423](https://github.com/westonplatter/ngv-trader/issues/423)) ([40de49c](https://github.com/westonplatter/ngv-trader/commit/40de49ca49e345c59ea4e1c9f8c701d56d86b982))


### Miscellaneous Chores

* **deps-dev:** bump eslint from 10.14.0 to 10.15.0 in /frontend ([#411](https://github.com/westonplatter/ngv-trader/issues/411)) ([26145e0](https://github.com/westonplatter/ngv-trader/commit/26145e02cfaff3d25c27d3afc2ba1e9e87b06cf7))
* **deps-dev:** bump eslint from 10.15.0 to 10.17.0 in /frontend ([#431](https://github.com/westonplatter/ngv-trader/issues/431)) ([4109629](https://github.com/westonplatter/ngv-trader/commit/41096290efa76f04eae82b24d8c184bc882c336d))
* **deps-dev:** bump globals from 17.14.0 to 17.15.0 in /frontend ([#420](https://github.com/westonplatter/ngv-trader/issues/420)) ([1692865](https://github.com/westonplatter/ngv-trader/commit/16928656fd18a5a0e4807e88475787b3bb9fef76))
* **deps-dev:** bump httpx from 0.28.1 to 0.29.0 ([#419](https://github.com/westonplatter/ngv-trader/issues/419)) ([172d9a9](https://github.com/westonplatter/ngv-trader/commit/172d9a991a4fb592106726e4c2ce30fa45672237))
* **deps-dev:** bump typescript-eslint from 8.72.1 to 8.73.0 in /frontend ([#413](https://github.com/westonplatter/ngv-trader/issues/413)) ([45bd30f](https://github.com/westonplatter/ngv-trader/commit/45bd30feb4b09e5657627118fab2f46afeb9a274))
* **deps-dev:** bump typescript-eslint from 8.73.0 to 8.76.0 in /frontend ([#433](https://github.com/westonplatter/ngv-trader/issues/433)) ([ad7f604](https://github.com/westonplatter/ngv-trader/commit/ad7f604abd7b6e1672adf671ee985908da12f24a))
* **deps-dev:** bump typescript-eslint in /frontend ([ad7f604](https://github.com/westonplatter/ngv-trader/commit/ad7f604abd7b6e1672adf671ee985908da12f24a))
* **deps-dev:** bump typescript-eslint in /frontend ([45bd30f](https://github.com/westonplatter/ngv-trader/commit/45bd30feb4b09e5657627118fab2f46afeb9a274))
* **deps-dev:** bump vite from 8.3.1 to 8.4.4 in /frontend ([#432](https://github.com/westonplatter/ngv-trader/issues/432)) ([6298d49](https://github.com/westonplatter/ngv-trader/commit/6298d49752dd670d3de4cb209174774d443e0f34))
* **deps:** bump cryptography from 50.0.1 to 51.0.1 ([#426](https://github.com/westonplatter/ngv-trader/issues/426)) ([653fa22](https://github.com/westonplatter/ngv-trader/commit/653fa22599227424da229291752ffaf9719c918d))
* **deps:** bump fastapi from 0.162.0 to 0.163.2 ([#412](https://github.com/westonplatter/ngv-trader/issues/412)) ([1d7988b](https://github.com/westonplatter/ngv-trader/commit/1d7988bf518d5f0d83912ce1b30ccaf4fe894341))
* **deps:** bump fastapi from 0.163.2 to 0.165.0 ([#416](https://github.com/westonplatter/ngv-trader/issues/416)) ([4c13f62](https://github.com/westonplatter/ngv-trader/commit/4c13f62e7b0b6e8bbf02d0014cb651fe20756ed8))
* **deps:** bump fastapi from 0.165.0 to 0.168.1 ([#430](https://github.com/westonplatter/ngv-trader/issues/430)) ([96e3d28](https://github.com/westonplatter/ngv-trader/commit/96e3d2837cf4f8e5e995cb15a8f6ab9920f58cce))
* **deps:** bump pyarrow from 24.0.0 to 26.0.1 ([#434](https://github.com/westonplatter/ngv-trader/issues/434)) ([10cbce0](https://github.com/westonplatter/ngv-trader/commit/10cbce0f264200fd7c87417e433f14457f0d0f44))


### Continuous Integration

* **deps:** bump astral-sh/setup-uv from 10.3.0 to 10.4.2 ([#424](https://github.com/westonplatter/ngv-trader/issues/424)) ([a19f61c](https://github.com/westonplatter/ngv-trader/commit/a19f61c92a9b68e96036411337478a8fea821518))

## [0.3.1](https://github.com/westonplatter/ngv-trader/compare/v0.3.0...v0.3.1) (2026-12-01)


### Bug Fixes

* **jobs:** fill viewport height on the jobs and orders tables ([#409](https://github.com/westonplatter/ngv-trader/issues/409)) ([2439b6e](https://github.com/westonplatter/ngv-trader/commit/2439b6e5bfdc2a806bb23487cc2bcf5258f57be2))

## [0.3.0](https://github.com/westonplatter/ngv-trader/compare/v0.2.3...v0.3.0) (2026-11-29)


### ⚠ BREAKING CHANGES

* remove the tradebot chat feature ([#406](https://github.com/westonplatter/ngv-trader/issues/406))

### Features

* **api:** add contract lookup endpoint ([#402](https://github.com/westonplatter/ngv-trader/issues/402)) ([8063405](https://github.com/westonplatter/ngv-trader/commit/806340510babf122853928e7f03cbe21a855ea4e))
* **jobs:** validate job payloads with one Pydantic model per job type ([#404](https://github.com/westonplatter/ngv-trader/issues/404)) ([5eb888f](https://github.com/westonplatter/ngv-trader/commit/5eb888f6699d8b8f9ab31114a965c77ee4bb71fd))


### Bug Fixes

* date expiry math on the exchange calendar; read env at runtime ([#393](https://github.com/westonplatter/ngv-trader/issues/393)) ([241d6ab](https://github.com/westonplatter/ngv-trader/commit/241d6ab87ae8b373b9eb2bbc5e501c896384aee7))
* **orders:** log broker order fetch failures by call name ([#390](https://github.com/westonplatter/ngv-trader/issues/390)) ([7cc4698](https://github.com/westonplatter/ngv-trader/commit/7cc4698b12ee779f10c1e53e830fa1c4943cee84))


### Code Refactoring

* **api:** inject the db session into futures routes ([#395](https://github.com/westonplatter/ngv-trader/issues/395)) ([3ab76ef](https://github.com/westonplatter/ngv-trader/commit/3ab76efcd1a7d13e3dec30755883da3bfa3763a4))
* **api:** move trade lifecycle rules and trade-group list queries into services ([#397](https://github.com/westonplatter/ngv-trader/issues/397)) ([cdf9b69](https://github.com/westonplatter/ngv-trader/commit/cdf9b69776446504f73896aac81b1f3d1805fa65))
* cache crypto keys with functools.cache; drop init re-exports ([#394](https://github.com/westonplatter/ngv-trader/issues/394)) ([d5ee274](https://github.com/westonplatter/ngv-trader/commit/d5ee2742d7121186ceb34861961ba545c5e0ba04))
* **jobs:** parse FlexQuery job payloads with their models ([#405](https://github.com/westonplatter/ngv-trader/issues/405)) ([e049eb9](https://github.com/westonplatter/ngv-trader/commit/e049eb9b764e26af3553f8b38a36964364ea0e82))
* remove the tradebot chat feature ([#406](https://github.com/westonplatter/ngv-trader/issues/406)) ([2e05b76](https://github.com/westonplatter/ngv-trader/commit/2e05b76f0a4f6c878645ea7c7b2b53f53e76d2bb))
* **trade-groups:** move the assignment writes into a service ([#399](https://github.com/westonplatter/ngv-trader/issues/399)) ([1d4fbef](https://github.com/westonplatter/ngv-trader/commit/1d4fbef137662559ee77847180b35b766cf2795d))
* **tws:** add TwsConnection and connect TWS sessions in one place ([#396](https://github.com/westonplatter/ngv-trader/issues/396)) ([599125a](https://github.com/westonplatter/ngv-trader/commit/599125a0007eac8fcbba87af4a8526abd7ecef67))
* **workers:** move function-level imports to the top of the file ([#392](https://github.com/westonplatter/ngv-trader/issues/392)) ([c71bd76](https://github.com/westonplatter/ngv-trader/commit/c71bd769cda828a9222bea506f17b75926a070bc))


### Miscellaneous Chores

* **lint:** import Sequence from collections.abc and fix trunk ruff config ([#401](https://github.com/westonplatter/ngv-trader/issues/401)) ([a6067f2](https://github.com/westonplatter/ngv-trader/commit/a6067f258a74d679d404024ca4847c362e47063a))


### Tests

* **jobs:** pin how worker handlers read job payloads before typing them ([#403](https://github.com/westonplatter/ngv-trader/issues/403)) ([0e1a021](https://github.com/westonplatter/ngv-trader/commit/0e1a0216793285addf4a8b761a71a726ac24ce74))
* **trade-groups:** pin down the assignment routes before moving them to a service ([#398](https://github.com/westonplatter/ngv-trader/issues/398)) ([507b17b](https://github.com/westonplatter/ngv-trader/commit/507b17b82425474a01b1645970b5a0f75fb8f6a3))


### Styles

* **lint:** enforce sorted and unused imports with Ruff ([#400](https://github.com/westonplatter/ngv-trader/issues/400)) ([a805844](https://github.com/westonplatter/ngv-trader/commit/a8058440514caa3a55e278bcede36cfb715dde2b))

## [0.2.3](https://github.com/westonplatter/ngv-trader/compare/v0.2.2...v0.2.3) (2026-11-27)


### Build System

* require python 3.13 ([#386](https://github.com/westonplatter/ngv-trader/issues/386)) ([2742139](https://github.com/westonplatter/ngv-trader/commit/2742139450d91af67759e632d7286675b435dd2e))

## [0.2.2](https://github.com/westonplatter/ngv-trader/compare/v0.2.1...v0.2.2) (2026-11-27)


### Features

* **orders:** sync working orders live from TWS ([#388](https://github.com/westonplatter/ngv-trader/issues/388)) ([04b1b3a](https://github.com/westonplatter/ngv-trader/commit/04b1b3a034f06a79096c65e86420a2f6ff67fb9a))
* **trade-groups:** split p&l card into core and incremental ([#387](https://github.com/westonplatter/ngv-trader/issues/387)) ([5305dbf](https://github.com/westonplatter/ngv-trader/commit/5305dbffd8c38a9ab3ddc743b5b81dca62f74169))


### Documentation

* plan the ib_async v3 upgrade ([#381](https://github.com/westonplatter/ngv-trader/issues/381)) ([216f6d5](https://github.com/westonplatter/ngv-trader/commit/216f6d57f9e886b078e0a4b95da5e57809250d68))


### Miscellaneous Chores

* **deps-dev:** bump @vitejs/plugin-react from 6.2.1 to 6.3.0 in /frontend ([#384](https://github.com/westonplatter/ngv-trader/issues/384)) ([54a7649](https://github.com/westonplatter/ngv-trader/commit/54a764923c03d0f6c588c28afa89e25301a0eab2))
* **deps-dev:** bump @vitejs/plugin-react in /frontend ([54a7649](https://github.com/westonplatter/ngv-trader/commit/54a764923c03d0f6c588c28afa89e25301a0eab2))
* **deps-dev:** bump typer from 0.27.2 to 0.29.0 ([#385](https://github.com/westonplatter/ngv-trader/issues/385)) ([a42d7eb](https://github.com/westonplatter/ngv-trader/commit/a42d7eb31251a013cdc0cf2a4cd06346aeb7dd4e))
* **deps:** bump plotly.js from 4.2.0 to 4.3.0 in /frontend ([#383](https://github.com/westonplatter/ngv-trader/issues/383)) ([47a0b5b](https://github.com/westonplatter/ngv-trader/commit/47a0b5bd6c2a110331a1c24838997aee3c912aac))

## [0.2.1](https://github.com/westonplatter/ngv-trader/compare/v0.2.0...v0.2.1) (2026-11-19)


### Features

* **dev:** add git worktree workflow for parallel agents ([#373](https://github.com/westonplatter/ngv-trader/issues/373)) ([544225a](https://github.com/westonplatter/ngv-trader/commit/544225a824cd904e863ae3df1c6e8b7a6d923eba))


### Documentation

* add the post-refactor verification findings, report, and handoff ([#363](https://github.com/westonplatter/ngv-trader/issues/363)) ([0acb1c8](https://github.com/westonplatter/ngv-trader/commit/0acb1c830c263830e28feff9ecf7b871d482f484))
* **contributing:** explain how to request a CodeRabbit review ([#375](https://github.com/westonplatter/ngv-trader/issues/375)) ([b62860e](https://github.com/westonplatter/ngv-trader/commit/b62860e1b89de427b3f49e6f346fd506168e5778))


### Miscellaneous Chores

* **deps-dev:** bump @vitejs/plugin-react from 6.1.1 to 6.2.1 in /frontend ([#378](https://github.com/westonplatter/ngv-trader/issues/378)) ([1deab34](https://github.com/westonplatter/ngv-trader/commit/1deab3465856a3a112b3f1fe85ccf9108669b36e))
* **deps-dev:** bump @vitejs/plugin-react in /frontend ([1deab34](https://github.com/westonplatter/ngv-trader/commit/1deab3465856a3a112b3f1fe85ccf9108669b36e))
* **deps-dev:** bump eslint from 10.12.0 to 10.13.0 in /frontend ([#367](https://github.com/westonplatter/ngv-trader/issues/367)) ([8d22795](https://github.com/westonplatter/ngv-trader/commit/8d2279579edb0ed2b188c93995c82c3b87627822))
* **deps-dev:** bump eslint from 10.13.0 to 10.14.0 in /frontend ([#379](https://github.com/westonplatter/ngv-trader/issues/379)) ([4ec4a87](https://github.com/westonplatter/ngv-trader/commit/4ec4a8742982259c3b38c872150b4b5d2c258977))
* **deps-dev:** bump globals from 17.13.0 to 17.14.0 in /frontend ([#376](https://github.com/westonplatter/ngv-trader/issues/376)) ([ddf0a4f](https://github.com/westonplatter/ngv-trader/commit/ddf0a4f1852591d40446f993849bcf898a9497a0))
* **deps-dev:** bump pytest from 9.1.1 to 9.2.0 ([#371](https://github.com/westonplatter/ngv-trader/issues/371)) ([5ba6d17](https://github.com/westonplatter/ngv-trader/commit/5ba6d1729e0f6314b4236d99b68ffa82e38c71b7))
* **deps-dev:** bump typescript-eslint from 8.71.1 to 8.72.1 in /frontend ([#370](https://github.com/westonplatter/ngv-trader/issues/370)) ([5601e63](https://github.com/westonplatter/ngv-trader/commit/5601e63d099dd79140328feb41010ffd52edf837))
* **deps-dev:** bump typescript-eslint in /frontend ([5601e63](https://github.com/westonplatter/ngv-trader/commit/5601e63d099dd79140328feb41010ffd52edf837))
* **deps:** bump fastapi from 0.143.0 to 0.162.0 ([#372](https://github.com/westonplatter/ngv-trader/issues/372)) ([fd81aff](https://github.com/westonplatter/ngv-trader/commit/fd81aff4a6d6838ba9164be92b79b5ab7644a606))
* **deps:** bump opentelemetry-api from 1.45.1 to 1.45.2 ([#374](https://github.com/westonplatter/ngv-trader/issues/374)) ([c8c678f](https://github.com/westonplatter/ngv-trader/commit/c8c678fe2bf28a13bffaf80f8a8eaf9a47471240))
* **deps:** bump plotly.js from 4.1.1 to 4.2.0 in /frontend ([#377](https://github.com/westonplatter/ngv-trader/issues/377)) ([049fd77](https://github.com/westonplatter/ngv-trader/commit/049fd7753fd1ded7fea485bf945376ab1a1e09b2))
* **release:** remove the 0.2.0 release-as pin ([#361](https://github.com/westonplatter/ngv-trader/issues/361)) ([4fba0e5](https://github.com/westonplatter/ngv-trader/commit/4fba0e592a9e263ae2c412a8a97400005e51e46b))


### Continuous Integration

* **deps:** bump astral-sh/setup-uv from 10.2.0 to 10.3.0 ([#308](https://github.com/westonplatter/ngv-trader/issues/308)) ([0223b54](https://github.com/westonplatter/ngv-trader/commit/0223b5470d52ec7189801f15eddaa7eaea4a6331))
* **tests:** pin python to 3.12 in the workflow ([#366](https://github.com/westonplatter/ngv-trader/issues/366)) ([e529f3f](https://github.com/westonplatter/ngv-trader/commit/e529f3fd0deb12f79d313ac8aa67f26724f03e84))

## [0.2.0](https://github.com/westonplatter/ngv-trader/compare/v0.1.18...v0.2.0) (2026-11-01)


### Features

* add free-form tags and tasks ([#313](https://github.com/westonplatter/ngv-trader/issues/313)) ([6e3c3a5](https://github.com/westonplatter/ngv-trader/commit/6e3c3a5c1ddd30aea18497811d9debfa5a8c146a))
* **frontend:** change a trade group's strategy ([#319](https://github.com/westonplatter/ngv-trader/issues/319)) ([d3d05cb](https://github.com/westonplatter/ngv-trader/commit/d3d05cb708bf5c0fd86d871ba275cf26e65e0edb))
* **frontend:** show tags and tasks in demo mode ([#314](https://github.com/westonplatter/ngv-trader/issues/314)) ([67e99f8](https://github.com/westonplatter/ngv-trader/commit/67e99f8cab278f0c4e45af8296d23d710850d8fe))


### Bug Fixes

* **frontend:** give every remaining button an explicit type ([#345](https://github.com/westonplatter/ngv-trader/issues/345)) ([62a54ea](https://github.com/westonplatter/ngv-trader/commit/62a54ea8c961e6b5c40b0c8d704683c1da263e8b))
* **frontend:** poll jobs slowly while SSE is up; handle a failed structure delete ([#331](https://github.com/westonplatter/ngv-trader/issues/331)) ([5c41417](https://github.com/westonplatter/ngv-trader/commit/5c4141706a3c90c500a1ac15a7efaad299b184e8))
* **positions:** clear a fully flat account on the Flex position sync ([#320](https://github.com/westonplatter/ngv-trader/issues/320)) ([1ec314b](https://github.com/westonplatter/ngv-trader/commit/1ec314b71104eeb66a8d61f98460421177a03df4))


### Documentation

* add tags-and-tasks spec and rename trade-tagging doc ([#311](https://github.com/westonplatter/ngv-trader/issues/311)) ([eeaa9f2](https://github.com/westonplatter/ngv-trader/commit/eeaa9f2a26904cba66babe2ef2f996b8768b7436))
* plan tests for the IB-facing chain and market-data jobs ([#360](https://github.com/westonplatter/ngv-trader/issues/360)) ([42cd4d4](https://github.com/westonplatter/ngv-trader/commit/42cd4d4a27db9864cf8299457d873cf1d6009c93))
* plan to trim overlapping backend tests ([#352](https://github.com/westonplatter/ngv-trader/issues/352)) ([4610873](https://github.com/westonplatter/ngv-trader/commit/4610873caa3b6449051830b156226aceb13f1526))
* **readme:** add trades page screenshot ([#297](https://github.com/westonplatter/ngv-trader/issues/297)) ([bb75eaf](https://github.com/westonplatter/ngv-trader/commit/bb75eafd968b78eb6c9259872628ac956eb81c63))


### Code Refactoring

* **api:** build tag links in one place; end router-to-router imports ([#327](https://github.com/westonplatter/ngv-trader/issues/327)) ([efda110](https://github.com/westonplatter/ngv-trader/commit/efda110f4b38917343583a31dc5e3420ab02de20))
* **api:** share tag schemas and catalog logic across routers ([#321](https://github.com/westonplatter/ngv-trader/issues/321)) ([7cc02b0](https://github.com/westonplatter/ngv-trader/commit/7cc02b042d9d087c21b24c40b2b2df9f552dcbf6))
* **contracts:** enqueue the IBKR lookup instead of calling TWS from the API ([#348](https://github.com/westonplatter/ngv-trader/issues/348)) ([24d59a8](https://github.com/westonplatter/ngv-trader/commit/24d59a8412b9691a18504534cd5eeba2f979ed22))
* **contracts:** share the option selector hooks and give FOP a real spec ([#340](https://github.com/westonplatter/ngv-trader/issues/340)) ([d5ac84e](https://github.com/westonplatter/ngv-trader/commit/d5ac84ec4cac1e965f464856b4a3e183a477d173))
* **db:** move strategies out of the tag tables ([#312](https://github.com/westonplatter/ngv-trader/issues/312)) ([3b92eb5](https://github.com/westonplatter/ngv-trader/commit/3b92eb5901e541f540723032789799c5daddd952))
* **domain:** add StrEnum vocabularies for statuses, roles, sources, and entity types ([#339](https://github.com/westonplatter/ngv-trader/issues/339)) ([357c0b5](https://github.com/westonplatter/ngv-trader/commit/357c0b5f561c298a8acea96c374ac92c3c071267))
* **frontend:** drive the trade-group picker search from state ([#357](https://github.com/westonplatter/ngv-trader/issues/357)) ([5ded5e3](https://github.com/westonplatter/ngv-trader/commit/5ded5e359e5b22094838402e9502b08afd0587af))
* **frontend:** hoist the repeated bordered-button classes ([#350](https://github.com/westonplatter/ngv-trader/issues/350)) ([23fffba](https://github.com/westonplatter/ngv-trader/commit/23fffba4dea98b76ddfc8229c9535aa66dcfd755))
* **frontend:** mask money and quantity through one formatters hook ([#349](https://github.com/westonplatter/ngv-trader/issues/349)) ([17105d5](https://github.com/westonplatter/ngv-trader/commit/17105d5ccbc9af4cf55644adcb230576d1e0538b))
* **frontend:** one api client plus sse-list and job-watcher hooks ([#325](https://github.com/westonplatter/ngv-trader/issues/325)) ([bda848c](https://github.com/westonplatter/ngv-trader/commit/bda848c0af21b5ca8c3b9e14f4f69cb8acdc13dc))
* **frontend:** share one table sort across positions and strategies ([#342](https://github.com/westonplatter/ngv-trader/issues/342)) ([5e6effa](https://github.com/westonplatter/ngv-trader/commit/5e6effacedd5bc997cbed8b7797888ef1a2ba5e5))
* **frontend:** share the API client, async-action hook, and tag atoms ([#324](https://github.com/westonplatter/ngv-trader/issues/324)) ([78b05cf](https://github.com/westonplatter/ngv-trader/commit/78b05cfd12327d80e0b75a1c99d262c453d08309))
* **frontend:** shared API client, types folder, and style guide ([#326](https://github.com/westonplatter/ngv-trader/issues/326)) ([e6686a8](https://github.com/westonplatter/ngv-trader/commit/e6686a83686fea46b079823e9c0cd1e1c77657fb))
* **orders:** enforce the order state machine and move the worker policy into a service ([#344](https://github.com/westonplatter/ngv-trader/issues/344)) ([f586643](https://github.com/westonplatter/ngv-trader/commit/f586643995397c7a921088f94adb4b4e8acd1e2e))
* **pnl:** one overlay facade and one realized-pnl rule for trade groups ([#328](https://github.com/westonplatter/ngv-trader/issues/328)) ([b54dd0a](https://github.com/westonplatter/ngv-trader/commit/b54dd0a5c404ae1b97758aacfa242f0640273f90))
* **pricing:** split the page into hooks, lib, and panes ([#336](https://github.com/westonplatter/ngv-trader/issues/336)) ([7449853](https://github.com/westonplatter/ngv-trader/commit/7449853c37af22357d465e22096b370636d0539d))
* **semantic:** rename the tag dimension to trade_group ([#318](https://github.com/westonplatter/ngv-trader/issues/318)) ([7dd4905](https://github.com/westonplatter/ngv-trader/commit/7dd4905b5585354672871cccae41c4c5a5816d86))
* **services:** define now_utc once in src/utils/time ([#351](https://github.com/westonplatter/ngv-trader/issues/351)) ([b241da6](https://github.com/westonplatter/ngv-trader/commit/b241da6fa05e718034432ba782fa1bb8376f84fb))
* **services:** look up item entity types through one registry ([#343](https://github.com/westonplatter/ngv-trader/issues/343)) ([91cd64d](https://github.com/westonplatter/ngv-trader/commit/91cd64d9dbcc56533bf35b9bd5b3c689f50e90f1))
* **services:** share the order group key and move response schemas out of routers ([#341](https://github.com/westonplatter/ngv-trader/issues/341)) ([3388d7c](https://github.com/westonplatter/ngv-trader/commit/3388d7c6bc0496975777402c7e4b3a00b82ef80b))
* **services:** split item_links into refs, links, and descriptions ([#322](https://github.com/westonplatter/ngv-trader/issues/322)) ([800b894](https://github.com/westonplatter/ngv-trader/commit/800b8945d1ee9a11e55ac768d4be084133513fb4))
* **strategies:** derive trade-group detail from one hook ([#329](https://github.com/westonplatter/ngv-trader/issues/329)) ([5184299](https://github.com/westonplatter/ngv-trader/commit/518429947cdbe3cd8d7a3fa97c2d017af5bb5e92))
* **strategies:** split the Strategy P&L table into hooks and panes ([#356](https://github.com/westonplatter/ngv-trader/issues/356)) ([b43babe](https://github.com/westonplatter/ngv-trader/commit/b43babe015a1047c6fad609a53f8beddb6eadc1d))
* **strategies:** split the workspace into hooks, lib, and panes ([#335](https://github.com/westonplatter/ngv-trader/issues/335)) ([78e28e0](https://github.com/westonplatter/ngv-trader/commit/78e28e0ad2dd709948c44c1e0b07175fcb3b2ff9))
* **sync:** one fill ingest behind the FlexQuery and TWS trade syncs ([#338](https://github.com/westonplatter/ngv-trader/issues/338)) ([90eae34](https://github.com/westonplatter/ngv-trader/commit/90eae34d1f39a8f7e56929e3c499621a20cd1876))
* **tags:** split the Tags page into hooks, lib, and panes ([#355](https://github.com/westonplatter/ngv-trader/issues/355)) ([b3897da](https://github.com/westonplatter/ngv-trader/commit/b3897dad2a7758db0c50dbd8e24d3d7df2194654))
* **tradebot:** derive tool specs and handlers from one registry ([#347](https://github.com/westonplatter/ngv-trader/issues/347)) ([726f4fa](https://github.com/westonplatter/ngv-trader/commit/726f4fa52518991264b38c903f3040c0d1e870b4))
* **trades:** split the page into hooks, lib, and panes ([#332](https://github.com/westonplatter/ngv-trader/issues/332)) ([ea8da7f](https://github.com/westonplatter/ngv-trader/commit/ea8da7f272c79cf5fafee1f4bccceac39e07f456))


### Miscellaneous Chores

* **deps-dev:** bump eslint from 10.11.0 to 10.12.0 in /frontend ([#304](https://github.com/westonplatter/ngv-trader/issues/304)) ([3e73a8f](https://github.com/westonplatter/ngv-trader/commit/3e73a8fea4ef8f06fcb074127568d0112305b33b))
* **deps-dev:** bump globals from 17.12.0 to 17.13.0 in /frontend ([#305](https://github.com/westonplatter/ngv-trader/issues/305)) ([f0bfee1](https://github.com/westonplatter/ngv-trader/commit/f0bfee1559506663650e6ccf5629ae593ab667bf))
* **deps-dev:** bump ruff from 0.16.5 to 0.17.0 ([#309](https://github.com/westonplatter/ngv-trader/issues/309)) ([bc8cd37](https://github.com/westonplatter/ngv-trader/commit/bc8cd372eefa73df5f8c20767d6c9a0e25408529))
* **deps-dev:** bump typescript-eslint from 8.70.1 to 8.71.1 in /frontend ([#302](https://github.com/westonplatter/ngv-trader/issues/302)) ([b4a2a0d](https://github.com/westonplatter/ngv-trader/commit/b4a2a0dc2f51d364038cbbf381f667df6a14226d))
* **deps-dev:** bump typescript-eslint in /frontend ([b4a2a0d](https://github.com/westonplatter/ngv-trader/commit/b4a2a0dc2f51d364038cbbf381f667df6a14226d))
* **deps:** bump certifi from 2026.1.4 to 2026.10.19 ([#306](https://github.com/westonplatter/ngv-trader/issues/306)) ([46e103b](https://github.com/westonplatter/ngv-trader/commit/46e103b1c97ca2615bfabc33296611cfb281ea32))
* **deps:** bump fastapi from 0.141.1 to 0.142.2 ([#300](https://github.com/westonplatter/ngv-trader/issues/300)) ([f037846](https://github.com/westonplatter/ngv-trader/commit/f0378460dfcca4265c3ef3e1b13bd83b56cf3069))
* **deps:** bump fastapi from 0.142.2 to 0.143.0 ([#310](https://github.com/westonplatter/ngv-trader/issues/310)) ([208389a](https://github.com/westonplatter/ngv-trader/commit/208389ae8e90dbd6dd1216e596d147d1618f80f1))
* **deps:** bump langgraph from 1.2.11 to 1.2.14 ([#315](https://github.com/westonplatter/ngv-trader/issues/315)) ([cff0e4a](https://github.com/westonplatter/ngv-trader/commit/cff0e4a4d14037cca05f1ec1a569444786fb87a7))
* **deps:** bump mcp from 2.2.0 to 2.3.0 ([#303](https://github.com/westonplatter/ngv-trader/issues/303)) ([34c8c13](https://github.com/westonplatter/ngv-trader/commit/34c8c13f3a5cc05deb23b047220ed21f0849d512))
* **deps:** bump opentelemetry-api from 1.44.0 to 1.45.1 ([#307](https://github.com/westonplatter/ngv-trader/issues/307)) ([2642032](https://github.com/westonplatter/ngv-trader/commit/2642032f354106384225bb713224e1fc6be8e636))
* **docs:** move screenshots to the media branch and fix screenshot.mjs ([#317](https://github.com/westonplatter/ngv-trader/issues/317)) ([7d4fb24](https://github.com/westonplatter/ngv-trader/commit/7d4fb241ba6dcfa316d083e492167314d56acaec))
* **frontend:** remove unused Vite template files ([#346](https://github.com/westonplatter/ngv-trader/issues/346)) ([e05611d](https://github.com/westonplatter/ngv-trader/commit/e05611d00b897df5a161ba56330ae42e1a707e43))
* **lint:** clear the Ruff complexity findings and run Ruff in CI ([#353](https://github.com/westonplatter/ngv-trader/issues/353)) ([333c99b](https://github.com/westonplatter/ngv-trader/commit/333c99bb430bf502ea8cec3628aeedd04ae25494))
* **python:** pin the Ruff line length and format to it ([#323](https://github.com/westonplatter/ngv-trader/issues/323)) ([b780567](https://github.com/westonplatter/ngv-trader/commit/b7805675ba6393daebca146f36af3378be3aec84))
* **release:** pin the next release to 0.2.0 ([#359](https://github.com/westonplatter/ngv-trader/issues/359)) ([f588b06](https://github.com/westonplatter/ngv-trader/commit/f588b06638dff65c08e895c94d009a04d5233812))
* **release:** set the next release to 0.2.0 ([#358](https://github.com/westonplatter/ngv-trader/issues/358)) ([a8ba91d](https://github.com/westonplatter/ngv-trader/commit/a8ba91d73281e7403e02ee7db41b4539cf86f05f))


### Performance Improvements

* **frontend:** lazy-load the pricing page ([#337](https://github.com/westonplatter/ngv-trader/issues/337)) ([2aac20f](https://github.com/westonplatter/ngv-trader/commit/2aac20fdefd38f228440b6671ac2054d8429bfa4))


### Continuous Integration

* record GitHub repo settings in .github/settings ([#301](https://github.com/westonplatter/ngv-trader/issues/301)) ([68bb6d4](https://github.com/westonplatter/ngv-trader/commit/68bb6d41bce6e9a40f3bd710788cc03b367087ab))

## [0.1.18](https://github.com/westonplatter/ngv-trader/compare/v0.1.17...v0.1.18) (2026-10-10)


### Documentation

* restructure AGENTS.md and docs/ for progressive disclosure ([#295](https://github.com/westonplatter/ngv-trader/issues/295)) ([badd487](https://github.com/westonplatter/ngv-trader/commit/badd487f6485b12d735ce62cff34eda208197c9c))

## [0.1.17](https://github.com/westonplatter/ngv-trader/compare/v0.1.16...v0.1.17) (2026-10-10)


### Miscellaneous Chores

* **deps-dev:** bump @vitejs/plugin-react from 6.0.5 to 6.1.1 in /frontend ([#262](https://github.com/westonplatter/ngv-trader/issues/262)) ([4629483](https://github.com/westonplatter/ngv-trader/commit/46294830461fa5c421df1d69fab9a7a9d31da36a))
* **deps-dev:** bump vite from 8.2.2 to 8.3.1 in /frontend ([#289](https://github.com/westonplatter/ngv-trader/issues/289)) ([388917c](https://github.com/westonplatter/ngv-trader/commit/388917c9316d1d9bc484004681d80e2e3c535e5a))
* **deps:** bump alembic, pyjwt, urllib3, mako ([#293](https://github.com/westonplatter/ngv-trader/issues/293)) ([04e485f](https://github.com/westonplatter/ngv-trader/commit/04e485f36410b817ad840849ce0e1d8c9823ec1c))
* **deps:** bump frontend linters, vite plugin, and plotly.js v4 ([#255](https://github.com/westonplatter/ngv-trader/issues/255)) ([b009295](https://github.com/westonplatter/ngv-trader/commit/b009295dcdc89e37d48e7317302261280075aa34))
* **deps:** bump frontend low-tier dev deps ([#290](https://github.com/westonplatter/ngv-trader/issues/290)) ([8ab193d](https://github.com/westonplatter/ngv-trader/commit/8ab193dcd96ff14126d145a08db7153e32762a59))
* **deps:** bump langgraph-sdk 0.4.2 -&gt; 0.4.4 ([#292](https://github.com/westonplatter/ngv-trader/issues/292)) ([a7e9bfb](https://github.com/westonplatter/ngv-trader/commit/a7e9bfb87f493cc1de4a15f3292569deb98ef6ef))
* **deps:** bump react 19.3, eslint, typescript-eslint ([#291](https://github.com/westonplatter/ngv-trader/issues/291)) ([7c9eaac](https://github.com/westonplatter/ngv-trader/commit/7c9eaace96fd93592005ebde677b058f5624ff7a))
* **deps:** bump sqlalchemy from 2.0.52 to 2.1.1 ([#288](https://github.com/westonplatter/ngv-trader/issues/288)) ([591b71b](https://github.com/westonplatter/ngv-trader/commit/591b71b4722fdbf93464cdc2a6db46256fb4bc0a))
* **deps:** bump vite 8.3.1 and @vitejs/plugin-react 6.1.1 ([#294](https://github.com/westonplatter/ngv-trader/issues/294)) ([1a469a1](https://github.com/westonplatter/ngv-trader/commit/1a469a10aa255b74670e906a22306d9a13ff262f))


### Continuous Integration

* **deps:** bump astral-sh/setup-uv from 10.0.1 to 10.2.0 ([#275](https://github.com/westonplatter/ngv-trader/issues/275)) ([e45db56](https://github.com/westonplatter/ngv-trader/commit/e45db56a94573e44693b493243c946ea21900829))
* **deps:** skip dependabot patch bumps except security updates ([#284](https://github.com/westonplatter/ngv-trader/issues/284)) ([c629f59](https://github.com/westonplatter/ngv-trader/commit/c629f597071f3f421dc598962badfc0f102ad0c0))

## [0.1.16](https://github.com/westonplatter/ngv-trader/compare/v0.1.15...v0.1.16) (2026-10-10)


### Features

* adopt beads tracker, add 3 day sync, preserve stored greeks ([#203](https://github.com/westonplatter/ngv-trader/issues/203)) ([ee829be](https://github.com/westonplatter/ngv-trader/commit/ee829be0e9c37e48bdb04a04ea83eca97d4b8972))
* **strategies:** split shared positions across groups and add cost basis ([#283](https://github.com/westonplatter/ngv-trader/issues/283)) ([eb8fecd](https://github.com/westonplatter/ngv-trader/commit/eb8fecd23f593feadc70e90ea331dede8dbe4634))


### Bug Fixes

* **frontend:** green the frontend — typescript 6, build, lint, tests ([#198](https://github.com/westonplatter/ngv-trader/issues/198)) ([708efcf](https://github.com/westonplatter/ngv-trader/commit/708efcf712919cfb42347b283f0dca03b62bae32))
* **positions:** stop trusting a stale live overlay over settled data ([#219](https://github.com/westonplatter/ngv-trader/issues/219)) ([5ae732b](https://github.com/westonplatter/ngv-trader/commit/5ae732bf6c2958ddd1c2cb38010b7be178d6806e))
* **tests:** date the settled snapshot fixture on the CT clock ([#223](https://github.com/westonplatter/ngv-trader/issues/223)) ([6be2651](https://github.com/westonplatter/ngv-trader/commit/6be26513b78052943e4d6a8dd3c82f8b0d8f420c))


### Documentation

* keep account aliases out of committed content ([#220](https://github.com/westonplatter/ngv-trader/issues/220)) ([3ef7cec](https://github.com/westonplatter/ngv-trader/commit/3ef7cec362bdc78c34dd0aec8fa45aac15c25d02))


### Code Refactoring

* **skills:** generalize grouped dependency upgrades ([#227](https://github.com/westonplatter/ngv-trader/issues/227)) ([e1adade](https://github.com/westonplatter/ngv-trader/commit/e1adade076e2fb7ed682dcb16cd24c127e8f87f2))


### Miscellaneous Chores

* **beads:** join the shared ngv_fund beads store ([#232](https://github.com/westonplatter/ngv-trader/issues/232)) ([7ae9d67](https://github.com/westonplatter/ngv-trader/commit/7ae9d673253f34f1015b3596fdee238e1acd29bb))
* **deps-dev:** bump @types/node from 24.12.0 to 26.1.2 in /frontend ([#161](https://github.com/westonplatter/ngv-trader/issues/161)) ([e9da3a8](https://github.com/westonplatter/ngv-trader/commit/e9da3a89046daaf0fac09fb9a6be8696965d1a5e))
* **deps-dev:** bump ruff from 0.16.0 to 0.16.1 ([#181](https://github.com/westonplatter/ngv-trader/issues/181)) ([b25ba48](https://github.com/westonplatter/ngv-trader/commit/b25ba48f4c11f04e6f44cc8e61c1b3ed745e84cb))
* **deps:** bump plotly.js from 3.7.0 to 4.1.1 in /frontend ([#270](https://github.com/westonplatter/ngv-trader/issues/270)) ([f388bd6](https://github.com/westonplatter/ngv-trader/commit/f388bd63876e994dba3042b8518351a3e7f1d498))
* **deps:** bump typescript-eslint from 8.66.0 to 8.67.0 in frontend ([#230](https://github.com/westonplatter/ngv-trader/issues/230)) ([f5b6b4c](https://github.com/westonplatter/ngv-trader/commit/f5b6b4c8912885c91b708d21f52be7bb7e24633d))
* **deps:** group easy frontend bumps (types, vite, eslint-refresh, globals) ([#253](https://github.com/westonplatter/ngv-trader/issues/253)) ([56596ba](https://github.com/westonplatter/ngv-trader/commit/56596babcd054eb7d11ac82a9a644791d75dbb54))
* **deps:** group low-risk frontend bumps (ai, @ai-sdk/react, @types/react) ([#221](https://github.com/westonplatter/ngv-trader/issues/221)) ([3f4f238](https://github.com/westonplatter/ngv-trader/commit/3f4f23891f79056df987fd2d69e85543cb66835b))
* **deps:** group low-risk frontend bumps (ai, eslint, vite, types) ([#229](https://github.com/westonplatter/ngv-trader/issues/229)) ([bc86752](https://github.com/westonplatter/ngv-trader/commit/bc867528e5706172c983ed7cadf79519d1ba08c8))
* **deps:** group low-risk python bumps (alembic, sqlalchemy, langgraph, ruff) ([#222](https://github.com/westonplatter/ngv-trader/issues/222)) ([1bb997c](https://github.com/westonplatter/ngv-trader/commit/1bb997c4c1eb7f22799c97a1f79eab07ff4f2a3f))
* **deps:** group low-risk python bumps (cryptography, typer, ruff) ([#249](https://github.com/westonplatter/ngv-trader/issues/249)) ([d518b8b](https://github.com/westonplatter/ngv-trader/commit/d518b8b2d5c6d2d2d67e8284d679db67cef4d384))
* **deps:** group low-risk python bumps (python-dotenv, ruff) ([#228](https://github.com/westonplatter/ngv-trader/issues/228)) ([4fb4d88](https://github.com/westonplatter/ngv-trader/commit/4fb4d88ea40ae2b8d30ca325f9fd0953d971fcc8))
* **deps:** group medium-tier python bumps (mcp, anyio) ([#254](https://github.com/westonplatter/ngv-trader/issues/254)) ([c001614](https://github.com/westonplatter/ngv-trader/commit/c0016143cc5098c6880a97774b59ae37a308db31))
* **deps:** upgrade mcp to 2.0 and migrate semantic server ([#231](https://github.com/westonplatter/ngv-trader/issues/231)) ([0e48fd5](https://github.com/westonplatter/ngv-trader/commit/0e48fd53522d9817a1fc5c19fe216569f3d9a4e4))


### Continuous Integration

* **deps:** bump astral-sh/setup-uv from 9.0.0 to 10.0.1 ([#224](https://github.com/westonplatter/ngv-trader/issues/224)) ([52662a1](https://github.com/westonplatter/ngv-trader/commit/52662a1386178a111cf3b84f56dcf3cb179f248c))
* run frontend typecheck, lint, tests and build ([#202](https://github.com/westonplatter/ngv-trader/issues/202)) ([3dbed96](https://github.com/westonplatter/ngv-trader/commit/3dbed966a1d519f0cc6379d00694451fca0734eb))

## [0.1.15](https://github.com/westonplatter/ngv-trader/compare/v0.1.14...v0.1.15) (2026-08-24)


### Documentation

* generate README.md indexes instead of index.md ([#179](https://github.com/westonplatter/ngv-trader/issues/179)) ([e781384](https://github.com/westonplatter/ngv-trader/commit/e7813840494c0f1763871ba788e18cfebbcf92fe))
* replace hand-curated index with generated index.md files ([#177](https://github.com/westonplatter/ngv-trader/issues/177)) ([52b2181](https://github.com/westonplatter/ngv-trader/commit/52b2181d6d411484d1c1f65b52a6b595ab86668b))


### Code Refactoring

* **docs:** unify doc tooling under docs_index.py and docs_check.py ([#196](https://github.com/westonplatter/ngv-trader/issues/196)) ([7842f5a](https://github.com/westonplatter/ngv-trader/commit/7842f5a1f6c038a138f5ff7fae2514a5582ca583))


### Miscellaneous Chores

* **deps-dev:** bump @types/react-dom from 19.2.3 to 19.2.4 in /frontend ([#180](https://github.com/westonplatter/ngv-trader/issues/180)) ([8cd07f2](https://github.com/westonplatter/ngv-trader/commit/8cd07f2082af73f218c64cc875fcb46ea39be3dc))
* **deps-dev:** bump @types/react-dom from 19.2.3 to 19.2.4 in /frontend ([#195](https://github.com/westonplatter/ngv-trader/issues/195)) ([68c979f](https://github.com/westonplatter/ngv-trader/commit/68c979fb2f99f1e3b0a106b2c7a32a91e941da60))
* **deps-dev:** bump eslint-plugin-react-hooks from 7.0.1 to 7.1.1 in /frontend ([#186](https://github.com/westonplatter/ngv-trader/issues/186)) ([a6bd083](https://github.com/westonplatter/ngv-trader/commit/a6bd083404bdd03118a8e8f8492b350133651ff5))
* **deps-dev:** bump typer from 0.27.0 to 0.27.1 ([#182](https://github.com/westonplatter/ngv-trader/issues/182)) ([1a0d3c2](https://github.com/westonplatter/ngv-trader/commit/1a0d3c28b4171576e43a6c70401153036b12efe8))
* **deps:** bump @ai-sdk/react from 3.0.118 to 4.0.55 in /frontend ([#183](https://github.com/westonplatter/ngv-trader/issues/183)) ([a0ddbec](https://github.com/westonplatter/ngv-trader/commit/a0ddbecc0939644f84771291f7011e88e82ab351))
* **deps:** bump ai from 7.0.41 to 7.0.52 in /frontend ([#189](https://github.com/westonplatter/ngv-trader/issues/189)) ([075739a](https://github.com/westonplatter/ngv-trader/commit/075739af0eade1287b8ef2ba1560d1431c62a23f))
* **deps:** bump alembic from 1.18.5 to 1.19.0 ([#185](https://github.com/westonplatter/ngv-trader/issues/185)) ([79fbd8c](https://github.com/westonplatter/ngv-trader/commit/79fbd8ca0932df145ce00c117ec6188661010c13))
* **deps:** bump fastapi from 0.140.13 to 0.141.1 ([#184](https://github.com/westonplatter/ngv-trader/issues/184)) ([a46d849](https://github.com/westonplatter/ngv-trader/commit/a46d84964a64b834d612aac88589fe1d62125205))
* **deps:** bump react-plotly.js from 2.6.0 to 4.1.0 ([#194](https://github.com/westonplatter/ngv-trader/issues/194)) ([bccaa66](https://github.com/westonplatter/ngv-trader/commit/bccaa66d1fa4a0a2bf411b966ec72c6ea8e4093a))
* **deps:** bump vite, typescript-eslint and react-refresh plugin ([#192](https://github.com/westonplatter/ngv-trader/issues/192)) ([eb89d6a](https://github.com/westonplatter/ngv-trader/commit/eb89d6ab449d969f6ba0de4ea85a91795a59e741))
* **deps:** upgrade pandera to &gt;=0.32.1 ([#193](https://github.com/westonplatter/ngv-trader/issues/193)) ([87d6805](https://github.com/westonplatter/ngv-trader/commit/87d6805f70378a8e45c7e832ea3a41455412e80e))

## [0.1.14](https://github.com/westonplatter/ngv-trader/compare/v0.1.13...v0.1.14) (2026-08-18)


### Features

* **ux:** add cost basis column to trade group open positions ([#174](https://github.com/westonplatter/ngv-trader/issues/174)) ([ce582fb](https://github.com/westonplatter/ngv-trader/commit/ce582fba151fd914563fd7be6319750b744f7793))
* **ux:** link trade groups, scope chips to open lots, weight greeks ([#172](https://github.com/westonplatter/ngv-trader/issues/172)) ([8266904](https://github.com/westonplatter/ngv-trader/commit/82669049fe24acf491c240bc822928f51842d90b))


### Documentation

* fix stale references found in scheduled doc review ([#156](https://github.com/westonplatter/ngv-trader/issues/156)) ([dfa0388](https://github.com/westonplatter/ngv-trader/commit/dfa038817e59d6b6c8db490c69571517a0d5c365))


### Miscellaneous Chores

* add ngv-frontend-grouped-upgrades skill ([#176](https://github.com/westonplatter/ngv-trader/issues/176)) ([a9065dd](https://github.com/westonplatter/ngv-trader/commit/a9065dd1780d485b6a67dfacf4fd788f472bb3da))
* **deps:** bump fastapi from 0.139.2 to 0.140.13 ([#166](https://github.com/westonplatter/ngv-trader/issues/166)) ([e632e7b](https://github.com/westonplatter/ngv-trader/commit/e632e7b4f7ad0df87ec108717a3c62b060930058))
* **deps:** bump langgraph from 1.2.9 to 1.2.10 ([#158](https://github.com/westonplatter/ngv-trader/issues/158)) ([e753798](https://github.com/westonplatter/ngv-trader/commit/e7537985620456f7aa2caa1393e2701ff3e60539))
* **deps:** group low-risk frontend package bumps ([#173](https://github.com/westonplatter/ngv-trader/issues/173)) ([25acba3](https://github.com/westonplatter/ngv-trader/commit/25acba3b1ef45e909499c62a4ba8153317538a00))
* **deps:** override vulnerable transitive deps ([#175](https://github.com/westonplatter/ngv-trader/issues/175)) ([fc515d7](https://github.com/westonplatter/ngv-trader/commit/fc515d73571fda5d0ad3eadb733b278c35bae2c9))

## [0.1.13](https://github.com/westonplatter/ngv-trader/compare/v0.1.12...v0.1.13) (2026-08-12)


### Features

* **strategies:** add IV column, totals row, and IBKR trade codes ([#154](https://github.com/westonplatter/ngv-trader/issues/154)) ([4402e28](https://github.com/westonplatter/ngv-trader/commit/4402e282e23f223503778ca593bb196db6ceca98))


### Documentation

* add flexquery_tokens router to AGENTS.md component list ([#153](https://github.com/westonplatter/ngv-trader/issues/153)) ([6b53454](https://github.com/westonplatter/ngv-trader/commit/6b53454b7085f5520b515df53784a5813e124e70))

## [0.1.12](https://github.com/westonplatter/ngv-trader/compare/v0.1.11...v0.1.12) (2026-08-08)


### Features

* **scripts:** block commits carrying real IBKR data ([#148](https://github.com/westonplatter/ngv-trader/issues/148)) ([8e3147c](https://github.com/westonplatter/ngv-trader/commit/8e3147c796aa5d6f7572776982dac660a390a3e1))
* **ux:** make strategy workspace panes horizontally resizable ([#151](https://github.com/westonplatter/ngv-trader/issues/151)) ([e394d34](https://github.com/westonplatter/ngv-trader/commit/e394d34da12d99286ad90b5a613cbf24f9f88b4a))
* **workers:** split flexquery sync into request and fetch phases ([#149](https://github.com/westonplatter/ngv-trader/issues/149)) ([fa613c9](https://github.com/westonplatter/ngv-trader/commit/fa613c94566db0e49ce1e609f96febd17242ac44))


### Documentation

* move ibkr sample-data guide into docs/, drop prompts/ ([#147](https://github.com/westonplatter/ngv-trader/issues/147)) ([1ce23e4](https://github.com/westonplatter/ngv-trader/commit/1ce23e4d8985a61ceaad25e62efa71e32601e2fc))
* **orders:** plan working-orders overlay on strategies ([#152](https://github.com/westonplatter/ngv-trader/issues/152)) ([337b81e](https://github.com/westonplatter/ngv-trader/commit/337b81ec8a3a542cfc4c61486743019fbc424d75))
* **plans:** plan tax-adjusted cost basis reporting ([#150](https://github.com/westonplatter/ngv-trader/issues/150)) ([073e054](https://github.com/westonplatter/ngv-trader/commit/073e05449141e21d7587b11fe774226a7664c9a2))


### Miscellaneous Chores

* **deps-dev:** bump vite, eslint, globals, and @vitejs/plugin-react in /frontend ([#144](https://github.com/westonplatter/ngv-trader/issues/144)) ([2a391f3](https://github.com/westonplatter/ngv-trader/commit/2a391f3dda0f677dac5585aa98b2615bb9500fe0))
* **scripts:** remove obsolete scripts and unreferenced screenshots ([#146](https://github.com/westonplatter/ngv-trader/issues/146)) ([88c6e3a](https://github.com/westonplatter/ngv-trader/commit/88c6e3a38817ac36cbf00ddb8c7f6fb8bea1c547))

## [0.1.11](https://github.com/westonplatter/ngv-trader/compare/v0.1.10...v0.1.11) (2026-08-08)


### Features

* **ux:** add focus mode to trade tagging page ([#143](https://github.com/westonplatter/ngv-trader/issues/143)) ([2921c3b](https://github.com/westonplatter/ngv-trader/commit/2921c3baeae01604c3483be0eafb81be1d031f09))


### Documentation

* cover real-time TWS overlay in getting-started guide ([#138](https://github.com/westonplatter/ngv-trader/issues/138)) ([6bcd9a4](https://github.com/westonplatter/ngv-trader/commit/6bcd9a48aef8910226e1be98c9bce67c198bd39f))


### Miscellaneous Chores

* **deps-dev:** bump @eslint/js from 9.39.4 to 10.0.1 in /frontend ([#124](https://github.com/westonplatter/ngv-trader/issues/124)) ([f84444c](https://github.com/westonplatter/ngv-trader/commit/f84444cea59091c8426e4c28a102132a6d365f60))
* **deps-dev:** bump typescript-eslint from 8.57.1 to 8.65.0 in /frontend ([#126](https://github.com/westonplatter/ngv-trader/issues/126)) ([5163aea](https://github.com/westonplatter/ngv-trader/commit/5163aea571278dd057839d3847bd1ddb6aa680dc))
* **deps:** bump ai from 6.0.116 to 7.0.37 in /frontend ([#117](https://github.com/westonplatter/ngv-trader/issues/117)) ([3b24c00](https://github.com/westonplatter/ngv-trader/commit/3b24c009f333685b944dc1df30a6728dc77e3629))
* **deps:** bump cryptography from 49.0.0 to 50.0.0 ([#136](https://github.com/westonplatter/ngv-trader/issues/136)) ([fa3bc2a](https://github.com/westonplatter/ngv-trader/commit/fa3bc2acf71a59dcf92fb2180562c5f061d038f4))
* **deps:** bump idna from 3.11 to 3.15 ([#133](https://github.com/westonplatter/ngv-trader/issues/133)) ([0ba3b33](https://github.com/westonplatter/ngv-trader/commit/0ba3b33209931477db185f99a38f22b47d30cdfe))
* **deps:** bump langsmith from 0.7.5 to 0.8.18 ([#134](https://github.com/westonplatter/ngv-trader/issues/134)) ([7c322f6](https://github.com/westonplatter/ngv-trader/commit/7c322f6db928f86a0af1eb66203c3761cd01d52b))
* **deps:** bump mako from 1.3.10 to 1.3.12 ([#141](https://github.com/westonplatter/ngv-trader/issues/141)) ([9d2b141](https://github.com/westonplatter/ngv-trader/commit/9d2b14175b29a450ec72321c57ac94d4299bf0a3))
* **deps:** bump pygments from 2.19.2 to 2.20.0 ([#140](https://github.com/westonplatter/ngv-trader/issues/140)) ([d7e0fc2](https://github.com/westonplatter/ngv-trader/commit/d7e0fc2727163057f6b12af506590bc871db9e86))
* **deps:** bump requests from 2.32.5 to 2.33.0 ([#142](https://github.com/westonplatter/ngv-trader/issues/142)) ([bdac2b9](https://github.com/westonplatter/ngv-trader/commit/bdac2b93487934cab2161e28e1e4394d273ef710))
* **deps:** bump starlette from 0.52.1 to 1.3.1 ([#137](https://github.com/westonplatter/ngv-trader/issues/137)) ([2f32cb0](https://github.com/westonplatter/ngv-trader/commit/2f32cb05e7ecf7a2d767ae22c99aba82d62b3375))
* **deps:** bump urllib3 from 2.6.3 to 2.7.0 ([#135](https://github.com/westonplatter/ngv-trader/issues/135)) ([17fa0ea](https://github.com/westonplatter/ngv-trader/commit/17fa0ea7b49812871178b980841a1c335eb988c1))

## [0.1.10](https://github.com/westonplatter/ngv-trader/compare/v0.1.9...v0.1.10) (2026-08-08)


### Features

* **secrets:** store flexquery tokens encrypted in postgres ([#130](https://github.com/westonplatter/ngv-trader/issues/130)) ([49d3a01](https://github.com/westonplatter/ngv-trader/commit/49d3a01ae9de1630c24f0ac12f6887203a144922))
* **workers:** scope flexquery syncs to one token and scale retry backoff ([#132](https://github.com/westonplatter/ngv-trader/issues/132)) ([491cbeb](https://github.com/westonplatter/ngv-trader/commit/491cbeb51d276c9df0807831ad38e37d836d44e5))


### Miscellaneous Chores

* **deps-dev:** bump @tailwindcss/vite from 4.2.1 to 4.3.3 in /frontend ([#115](https://github.com/westonplatter/ngv-trader/issues/115)) ([de606c5](https://github.com/westonplatter/ngv-trader/commit/de606c569f60abbffb5cbd245157d3a54beb7490))
* **deps:** bump psycopg2-binary from 2.9.11 to 2.9.12 ([#112](https://github.com/westonplatter/ngv-trader/issues/112)) ([180c7c1](https://github.com/westonplatter/ngv-trader/commit/180c7c1feb10a10db74311de6b600f0c027cc079))
* **deps:** bump react-dom from 19.2.4 to 19.2.8 in /frontend ([#120](https://github.com/westonplatter/ngv-trader/issues/120)) ([5d43340](https://github.com/westonplatter/ngv-trader/commit/5d433407c5cfbb4fffe99a4c7844870273ae6533))
* **deps:** bump react-router-dom from 7.13.1 to 7.18.1 in /frontend ([#116](https://github.com/westonplatter/ngv-trader/issues/116)) ([7a06b39](https://github.com/westonplatter/ngv-trader/commit/7a06b3984b9caf5dfcad0dac1a960294b79fe63c))
* **deps:** bump sqlalchemy from 2.0.46 to 2.0.51 ([#111](https://github.com/westonplatter/ngv-trader/issues/111)) ([77c8f72](https://github.com/westonplatter/ngv-trader/commit/77c8f7250165c084d4a248dbf0349560248069eb))


### Continuous Integration

* **deps:** bump actions/checkout from 4.4.0 to 7.0.1 ([#107](https://github.com/westonplatter/ngv-trader/issues/107)) ([2b27146](https://github.com/westonplatter/ngv-trader/commit/2b27146af765604e43b8cfc94bf87420e1f204d0))
* **deps:** bump astral-sh/setup-uv from 5.4.2 to 9.0.0 ([#108](https://github.com/westonplatter/ngv-trader/issues/108)) ([4289b97](https://github.com/westonplatter/ngv-trader/commit/4289b97047ade8652562f248ecb8feb370f8d74a))
* **deps:** bump googleapis/release-please-action from 4.4.1 to 5.0.0 ([#106](https://github.com/westonplatter/ngv-trader/issues/106)) ([90c4581](https://github.com/westonplatter/ngv-trader/commit/90c4581468a3505cd6aba55011d2d9d0e7234c57))

## [0.1.9](https://github.com/westonplatter/ngv-trader/compare/v0.1.8...v0.1.9) (2026-08-08)


### Features

* rename Tagging to Strategies, add pytest suite and CI ([#128](https://github.com/westonplatter/ngv-trader/issues/128)) ([dbf5484](https://github.com/westonplatter/ngv-trader/commit/dbf54841345d8dd8c5f7474766efab2aaa793504))


### Documentation

* clarify worker task defaults and simplify plan reference ([#102](https://github.com/westonplatter/ngv-trader/issues/102)) ([96b6753](https://github.com/westonplatter/ngv-trader/commit/96b67534b90ec338a39cf1a8428c28da6644d6dd))
* fix stale spec banner, index wording, and small omissions ([#104](https://github.com/westonplatter/ngv-trader/issues/104)) ([3390ad4](https://github.com/westonplatter/ngv-trader/commit/3390ad420db2b3366021179449de44603709b714))
* simplify readme ([61edff6](https://github.com/westonplatter/ngv-trader/commit/61edff6e735296c289e63a0a54c8c4df07531402))


### Miscellaneous Chores

* **ci:** add dependabot for uv, bun, and github-actions ([#105](https://github.com/westonplatter/ngv-trader/issues/105)) ([800bf48](https://github.com/westonplatter/ngv-trader/commit/800bf488405ee3d8c3108a25bfb9ae8dade77e52))
* **deps-dev:** bump ruff from 0.15.2 to 0.16.0 ([#123](https://github.com/westonplatter/ngv-trader/issues/123)) ([472e223](https://github.com/westonplatter/ngv-trader/commit/472e223d3db8fda2706ed52452340a71b71bacd9))
* **deps-dev:** bump typer from 0.24.1 to 0.27.0 ([#114](https://github.com/westonplatter/ngv-trader/issues/114)) ([d6e8ea6](https://github.com/westonplatter/ngv-trader/commit/d6e8ea67f2b5cfdc61b639020cb05223784a8427))
* **deps:** bump alembic from 1.18.4 to 1.18.5 ([#125](https://github.com/westonplatter/ngv-trader/issues/125)) ([d746fb3](https://github.com/westonplatter/ngv-trader/commit/d746fb3b2ede3c5d92bd999c1d13b317e32a63c6))
* **deps:** bump fastapi from 0.135.1 to 0.139.2 ([#110](https://github.com/westonplatter/ngv-trader/issues/110)) ([8587c7f](https://github.com/westonplatter/ngv-trader/commit/8587c7f6be57b81ea6e238edc013808d02f71581))
* **deps:** bump langgraph from 1.0.9 to 1.2.9 ([#127](https://github.com/westonplatter/ngv-trader/issues/127)) ([a56035f](https://github.com/westonplatter/ngv-trader/commit/a56035f16fee40433b28871b26e9bc898d500f62))
* **deps:** bump python-dotenv from 1.2.1 to 1.2.2 ([#118](https://github.com/westonplatter/ngv-trader/issues/118)) ([04d53c2](https://github.com/westonplatter/ngv-trader/commit/04d53c2d7ff51e49f4b651906324de9d5ae4a584))
* **deps:** update uvicorn[standard] requirement from &gt;=0.34 to &gt;=0.51.0 ([#121](https://github.com/westonplatter/ngv-trader/issues/121)) ([93b0176](https://github.com/westonplatter/ngv-trader/commit/93b0176c11edcfe11cb54ce9c1653b8167b8bb9e))


### Continuous Integration

* pin github actions to commit shas and harden workflows ([#129](https://github.com/westonplatter/ngv-trader/issues/129)) ([6119bde](https://github.com/westonplatter/ngv-trader/commit/6119bdecbd9bb68efee0ffbb2c71235a703f72c3))

## [0.1.8](https://github.com/westonplatter/ngv-trader/compare/v0.1.7...v0.1.8) (2026-08-01)


### Features

* **trades:** bring unsettled TWS fills to display parity with settled rows ([#100](https://github.com/westonplatter/ngv-trader/issues/100)) ([caf92af](https://github.com/westonplatter/ngv-trader/commit/caf92af21cc293e1119c50d95c98c95cdd660cb9))


### Bug Fixes

* **trades:** purge redundant live BAG summaries once their combo settles ([#98](https://github.com/westonplatter/ngv-trader/issues/98)) ([1dc5f6c](https://github.com/westonplatter/ngv-trader/commit/1dc5f6c36cf8f50cbfd883fed60f32085e357f6a))


### Miscellaneous Chores

* **ci:** use simple vX.Y.Z release tags ([#101](https://github.com/westonplatter/ngv-trader/issues/101)) ([cf3c3d5](https://github.com/westonplatter/ngv-trader/commit/cf3c3d54917ed5ac8365e3e9e4374675defde22a))

## [0.1.7](https://github.com/westonplatter/ngv-trader/compare/ngv-trader-v0.1.6...ngv-trader-v0.1.7) (2026-08-01)


### Features

* **positions:** add real-time option metrics overlay ([#83](https://github.com/westonplatter/ngv-trader/issues/83)) ([3d40cc8](https://github.com/westonplatter/ngv-trader/commit/3d40cc8c1f19f6d0ba4fd5252ccec1063a6cfd3a))
* **tagging:** add YAML management spec to trade groups ([#87](https://github.com/westonplatter/ngv-trader/issues/87)) ([1c37960](https://github.com/westonplatter/ngv-trader/commit/1c3796050df27cc1bc5641c2dcbe48f0b829daa9))
* **tagging:** apply privacy mode to trade tagging view ([#78](https://github.com/westonplatter/ngv-trader/issues/78)) ([f60e802](https://github.com/westonplatter/ngv-trader/commit/f60e80241eab1f741cafd3657279538c7208141c))
* Trade booking refinements: reconcile orphaned fills, tagging/trades UI, jobs params ([#93](https://github.com/westonplatter/ngv-trader/issues/93)) ([60849bf](https://github.com/westonplatter/ngv-trader/commit/60849bf903596182a9ab1efab5539d97d159f87b))
* trade-booking improvements for unsettled fills and tagging ([#94](https://github.com/westonplatter/ngv-trader/issues/94)) ([803ae9a](https://github.com/westonplatter/ngv-trader/commit/803ae9ad0c5becebfbd245a650b18a313a8ee89e))


### Bug Fixes

* **intraday:** widen the TWS fills window to a rolling two-day lookback ([#95](https://github.com/westonplatter/ngv-trader/issues/95)) ([c160918](https://github.com/westonplatter/ngv-trader/commit/c160918df75e149c42821ba1559634903432a8cc))


### Documentation

* condense the unsettled-TWS contract-parity plan ([#96](https://github.com/westonplatter/ngv-trader/issues/96)) ([77c1b83](https://github.com/westonplatter/ngv-trader/commit/77c1b8372bbf5417dc02ce16fbf77a8d9902a64e))
* fix stale details found in doc review pass ([#82](https://github.com/westonplatter/ngv-trader/issues/82)) ([8f760cb](https://github.com/westonplatter/ngv-trader/commit/8f760cb5e1a437a578401d0287b7ae8fd6f70930))
* fix stale worker handler table; sync frontend lockfile ([#88](https://github.com/westonplatter/ngv-trader/issues/88)) ([215083a](https://github.com/westonplatter/ngv-trader/commit/215083ab487c4526a7957ac10b827ad045ef8db8))
* routine doc review — realized-PnL spec banner update ([#92](https://github.com/westonplatter/ngv-trader/issues/92)) ([e38893d](https://github.com/westonplatter/ngv-trader/commit/e38893d1589aee6b9328bed73e43d83cb4b50fe5))


### Miscellaneous Chores

* default Taskfile ENV to prod; doc review fixes ([#80](https://github.com/westonplatter/ngv-trader/issues/80)) ([99d39cc](https://github.com/westonplatter/ngv-trader/commit/99d39cc14c2cf7b4c45b7882e7eb5304dc032969))

## [0.1.6](https://github.com/westonplatter/ngv-trader/compare/ngv-trader-v0.1.5...ngv-trader-v0.1.6) (2026-07-05)


### Features

* **semantic:** open-positions grain, premium & unrealized metrics, fuzzy trade-group find ([#74](https://github.com/westonplatter/ngv-trader/issues/74)) ([60970ee](https://github.com/westonplatter/ngv-trader/commit/60970ee2a95dfaebfef6f1acc6194e5713b12144))
* **ux:** hide dollar amounts and show relative returns in privacy mode ([#72](https://github.com/westonplatter/ngv-trader/issues/72)) ([47cc0b0](https://github.com/westonplatter/ngv-trader/commit/47cc0b01556b0a424b8a0807f03d84d54b0e2817))


### Documentation

* cross-check docs against codebase, fix stale/missing content ([#71](https://github.com/westonplatter/ngv-trader/issues/71)) ([c44bce8](https://github.com/westonplatter/ngv-trader/commit/c44bce81dbdc2c65df09a55b94cc0d703d2ea7f9))


### Continuous Integration

* regenerate uv.lock on release PR to keep self-version in sync ([#77](https://github.com/westonplatter/ngv-trader/issues/77)) ([5967b63](https://github.com/westonplatter/ngv-trader/commit/5967b6326b82738c3fb26f401539f450248ab693))

## [0.1.5](https://github.com/westonplatter/ngv-trader/compare/ngv-trader-v0.1.4...ngv-trader-v0.1.5) (2026-07-03)


### Features

* **positions:** default table sort to Symbol ascending ([#67](https://github.com/westonplatter/ngv-trader/issues/67)) ([8df5a77](https://github.com/westonplatter/ngv-trader/commit/8df5a77ec5e4660101df524613e03019027b3fa4))


### Bug Fixes

* **metrics:** boot the OSI semantic MCP server + source its DB URL from 1Password ([#69](https://github.com/westonplatter/ngv-trader/issues/69)) ([7d65aee](https://github.com/westonplatter/ngv-trader/commit/7d65aee57dfcb8481b74b08808f106c5e06b7421))


### Documentation

* fix stale claims and gaps found in scheduled doc review ([#66](https://github.com/westonplatter/ngv-trader/issues/66)) ([01fde62](https://github.com/westonplatter/ngv-trader/commit/01fde6284ebd1f954b76abb4bbe8d51b6e5458aa))

## [0.1.4](https://github.com/westonplatter/ngv-trader/compare/ngv-trader-v0.1.3...ngv-trader-v0.1.4) (2026-07-03)


### Features

* **intraday:** live TWS overlay for current-state P&L on FlexQuery positions ([#52](https://github.com/westonplatter/ngv-trader/issues/52)) ([d128cbd](https://github.com/westonplatter/ngv-trader/commit/d128cbd09c8de8b62e1126aca5c9b2d111953876))
* **positions:** associate real-time TWS positions with a trade group (execution-level) ([#53](https://github.com/westonplatter/ngv-trader/issues/53)) ([682d613](https://github.com/westonplatter/ngv-trader/commit/682d613c57f00580877db8fd553e75aa074b4435))
* **positions:** refine columns and add Trade Group links ([#49](https://github.com/westonplatter/ngv-trader/issues/49)) ([000a975](https://github.com/westonplatter/ngv-trader/commit/000a9751cc0f93dbb2073df9b217f882be11c248))
* **trade-groups:** per-account P&L, spread-aware capital, correct live marks ([#62](https://github.com/westonplatter/ngv-trader/issues/62)) ([fb9c2f4](https://github.com/westonplatter/ngv-trader/commit/fb9c2f47a34ab13472c207212ff0fcd5aa57aaf0))
* **tradebot:** OSI semantic layer + trade-group PnL for analyst queries ([#60](https://github.com/westonplatter/ngv-trader/issues/60)) ([6cca0b8](https://github.com/westonplatter/ngv-trader/commit/6cca0b80989cf96446a490c869f4ac924f9994d9))
* **trades:** add "Sync Since Last Trade" button with dynamic date range ([#33](https://github.com/westonplatter/ngv-trader/issues/33)) ([59b3e16](https://github.com/westonplatter/ngv-trader/commit/59b3e166cb62594c1fd1cca0a150e909bff2c5a2))
* **trades:** preemptively tag unsettled TWS fills, transition to settled on FlexQuery ([#55](https://github.com/westonplatter/ngv-trader/issues/55)) ([a9fd4f8](https://github.com/westonplatter/ngv-trader/commit/a9fd4f85fc891a7a3e7bda83a1bb46c881de23e8))
* **trades:** weekly-review refinements ([#44](https://github.com/westonplatter/ngv-trader/issues/44)) ([e03cf65](https://github.com/westonplatter/ngv-trader/commit/e03cf659a4017d5fd1954735e30202aae6347d01))
* **ui:** add status filter to Trade Groups list ([#50](https://github.com/westonplatter/ngv-trader/issues/50)) ([0d4dce4](https://github.com/westonplatter/ngv-trader/commit/0d4dce40c5628881bf168af791d6e346921601d7))
* **ui:** demo-data mode with a fetch interceptor for backend-free UI ([#51](https://github.com/westonplatter/ngv-trader/issues/51)) ([92aab3b](https://github.com/westonplatter/ngv-trader/commit/92aab3bc15ca6a93e3f5f4891be9a70cf3d2f82c))
* **ui:** filter untagged trades ([c53b86f](https://github.com/westonplatter/ngv-trader/commit/c53b86f694f0422c265baca4698f31432adbd148))
* **ux:** finance number formatting, searchable position tagging, nav lights ([#57](https://github.com/westonplatter/ngv-trader/issues/57)) ([30eab06](https://github.com/westonplatter/ngv-trader/commit/30eab061aae0a84bbec717f16ad7d39feabd6469))
* **ux:** make trade tagging better ([#32](https://github.com/westonplatter/ngv-trader/issues/32)) ([bd48108](https://github.com/westonplatter/ngv-trader/commit/bd48108aecd8842fa3d5362e6cca6242707ddda4))


### Bug Fixes

* **ui:** move Trade Groups + New button to the right above status ([#45](https://github.com/westonplatter/ngv-trader/issues/45)) ([cfea700](https://github.com/westonplatter/ngv-trader/commit/cfea700f12538470abfdab45247eaa25c594f327))
* **ui:** place Trade Groups + New button above list status badges ([#46](https://github.com/westonplatter/ngv-trader/issues/46)) ([bb5f8ba](https://github.com/westonplatter/ngv-trader/commit/bb5f8ba695f8bd7cd2de87bd8dc03f490de0f984))


### Documentation

* add activated-products security master spec ([#48](https://github.com/westonplatter/ngv-trader/issues/48)) ([4ae96e5](https://github.com/westonplatter/ngv-trader/commit/4ae96e55232126323b5b1007d0005f2904a63432))
* add doc_check.py and streamline doc-review process ([#64](https://github.com/westonplatter/ngv-trader/issues/64)) ([66b1508](https://github.com/westonplatter/ngv-trader/commit/66b1508c239de7361864889194c8254ea980b5c9))
* add screenshots to README ([#61](https://github.com/westonplatter/ngv-trader/issues/61)) ([a496528](https://github.com/westonplatter/ngv-trader/commit/a49652880fe50ae9c0e4571f2666a747126353c8))
* Add trades and positions to SSE event streaming ([#36](https://github.com/westonplatter/ngv-trader/issues/36)) ([e1a7b98](https://github.com/westonplatter/ngv-trader/commit/e1a7b9800a0285f1072cf5ce893cbbea5cbc899e))
* cross-check docs against codebase + UV cooldown policy ([#35](https://github.com/westonplatter/ngv-trader/issues/35)) ([f25ea76](https://github.com/westonplatter/ngv-trader/commit/f25ea761395b285916ed27568039a24278629a71))
* cross-check docs against codebase, fix stale/missing content ([#63](https://github.com/westonplatter/ngv-trader/issues/63)) ([83b30ee](https://github.com/westonplatter/ngv-trader/commit/83b30eea2eb0f5c858021dd977839804f4337897))
* document Conventional Commit PR title requirement ([#47](https://github.com/westonplatter/ngv-trader/issues/47)) ([bd2a575](https://github.com/westonplatter/ngv-trader/commit/bd2a5759b48bb2b1b2d168e106eb1e52848d2958))
* fix broken links, missing pages, and op run guidance ([#34](https://github.com/westonplatter/ngv-trader/issues/34)) ([8e7afba](https://github.com/westonplatter/ngv-trader/commit/8e7afba1f8c940a0ea1114f32b0d980a1f55dd6f))
* reconcile docs with current codebase, prune shipped specs ([#30](https://github.com/westonplatter/ngv-trader/issues/30)) ([bd78938](https://github.com/westonplatter/ngv-trader/commit/bd7893827ef3e5640d9687169d1102687142484f))
* Update documentation with corrected line numbers and scope ([#37](https://github.com/westonplatter/ngv-trader/issues/37)) ([1ec1326](https://github.com/westonplatter/ngv-trader/commit/1ec1326e0cc1139a583259dcfbdacde117bf905f))


### Miscellaneous Chores

* add SessionStart hook to install deps for Claude Code on the web ([#39](https://github.com/westonplatter/ngv-trader/issues/39)) ([1055d34](https://github.com/westonplatter/ngv-trader/commit/1055d34979c75f1991060803105413186a1f42f4))
* **db:** merge alembic heads (intraday overlay + activated products) ([2324f20](https://github.com/westonplatter/ngv-trader/commit/2324f20e1579fc3344e980304ca3e3fc280682cd))

## [0.1.3](https://github.com/westonplatter/ngv-trader/compare/ngv-trader-v0.1.2...ngv-trader-v0.1.3) (2026-06-06)


### Features

* setup flex query fetch process ([#28](https://github.com/westonplatter/ngv-trader/issues/28)) ([6f3e1ec](https://github.com/westonplatter/ngv-trader/commit/6f3e1ec6a27a957b95ba0bb10868290b58ddfc99))
* switch to FlexQuery for position and trade data ([#26](https://github.com/westonplatter/ngv-trader/issues/26)) ([54b8dc7](https://github.com/westonplatter/ngv-trader/commit/54b8dc78d3dda4a80d490d3e7de007bf83847045))
* **trades:** arrow-key tagging navigation + 30d sync button ([#29](https://github.com/westonplatter/ngv-trader/issues/29)) ([1089d76](https://github.com/westonplatter/ngv-trader/commit/1089d760c0e4c3f9997ee97630410a9cc8eabb8d))

## [0.1.2](https://github.com/westonplatter/ngv-trader/compare/ngv-trader-v0.1.1...ngv-trader-v0.1.2) (2026-04-29)


### Features

* Add trade-tagging schema, APIs, and migration ([#8](https://github.com/westonplatter/ngv-trader/issues/8)) ([4cb33d8](https://github.com/westonplatter/ngv-trader/commit/4cb33d85a55019e252e8ae8c1b4a694d7d336085))
* bring in src/data folder ([#22](https://github.com/westonplatter/ngv-trader/issues/22)) ([f8b8e3a](https://github.com/westonplatter/ngv-trader/commit/f8b8e3a1c8d4807e564cf8970f6929eae46e238f))
* **data:** fetch fut + fops data for CL and ES ([#11](https://github.com/westonplatter/ngv-trader/issues/11)) ([5df7f94](https://github.com/westonplatter/ngv-trader/commit/5df7f946a398c32d53fa0dbbf4593e553a199daa))
* finish data sec ([#10](https://github.com/westonplatter/ngv-trader/issues/10)) ([8a84f46](https://github.com/westonplatter/ngv-trader/commit/8a84f4650c720efa1d0c82986dab955f4e5191ea))
* **frontend:** migrate from node/npm to bun ([#19](https://github.com/westonplatter/ngv-trader/issues/19)) ([#20](https://github.com/westonplatter/ngv-trader/issues/20)) ([4a0e09a](https://github.com/westonplatter/ngv-trader/commit/4a0e09a3d35dc24888e6d6aeb7c05b68f2e618a5))
* **orders:** bring back syncing orders ([#1](https://github.com/westonplatter/ngv-trader/issues/1)) ([738cfec](https://github.com/westonplatter/ngv-trader/commit/738cfec1f63850fdf0aa7fc98a9572f49323418e))
* **privacy:** add user preferences API and privacy mode ([#3](https://github.com/westonplatter/ngv-trader/issues/3)) ([fdec878](https://github.com/westonplatter/ngv-trader/commit/fdec878e182c694cdde4b9028d9649271a7dd470))
* **structures:** basic Future Option structures pricer ([#17](https://github.com/westonplatter/ngv-trader/issues/17)) ([4ee1699](https://github.com/westonplatter/ngv-trader/commit/4ee1699e7ffd4710666cc88a13df2b8ed6cac2ba))
* **structures:** save a structure ([#21](https://github.com/westonplatter/ngv-trader/issues/21)) ([170bb54](https://github.com/westonplatter/ngv-trader/commit/170bb54e9a21d9daa199a028f924193da1eb1061))
* **sync:** trades + trade executions ([#2](https://github.com/westonplatter/ngv-trader/issues/2)) ([bdc4cf3](https://github.com/westonplatter/ngv-trader/commit/bdc4cf35d7db708c80250511b1027b3cfec457cd))
* **ux:** use SSE from FastAPI -&gt; UI ([#15](https://github.com/westonplatter/ngv-trader/issues/15)) ([2c272ef](https://github.com/westonplatter/ngv-trader/commit/2c272efd1e98675e7978aa7da2ad8136c8c98213))


### Bug Fixes

* **frontend:** use bunx --bun for tsc in build script ([0fd873b](https://github.com/westonplatter/ngv-trader/commit/0fd873b93b9725facbf9c64966248465e70e3fce))
* **tagging:** allow trade groups to live across multiple accounts ([#12](https://github.com/westonplatter/ngv-trader/issues/12)) ([bf257cb](https://github.com/westonplatter/ngv-trader/commit/bf257cb42527ca1d219058ddb161c4fcf2370549))


### Documentation

* add a getting started guide and environment validation ([#6](https://github.com/westonplatter/ngv-trader/issues/6)) ([4e3b256](https://github.com/westonplatter/ngv-trader/commit/4e3b25645b0a150b6a04eaabe5ee7a04a0ca02bb))


### Miscellaneous Chores

* change license terms and rename to ngv-trader ([46e7df1](https://github.com/westonplatter/ngv-trader/commit/46e7df1b0ff7d321f547bc0158b23d6387aadbc2))
* change license terms and rename to ngv-trader ([242d34a](https://github.com/westonplatter/ngv-trader/commit/242d34a829514c1352ea200cc6e5c044f6342fb3))
* **main:** release ngtrader-pro 0.1.1 ([#4](https://github.com/westonplatter/ngv-trader/issues/4)) ([c910ec2](https://github.com/westonplatter/ngv-trader/commit/c910ec2b2a47f1eafe4c2dcc5462df7f8718bc44))

## [0.1.1](https://github.com/westonplatter/ngv-trader/compare/ngv-trader-v0.1.0...ngv-trader-v0.1.1) (2026-03-01)

### Features

- **orders:** bring back syncing orders ([#1](https://github.com/westonplatter/ngv-trader/issues/1)) ([738cfec](https://github.com/westonplatter/ngv-trader/commit/738cfec1f63850fdf0aa7fc98a9572f49323418e))
- **privacy:** add user preferences API and privacy mode ([#3](https://github.com/westonplatter/ngv-trader/issues/3)) ([fdec878](https://github.com/westonplatter/ngv-trader/commit/fdec878e182c694cdde4b9028d9649271a7dd470))
- **sync:** trades + trade executions ([#2](https://github.com/westonplatter/ngv-trader/issues/2)) ([bdc4cf3](https://github.com/westonplatter/ngv-trader/commit/bdc4cf35d7db708c80250511b1027b3cfec457cd))

### Documentation

- add a getting started guide and environment validation ([#6](https://github.com/westonplatter/ngv-trader/issues/6)) ([4e3b256](https://github.com/westonplatter/ngv-trader/commit/4e3b25645b0a150b6a04eaabe5ee7a04a0ca02bb))
