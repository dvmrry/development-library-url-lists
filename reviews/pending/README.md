# Pending package-endpoint review

357 candidates. Suggestions only; no command below has been executed.

Confidence describes package evidence, not whether a whole-host block is appropriate. Check the evidence, public availability, and shared-host impact before promoting. Observed repository paths are scope clues, not automatically approved path rules.

## Ecosystem coverage

| Ecosystem | Pending |
| --- | ---: |
| containers | 14 |
| cpp | 12 |
| dart | 2 |
| dotnet | 5 |
| erlang | 2 |
| go | 2 |
| javascript | 13 |
| julia | 4 |
| jvm | 77 |
| linux_mirrors | 72 |
| linux_packages | 7 |
| multi_ecosystem | 32 |
| php | 7 |
| python | 26 |
| r | 87 |
| ruby | 2 |
| rust | 3 |
| swift | 4 |

## Suggested next batch

Up to 20 targets, balanced across ecosystems; within each ecosystem, confidence and distinct-owner reach set the order. Multi-category targets appear once.

### artifacthub.io

- Ecosystems: containers; evidence confidence: medium.
- Review: new-target; flags: none.
- Code reach: 0 owners / 0 repositories / 0 content hashes.
- Observed repository targets: `artifacthub.io`
- [Evidence 1](<https://packages.ecosyste.ms/api/v1/registries?page=1&per_page=100>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py artifacthub.io --category containers --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py artifacthub.io --reason 'REPLACE with rejection rationale'
```

### conan.io

- Ecosystems: cpp; evidence confidence: medium.
- Review: new-target; flags: none.
- Code reach: 0 owners / 0 repositories / 0 content hashes.
- Observed repository targets: `conan.io/center`
- [Evidence 1](<https://packages.ecosyste.ms/api/v1/registries?page=2&per_page=100>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py conan.io --category cpp --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py conan.io --reason 'REPLACE with rejection rationale'
```

### dart-pub.mirrors.sjtug.sjtu.edu.cn

- Ecosystems: dart; evidence confidence: low.
- Review: new-target; flags: evidence-needs-revalidation, non-configuration-evidence-only.
- Code reach: 1 owners / 1 repositories / 1 content hashes.
- Observed repository targets: unavailable in older evidence; inspect the configuration before choosing host/path scope.
- [Evidence 1](<https://github.com/yuchuangu85/Develop-Source/blob/0868142a7b4994194e4980c4620ae6ee628a3bfb/Cross-Platform/Flutter/README.md>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py dart-pub.mirrors.sjtug.sjtu.edu.cn --category dart --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py dart-pub.mirrors.sjtug.sjtu.edu.cn --reason 'REPLACE with rejection rationale'
```

### ci.appveyor.com

- Ecosystems: dotnet; evidence confidence: low.
- Review: new-target; flags: evidence-needs-revalidation.
- Code reach: 3 owners / 5 repositories / 5 content hashes.
- Observed repository targets: unavailable in older evidence; inspect the configuration before choosing host/path scope.
- [Evidence 1](<https://github.com/CosmosOS/Cosmos/blob/764ceb0d5697024f35fe4ae9cae9f2f0d3662610/Build/Targets/RestoreSources.props>)
- [Evidence 2](<https://github.com/CosmosOS/IL2CPU/blob/a48ad6552b136c6290b1e6c88ad157070b0ce9da/build/Targets/RestoreSources.props>)
- [Evidence 3](<https://github.com/CosmosOS/XSharp/blob/a7dd07032aa75740be0163ba0b7f5d8456413fc4/build/Targets/RestoreSources.props>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py ci.appveyor.com --category dotnet --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py ci.appveyor.com --reason 'REPLACE with rejection rationale'
```

### hexpm.upyun.com

- Ecosystems: erlang; evidence confidence: low.
- Review: new-target; flags: evidence-needs-revalidation.
- Code reach: 9 owners / 10 repositories / 10 content hashes.
- Observed repository targets: unavailable in older evidence; inspect the configuration before choosing host/path scope.
- [Evidence 1](<https://github.com/DogLooksGood/dotfiles/blob/1ffc24b68cc5d82446bcebfda59861061ddae7cc/manjaro-dots/.zshrc>)
- [Evidence 2](<https://github.com/EdmondFrank/gitgud/blob/6b51e00001aed397fe0eebb7ace96597ffb14c8e/Dockerfile>)
- [Evidence 3](<https://github.com/damon-kwok/oh-my-env/blob/ad763ed14832948dcaae91b0218bfc3596d90fdb/packages/lang/elixir>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py hexpm.upyun.com --category erlang --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py hexpm.upyun.com --reason 'REPLACE with rejection rationale'
```

### athens.azurefd.net

- Ecosystems: go; evidence confidence: low.
- Review: new-target; flags: evidence-needs-revalidation, non-configuration-evidence-only.
- Code reach: 1 owners / 1 repositories / 1 content hashes.
- Observed repository targets: unavailable in older evidence; inspect the configuration before choosing host/path scope.
- [Evidence 1](<https://github.com/IBAX-io/go-ibax/blob/66f135846a10d1a1edddbceff517b9c937639576/README.md>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py athens.azurefd.net --category go --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py athens.azurefd.net --reason 'REPLACE with rejection rationale'
```

### bower.io

- Ecosystems: javascript; evidence confidence: medium.
- Review: new-target; flags: none.
- Code reach: 0 owners / 0 repositories / 0 content hashes.
- Observed repository targets: `bower.io`
- [Evidence 1](<https://packages.ecosyste.ms/api/v1/registries?page=1&per_page=100>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py bower.io --category javascript --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py bower.io --reason 'REPLACE with rejection rationale'
```

### mirrors.tuna.tsinghua.edu.cn

- Ecosystems: julia, multi_ecosystem, r; evidence confidence: high.
- Review: additional-categories; flags: evidence-needs-revalidation.
- Code reach: 1 owners / 1 repositories / 1 content hashes.
- Already approved for: dart, haskell, linux_mirrors, python.
- Existing coverage: mirrors.tuna.tsinghua.edu.cn. A suffix-covered host gets an exact category entry; the suffix is not widened.
- Observed repository targets: `mirrors.tuna.tsinghua.edu.cn`, `mirrors.tuna.tsinghua.edu.cn/CRAN`, `mirrors.tuna.tsinghua.edu.cn/julia`
- [Evidence 1](<https://cran.r-project.org/CRAN_mirrors.csv>)
- [Evidence 2](<https://mirrors.cernet.edu.cn/api/scoring>)
- [Evidence 3](<https://github.com/kostya/LangArena/blob/644f21748789036a9b8fd11322396fffa8b86d93/docker/julia>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py mirrors.tuna.tsinghua.edu.cn --category julia --category multi_ecosystem --category r --extend --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py mirrors.tuna.tsinghua.edu.cn --reason 'REPLACE with rejection rationale'
```

### maven.vaadin.com

- Ecosystems: jvm; evidence confidence: medium.
- Review: new-target; flags: evidence-needs-revalidation.
- Code reach: 2 owners / 2 repositories / 2 content hashes.
- Observed repository targets: `maven.vaadin.com/vaadin-addons`
- [Evidence 1](<https://packages.ecosyste.ms/api/v1/registries?page=2&per_page=100>)
- [Evidence 2](<https://github.com/appreciated/vaadin-app-layout/blob/c9d2a70eef045f07e7a06f207fe406da70ace5f2/pom.xml>)
- [Evidence 3](<https://github.com/tzolov/playground-flight-booking/blob/08ceb07f7663c45a2ce51db03d5cdabd364ed741/pom.xml>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py maven.vaadin.com --category jvm --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py maven.vaadin.com --reason 'REPLACE with rejection rationale'
```

### alma.acidman.thelefty.org

- Ecosystems: linux_mirrors; evidence confidence: high.
- Review: new-target; flags: none.
- Code reach: 0 owners / 0 repositories / 0 content hashes.
- Observed repository targets: `alma.acidman.thelefty.org/almalinux`
- [Evidence 1](<https://mirrors.almalinux.org/>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py alma.acidman.thelefty.org --category linux_mirrors --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py alma.acidman.thelefty.org --reason 'REPLACE with rejection rationale'
```

### guix.gnu.org

- Ecosystems: linux_packages; evidence confidence: medium.
- Review: new-target; flags: none.
- Code reach: 0 owners / 0 repositories / 0 content hashes.
- Observed repository targets: `guix.gnu.org`
- [Evidence 1](<https://packages.ecosyste.ms/api/v1/registries?page=1&per_page=100>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py guix.gnu.org --category linux_packages --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py guix.gnu.org --reason 'REPLACE with rejection rationale'
```

### mirror.lzu.edu.cn

- Ecosystems: multi_ecosystem, r; evidence confidence: high.
- Review: additional-categories; flags: none.
- Code reach: 0 owners / 0 repositories / 0 content hashes.
- Already approved for: linux_mirrors.
- Existing coverage: mirror.lzu.edu.cn. A suffix-covered host gets an exact category entry; the suffix is not widened.
- Observed repository targets: `mirror.lzu.edu.cn`, `mirror.lzu.edu.cn/CRAN`
- [Evidence 1](<https://cran.r-project.org/CRAN_mirrors.csv>)
- [Evidence 2](<https://mirrors.cernet.edu.cn/api/scoring>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py mirror.lzu.edu.cn --category multi_ecosystem --category r --extend --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py mirror.lzu.edu.cn --reason 'REPLACE with rejection rationale'
```

### plugins.roundcube.net

- Ecosystems: php; evidence confidence: low.
- Review: new-target; flags: evidence-needs-revalidation.
- Code reach: 3 owners / 3 repositories / 3 content hashes.
- Observed repository targets: unavailable in older evidence; inspect the configuration before choosing host/path scope.
- [Evidence 1](<https://github.com/alexandregz/twofactor_gauthenticator/blob/b14306150da37c18b7a1e761875e8aa06d47e6a0/composer.json>)
- [Evidence 2](<https://github.com/sentora/sentora-core/blob/78e4041bfb981868dcfbebff47d1a991a09f3ca1/etc/apps/webmail/composer.json-dist>)
- [Evidence 3](<https://github.com/zpanel/zpanelx/blob/f9e8d4d9a281b382292985f09056d97694c3258e/etc/apps/webmail/composer.json-dist>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py plugins.roundcube.net --category php --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py plugins.roundcube.net --reason 'REPLACE with rejection rationale'
```

### anaconda.org

- Ecosystems: python; evidence confidence: medium.
- Review: new-target; flags: none.
- Code reach: 0 owners / 0 repositories / 0 content hashes.
- Observed repository targets: `anaconda.org`
- [Evidence 1](<https://packages.ecosyste.ms/api/v1/registries?page=2&per_page=100>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py anaconda.org --category python --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py anaconda.org --reason 'REPLACE with rejection rationale'
```

### archive.linux.duke.edu

- Ecosystems: r; evidence confidence: high.
- Review: new-target; flags: none.
- Code reach: 0 owners / 0 repositories / 0 content hashes.
- Observed repository targets: `archive.linux.duke.edu/cran`
- [Evidence 1](<https://cran.r-project.org/CRAN_mirrors.csv>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py archive.linux.duke.edu --category r --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py archive.linux.duke.edu --reason 'REPLACE with rejection rationale'
```

### gem.coop

- Ecosystems: ruby; evidence confidence: medium.
- Review: new-target; flags: none.
- Code reach: 0 owners / 0 repositories / 0 content hashes.
- Observed repository targets: `gem.coop`
- [Evidence 1](<https://packages.ecosyste.ms/api/v1/registries?page=1&per_page=100>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py gem.coop --category ruby --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py gem.coop --reason 'REPLACE with rejection rationale'
```

### crates.sunscreen.tech

- Ecosystems: rust; evidence confidence: low.
- Review: new-target; flags: evidence-needs-revalidation.
- Code reach: 1 owners / 1 repositories / 1 content hashes.
- Observed repository targets: unavailable in older evidence; inspect the configuration before choosing host/path scope.
- [Evidence 1](<https://github.com/Sunscreen-tech/Sunscreen/blob/f8ee4a0dc32418f2acd9e176c6f0af73cdf68d40/.cargo/config.toml>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py crates.sunscreen.tech --category rust --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py crates.sunscreen.tech --reason 'REPLACE with rejection rationale'
```

### cocoapods.org

- Ecosystems: swift; evidence confidence: medium.
- Review: new-target; flags: none.
- Code reach: 0 owners / 0 repositories / 0 content hashes.
- Observed repository targets: `cocoapods.org`
- [Evidence 1](<https://packages.ecosyste.ms/api/v1/registries?page=1&per_page=100>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py cocoapods.org --category swift --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py cocoapods.org --reason 'REPLACE with rejection rationale'
```

### docker.mirrors.ustc.edu.cn

- Ecosystems: containers; evidence confidence: low.
- Review: new-target; flags: evidence-needs-revalidation.
- Code reach: 2 owners / 2 repositories / 2 content hashes.
- Observed repository targets: unavailable in older evidence; inspect the configuration before choosing host/path scope.
- [Evidence 1](<https://github.com/chenzhiwei/linux/blob/bdfa947b04b07163b34baf08d1c26363fcaa145c/docker/daemon.json>)
- [Evidence 2](<https://github.com/tinyclub/linux-lab/blob/cbd1cbd2e078fb5c164002adc1e56fdaeb101910/doc/install/daemon.json>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py docker.mirrors.ustc.edu.cn --category containers --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py docker.mirrors.ustc.edu.cn --reason 'REPLACE with rejection rationale'
```

### vcpkg.io

- Ecosystems: cpp; evidence confidence: medium.
- Review: new-target; flags: none.
- Code reach: 0 owners / 0 repositories / 0 content hashes.
- Observed repository targets: `vcpkg.io`
- [Evidence 1](<https://packages.ecosyste.ms/api/v1/registries?page=2&per_page=100>)

After inspecting evidence and scope, choose a decision:

```sh
python scripts/promote.py vcpkg.io --category cpp --review-note 'REPLACE with scope and evidence review'
```

Or reject:

```sh
python scripts/reject.py vcpkg.io --reason 'REPLACE with rejection rationale'
```

## Full queue

| Target | Ecosystems | Confidence | Owners | Review flags |
| --- | --- | --- | ---: | --- |
| mirrors.tuna.tsinghua.edu.cn | julia, multi_ecosystem, r | high | 1 | evidence-needs-revalidation |
| alma.acidman.thelefty.org | linux_mirrors | high | 0 |  |
| alpinelinux.c3sl.ufpr.br | linux_mirrors | high | 0 |  |
| ap.edge.kernel.org | linux_mirrors | high | 0 |  |
| apt.tetaneutral.net | linux_mirrors | high | 0 |  |
| archive.linux.duke.edu | r | high | 0 |  |
| babylon.cs.uh.edu | linux_mirrors | high | 0 |  |
| brieger.esalq.usp.br | r | high | 0 |  |
| buaya.klas.or.id | linux_mirrors | high | 0 |  |
| capital.hoster.kz | linux_mirrors | high | 0 |  |
| centos.anexia.at | linux_mirrors | high | 0 |  |
| cran-r.c3sl.ufpr.br | r | high | 0 |  |
| cran.030-datenrettung.de | r | high | 0 |  |
| cran.asia | r | high | 0 |  |
| cran.asnr.fr | r | high | 0 |  |
| cran.case.edu | r | high | 0 |  |
| cran.csie.ntu.edu.tw | r | high | 0 |  |
| cran.csiro.au | r | high | 0 |  |
| cran.dcc.uchile.cl | r | high | 0 |  |
| cran.isid.ac.in | r | high | 0 |  |
| cran.ma.imperial.ac.uk | r | high | 0 |  |
| cran.mi2.ai | r | high | 0 |  |
| cran.mirror.garr.it | r | high | 0 |  |
| cran.mirror.rafal.ca | r | high | 0 |  |
| cran.ms.unimelb.edu.au | r | high | 0 |  |
| cran.nyuad.nyu.edu | r | high | 0 |  |
| cran.pau.edu.tr | r | high | 0 |  |
| cran.r-project.hu | r | high | 0 |  |
| cran.radicaldevelop.com | r | high | 0 |  |
| cran.rediris.es | r | high | 0 |  |
| cran.stat.auckland.ac.nz | r | high | 0 |  |
| cran.stat.unipd.it | r | high | 0 |  |
| cran.uib.no | r | high | 0 |  |
| cran.um.ac.ir | r | high | 0 |  |
| cran.uni-muenster.de | r | high | 0 |  |
| cran.usk.ac.id | r | high | 0 |  |
| cran.wu.ac.at | r | high | 0 |  |
| cran.wustl.edu | r | high | 0 |  |
| debpkg.libranext.com | linux_mirrors | high | 0 |  |
| distrib-coffee.ipsl.jussieu.fr | linux_mirrors | high | 0 |  |
| distrohub.kyiv.ua | linux_mirrors | high | 0 | evidence-needs-revalidation |
| dl.fedoraproject.org | linux_mirrors | high | 0 |  |
| downloads.exascale.co.uk | linux_mirrors | high | 0 |  |
| espejito.fder.edu.uy | linux_mirrors, r | high | 0 |  |
| est.colpos.mx | r | high | 0 |  |
| eu.edge.kernel.org | linux_mirrors | high | 0 |  |
| foobar.turbo.net.id | linux_mirrors | high | 0 |  |
| fosszone.csd.auth.gr | linux_mirrors | high | 0 |  |
| free.hands.com | linux_mirrors | high | 0 |  |
| free.nchc.org.tw | linux_mirrors | high | 0 | evidence-needs-revalidation |
| ftp.belnet.be | r | high | 0 |  |
| ftp.cixug.es | r | high | 0 |  |
| ftp.debian.ru | linux_mirrors | high | 0 |  |
| ftp.fau.de | r | high | 0 |  |
| ftp.gwdg.de | r | high | 0 |  |
| ftp.osuosl.org | r | high | 0 |  |
| ftp.uni-sofia.bg | r | high | 0 |  |
| ftp.ussg.iu.edu | r | high | 0 |  |
| ftp.yz.yamagata-u.ac.jp | r | high | 0 |  |
| gentoo.aditsu.net:8000 | linux_mirrors | high | 0 | nonstandard-port |
| gentoo.zero.com.ar | linux_mirrors | high | 0 |  |
| giano.com.dist.unige.it | linux_mirrors | high | 0 |  |
| glua.ua.pt | linux_mirrors | high | 0 | evidence-needs-revalidation |
| gluttony.sin.cvut.cz | linux_mirrors | high | 0 | evidence-needs-revalidation |
| gpl.savoirfairelinux.net | linux_mirrors | high | 0 |  |
| insecure.nluug.nl | linux_mirrors | high | 0 |  |
| kartolo.sby.datautama.net.id | linux_mirrors | high | 0 |  |
| lethe.chinstrap.org | linux_mirrors | high | 0 |  |
| lib.stat.cmu.edu | r | high | 0 |  |
| lidsol.fi-b.unam.mx | linux_mirrors | high | 0 | evidence-needs-revalidation |
| linorg.usp.br | linux_mirrors | high | 0 |  |
| linuxsoft.cern.ch | linux_mirrors | high | 0 |  |
| merlin.fit.vutbr.cz | linux_mirrors | high | 0 |  |
| mirror-hk.koddos.net | r | high | 0 |  |
| mirror.aarnet.edu.au | r | high | 0 |  |
| mirror.accum.se | r | high | 0 |  |
| mirror.cedia.org.ec | r | high | 0 |  |
| mirror.chpc.utah.edu | r | high | 0 |  |
| mirror.clientvps.com | r | high | 0 |  |
| mirror.corbina.net | linux_mirrors | high | 0 |  |
| mirror.csclub.uwaterloo.ca | r | high | 0 |  |
| mirror.dogado.de | r | high | 0 |  |
| mirror.fcaglp.unlp.edu.ar | r | high | 0 |  |
| mirror.freedif.org | r | high | 0 |  |
| mirror.ibcp.fr | r | high | 0 |  |
| mirror.its.umich.edu | r | high | 0 |  |
| mirror.kamp.de | r | high | 0 |  |
| mirror.las.iastate.edu | r | high | 0 |  |
| mirror.lyrahosting.com | r | high | 0 |  |
| mirror.lzu.edu.cn | multi_ecosystem, r | high | 0 |  |
| mirror.maeen.sa | r | high | 0 |  |
| mirror.marwan.ma | r | high | 0 |  |
| mirror.metanet.ch | r | high | 0 |  |
| mirror.mmdbalkhi.ir | linux_mirrors | high | 0 |  |
| mirror.niser.ac.in | r | high | 0 |  |
| mirror.rabisu.com | r | high | 0 |  |
| mirror.squ.edu.om | linux_mirrors | high | 0 |  |
| mirror.truenetwork.ru | r | high | 0 |  |
| mirror.uned.ac.cr | r | high | 0 |  |
| mirrors.bfsu.edu.cn | multi_ecosystem, r | high | 0 |  |
| mirrors.cicku.me | r | high | 0 |  |
| mirrors.dotsrc.org | r | high | 0 |  |
| mirrors.hust.edu.cn | multi_ecosystem, r | high | 0 |  |
| mirrors.nics.utk.edu | r | high | 0 |  |
| mirrors.nju.edu.cn | r | high | 0 |  |
| mirrors.nwafu.edu.cn | r | high | 0 |  |
| mirrors.pku.edu.cn | r | high | 0 |  |
| mirrors.qlu.edu.cn | multi_ecosystem, r | high | 0 |  |
| mirrors.sjtug.sjtu.edu.cn | multi_ecosystem, r | high | 0 |  |
| mirrors.sustech.edu.cn | multi_ecosystem, r | high | 0 |  |
| mirrors.ustc.edu.cn | multi_ecosystem, r | high | 0 |  |
| mirrors.xjtu.edu.cn | multi_ecosystem, r | high | 0 |  |
| mirrors.zju.edu.cn | r | high | 0 |  |
| mr.heru.id | linux_mirrors | high | 0 |  |
| muug.ca | linux_mirrors, r | high | 0 | evidence-needs-revalidation |
| opensource.nchc.org.tw | linux_mirrors | high | 0 |  |
| opensource.xtdv.net | linux_mirrors | high | 0 |  |
| pbil.univ-lyon1.fr | r | high | 0 |  |
| qontinuum.space | linux_mirrors | high | 0 |  |
| seattle.crazyfast.us | linux_mirrors | high | 0 |  |
| sft.if.usp.br | linux_mirrors | high | 0 |  |
| softlibre.unizar.es | linux_mirrors | high | 0 |  |
| stat.ethz.ch | r | high | 0 |  |
| storage.dim.uchile.cl | linux_mirrors | high | 0 |  |
| suro.ubaya.ac.id | linux_mirrors | high | 0 |  |
| tux.rainside.sk | linux_mirrors | high | 0 | evidence-needs-revalidation |
| ucho.ignum.cz | linux_mirrors | high | 0 |  |
| void.sakamoto.pl | linux_mirrors | high | 0 |  |
| void.voidbr.org | linux_mirrors | high | 0 |  |
| vps.fmvz.usp.br | r | high | 0 |  |
| www.fedora.is | linux_mirrors | high | 0 |  |
| www.freestatistics.org | r | high | 0 |  |
| www.gtlib.gatech.edu | linux_mirrors | high | 0 |  |
| www.nic.funet.fi | linux_mirrors | high | 0 |  |
| www.stats.bris.ac.uk | r | high | 0 |  |
| www.suse.com | linux_mirrors | high | 0 |  |
| maven.vaadin.com | jvm | medium | 2 | evidence-needs-revalidation |
| juliahub.com | julia | medium | 1 | evidence-needs-revalidation |
| anaconda.org | python | medium | 0 |  |
| artifacthub.io | containers | medium | 0 |  |
| artifacts.alfresco.com | jvm | medium | 0 |  |
| bower.io | javascript | medium | 0 |  |
| build.shibboleth.net | jvm | medium | 0 |  |
| cocoapods.org | swift | medium | 0 |  |
| conan.io | cpp | medium | 0 |  |
| conda-forge.org | python | medium | 0 |  |
| ctan.org | multi_ecosystem | medium | 0 |  |
| elpa.gnu.org | multi_ecosystem | medium | 0 |  |
| elpa.nongnu.org | multi_ecosystem | medium | 0 |  |
| forge.puppet.com | multi_ecosystem | medium | 0 |  |
| ftp.sjtu.edu.cn | multi_ecosystem | medium | 0 |  |
| gem.coop | ruby | medium | 0 |  |
| guix.gnu.org | linux_packages | medium | 0 |  |
| launchpad.net | linux_packages | medium | 0 |  |
| metacpan.org | multi_ecosystem | medium | 0 |  |
| mirror.bjtu.edu.cn | multi_ecosystem | medium | 0 |  |
| mirror.nju.edu.cn | multi_ecosystem | medium | 0 |  |
| mirror.nyist.edu.cn | multi_ecosystem | medium | 0 |  |
| mirror.sjtu.edu.cn | multi_ecosystem | medium | 0 |  |
| mirror.sysu.edu.cn | multi_ecosystem | medium | 0 |  |
| mirrors.hit.edu.cn | multi_ecosystem | medium | 0 |  |
| mirrors.jcut.edu.cn | multi_ecosystem | medium | 0 |  |
| mirrors.jlu.edu.cn | multi_ecosystem | medium | 0 |  |
| mirrors.sau.edu.cn | multi_ecosystem | medium | 0 |  |
| mirrors.sdu.edu.cn | multi_ecosystem | medium | 0 |  |
| mirrors.wsyu.edu.cn | multi_ecosystem | medium | 0 |  |
| nexus.gael.cloud | jvm | medium | 0 |  |
| package.elm-lang.org | multi_ecosystem | medium | 0 |  |
| packages.debian.org | linux_packages | medium | 0 |  |
| packages.gentoo.org | linux_packages | medium | 0 |  |
| packages.spack.io | multi_ecosystem | medium | 0 |  |
| pkg.adelielinux.org | linux_packages | medium | 0 |  |
| pkgs.alpinelinux.org | linux_packages | medium | 0 |  |
| pkgs.postmarketos.org | linux_packages | medium | 0 |  |
| pkgs.racket-lang.org | multi_ecosystem | medium | 0 |  |
| registry.bazel.build | multi_ecosystem | medium | 0 |  |
| registry.terraform.io | multi_ecosystem | medium | 0 |  |
| repo.jenkins-ci.org | jvm | medium | 0 |  |
| repo.osgeo.org | jvm | medium | 0 |  |
| repository.cloudera.com | jvm | medium | 0 |  |
| reservoir.lean-lang.org | multi_ecosystem | medium | 0 |  |
| swiftpackageindex.com | swift | medium | 0 |  |
| vcpkg.io | cpp | medium | 0 |  |
| api.bintray.com | cpp | low | 11 | evidence-needs-revalidation, retired-service |
| hexpm.upyun.com | erlang | low | 9 | evidence-needs-revalidation |
| pypi.python.org | python | low | 8 | evidence-needs-revalidation |
| dl.bintray.com | jvm | low | 6 | evidence-needs-revalidation, retired-service |
| npm.jsr.io | javascript | low | 5 | evidence-needs-revalidation |
| jcenter.bintray.com | jvm | low | 4 | evidence-needs-revalidation, retired-service |
| registry.npm.taobao.org | javascript | low | 4 | evidence-needs-revalidation |
| ci.appveyor.com | dotnet | low | 3 | evidence-needs-revalidation |
| cran.rstudio.com | r | low | 3 | evidence-needs-revalidation |
| hub.spigotmc.org | jvm | low | 3 | evidence-needs-revalidation |
| maven.parchmentmc.org | jvm | low | 3 | evidence-needs-revalidation |
| maven.terraformersmc.com | jvm | low | 3 | evidence-needs-revalidation |
| plugins.roundcube.net | php | low | 3 | evidence-needs-revalidation |
| cache-redirector.jetbrains.com | jvm | low | 2 | evidence-needs-revalidation |
| devdiv.pkgs.visualstudio.com | dotnet, python | low | 2 | evidence-needs-revalidation |
| docker.mirrors.ustc.edu.cn | containers | low | 2 | evidence-needs-revalidation |
| jogamp.org | jvm | low | 2 | evidence-needs-revalidation |
| maven.fabricmc.net | jvm | low | 2 | evidence-needs-revalidation |
| maven.shedaniel.me | jvm | low | 2 | evidence-needs-revalidation |
| maven.springframework.org | jvm | low | 2 | evidence-needs-revalidation |
| mirror.gcr.io | containers | low | 2 | evidence-needs-revalidation |
| nova.laravel.com | php | low | 2 | evidence-needs-revalidation |
| npm.fontawesome.com | javascript | low | 2 | evidence-needs-revalidation |
| nuget.org | dotnet | low | 2 | evidence-needs-revalidation |
| packagemanager.rstudio.com | r | low | 2 | evidence-needs-revalidation |
| repo.codemc.io | jvm | low | 2 | evidence-needs-revalidation |
| repo.magento.com | php | low | 2 | evidence-needs-revalidation |
| repo.papermc.io | jvm | low | 2 | evidence-needs-revalidation |
| s01.oss.sonatype.org | jvm | low | 2 | evidence-needs-revalidation |
| maven.wso2.org | jvm | low | 1 | evidence-needs-revalidation |
| artifactory-local.silabs.net | cpp | low | 1 | evidence-needs-revalidation |
| artifactory.silabs.net | cpp | low | 1 | evidence-needs-revalidation |
| conan.silabs.net | cpp | low | 1 | evidence-needs-revalidation |
| 120.25.164.233:8081 | jvm | low | 1 | evidence-needs-revalidation, nonstandard-port |
| aiinfra.pkgs.visualstudio.com | python | low | 1 | evidence-needs-revalidation |
| alpine-wheels.github.io | python | low | 1 | evidence-needs-revalidation |
| anaconda.mgb.org | python | low | 1 | evidence-needs-revalidation |
| anaconda.rdhpcs.noaa.gov | python | low | 1 | evidence-needs-revalidation |
| api.modrinth.com | jvm | low | 1 | evidence-needs-revalidation |
| artifactory.audeering.com | python | low | 1 | evidence-needs-revalidation, non-configuration-evidence-only |
| artifactory.jpl.nasa.gov | python | low | 1 | evidence-needs-revalidation |
| artifactory.onefact.net | cpp | low | 1 | evidence-needs-revalidation |
| artifactory.predix.io | jvm | low | 1 | evidence-needs-revalidation, non-configuration-evidence-only |
| artifacts.camunda.com | jvm | low | 1 | evidence-needs-revalidation |
| athens.azurefd.net | go | low | 1 | evidence-needs-revalidation, non-configuration-evidence-only |
| autoincrement-versions-maven-plugin.googlecode.com | jvm | low | 1 | evidence-needs-revalidation |
| buf.build | javascript | low | 1 | evidence-needs-revalidation |
| cfmlprojects.org | jvm | low | 1 | evidence-needs-revalidation |
| ci.ender.zone | jvm | low | 1 | evidence-needs-revalidation |
| code.mmk.pw | python | low | 1 | evidence-needs-revalidation |
| conan.iteale.com:19479 | cpp | low | 1 | evidence-needs-revalidation, nonstandard-port |
| conan.openstudio.net | cpp | low | 1 | evidence-needs-revalidation, non-configuration-evidence-only |
| crates.sunscreen.tech | rust | low | 1 | evidence-needs-revalidation |
| dart-pub.mirrors.sjtug.sjtu.edu.cn | dart | low | 1 | evidence-needs-revalidation, non-configuration-evidence-only |
| data.dgl.ai | python | low | 1 | evidence-needs-revalidation |
| data.pyg.org | python | low | 1 | evidence-needs-revalidation |
| docker.1ms.run | containers | low | 1 | evidence-needs-revalidation |
| docker.1panel.live | containers | low | 1 | evidence-needs-revalidation |
| docker.amingg.com | containers | low | 1 | evidence-needs-revalidation |
| dotnetfeed.blob.core.windows.net | dotnet | low | 1 | evidence-needs-revalidation |
| dx5z2hy7.mirror.aliyuncs.com | containers | low | 1 | evidence-needs-revalidation |
| elliot-braem-1032-near-social-js-ui-near-social-j-6efa4bd9f-ze.zephyrcloud.app | cpp | low | 1 | evidence-needs-revalidation, non-configuration-evidence-only |
| git.amazingcat.net | javascript | low | 1 | evidence-needs-revalidation |
| git.gem.cache.pangea.pub | ruby | low | 1 | evidence-needs-revalidation |
| git.psi.ch | cpp | low | 1 | evidence-needs-revalidation |
| gitlab.protontech.ch | javascript | low | 1 | evidence-needs-revalidation |
| hdi5v8p1.mirror.aliyuncs.com | containers | low | 1 | evidence-needs-revalidation |
| hub-mirror.c.163.com | containers | low | 1 | evidence-needs-revalidation |
| hub.rat.dev | containers | low | 1 | evidence-needs-revalidation |
| hub1.nat.tf | containers | low | 1 | evidence-needs-revalidation |
| internal-artifacts.deltares.nl | cpp | low | 1 | evidence-needs-revalidation |
| jaspersoft.artifactoryonline.com | jvm | low | 1 | evidence-needs-revalidation |
| jfrog.booking.com | python | low | 1 | evidence-needs-revalidation |
| jraf.org | jvm | low | 1 | evidence-needs-revalidation |
| libraries.minecraft.net | jvm | low | 1 | evidence-needs-revalidation |
| masa.dy.fi | jvm | low | 1 | evidence-needs-revalidation |
| maven.163.com | jvm | low | 1 | evidence-needs-revalidation |
| maven.aksw.org | jvm | low | 1 | evidence-needs-revalidation |
| maven.blamejared.com | jvm | low | 1 | evidence-needs-revalidation |
| maven.enginehub.org | jvm | low | 1 | evidence-needs-revalidation |
| maven.fabric.io | jvm | low | 1 | evidence-needs-revalidation |
| maven.in.devexperts.com | jvm | low | 1 | evidence-needs-revalidation |
| maven.jamieswhiteshirt.com | jvm | low | 1 | evidence-needs-revalidation |
| maven.java.net | jvm | low | 1 | evidence-needs-revalidation |
| maven.nucleoid.xyz | jvm | low | 1 | evidence-needs-revalidation |
| maven.opennms.org | jvm | low | 1 | evidence-needs-revalidation |
| maven.pkg.jetbrains.space | jvm | low | 1 | evidence-needs-revalidation |
| maven.repository.redhat.com | jvm | low | 1 | evidence-needs-revalidation |
| maven.restlet.talend.com | jvm | low | 1 | evidence-needs-revalidation |
| maven.squiddev.cc | jvm | low | 1 | evidence-needs-revalidation |
| maven.tterrag.com | jvm | low | 1 | evidence-needs-revalidation |
| maven.twttr.com | jvm | low | 1 | evidence-needs-revalidation |
| mavenrepo.openmrs.org | jvm | low | 1 | evidence-needs-revalidation |
| mavensync.zkoss.org | jvm | low | 1 | evidence-needs-revalidation |
| microsoft.pkgs.visualstudio.com | rust | low | 1 | evidence-needs-revalidation |
| mirror.baidubce.com | containers | low | 1 | evidence-needs-revalidation |
| mirrors.cnnic.cn | dart | low | 1 | evidence-needs-revalidation, non-configuration-evidence-only |
| mirrors.olares.cn | containers | low | 1 | evidence-needs-revalidation, non-configuration-evidence-only |
| mtkopone.github.com | jvm | low | 1 | evidence-needs-revalidation |
| mvn.devos.one | jvm | low | 1 | evidence-needs-revalidation |
| nexus.eryajf.net | go | low | 1 | evidence-needs-revalidation, non-configuration-evidence-only |
| nexus.protontech.ch | javascript | low | 1 | evidence-needs-revalidation |
| nexus.stirante.com | jvm | low | 1 | evidence-needs-revalidation |
| nifty-gui.sourceforge.net | jvm | low | 1 | evidence-needs-revalidation |
| npm.nordicsemi.no | javascript | low | 1 | evidence-needs-revalidation |
| npm.yzops.net | javascript | low | 1 | evidence-needs-revalidation |
| onejar-maven-plugin.googlecode.com | jvm | low | 1 | evidence-needs-revalidation |
| oss.jfrog.org | jvm | low | 1 | evidence-needs-revalidation |
| packages.jetbrains.team | jvm | low | 1 | evidence-needs-revalidation |
| packages.orekit.org | jvm | low | 1 | evidence-needs-revalidation |
| packages.vulnetix.com | erlang, julia | low | 1 | evidence-needs-revalidation, non-configuration-evidence-only |
| packagist.laravel-china.org | php | low | 1 | evidence-needs-revalidation |
| pypi.anaconda.org | python | low | 1 | evidence-needs-revalidation |
| pypi.collmot.com | python | low | 1 | evidence-needs-revalidation |
| pypi.devinfra.sentry.io | python | low | 1 | evidence-needs-revalidation |
| pypi.epixstudios.co.uk | python | low | 1 | evidence-needs-revalidation |
| pypi.fury.io | python | low | 1 | evidence-needs-revalidation |
| pypi.ngc.nvidia.com | python | low | 1 | evidence-needs-revalidation |
| pypi.zama.ai | python | low | 1 | evidence-needs-revalidation |
| radiant-rstats.github.io | r | low | 1 | evidence-needs-revalidation |
| registry-npm.kaikeba.com | javascript | low | 1 | evidence-needs-revalidation |
| registry.cn-hangzhou.aliyuncs.com | containers | low | 1 | evidence-needs-revalidation |
| registry.gosub.io | rust | low | 1 | evidence-needs-revalidation |
| registry.npmjs.com | javascript | low | 1 | evidence-needs-revalidation |
| registry.tuist.dev | swift | low | 1 | evidence-needs-revalidation |
| releases.tongyuan.cc | julia | low | 1 | evidence-needs-revalidation |
| repo-magento-mirror.fooman.co.nz | php | low | 1 | evidence-needs-revalidation |
| repo.betonquest.org | jvm | low | 1 | evidence-needs-revalidation |
| repo.codemc.org | jvm | low | 1 | evidence-needs-revalidation |
| repo.extendedclip.com | jvm | low | 1 | evidence-needs-revalidation |
| repo.gentics.com | jvm | low | 1 | evidence-needs-revalidation |
| repo.glaremasters.me | jvm | low | 1 | evidence-needs-revalidation |
| repo.huaweicloud.com | python | low | 1 | evidence-needs-revalidation |
| repo.itextsupport.com | dotnet | low | 1 | evidence-needs-revalidation |
| repo.qwqdev.top | jvm | low | 1 | evidence-needs-revalidation |
| repo.rdc.aliyun.com | jvm | low | 1 | evidence-needs-revalidation |
| repo.spongepowered.org | jvm | low | 1 | evidence-needs-revalidation |
| repo.springsource.org | jvm | low | 1 | evidence-needs-revalidation |
| repo.viaversion.com | jvm | low | 1 | evidence-needs-revalidation |
| repository-dma.forge.cloudbees.com | jvm | low | 1 | evidence-needs-revalidation |
| repository.corporation.com | python | low | 1 | evidence-needs-revalidation |
| repository.mulesoft.org | jvm | low | 1 | evidence-needs-revalidation |
| repository.nexus.camunda.cloud | jvm | low | 1 | evidence-needs-revalidation |
| resources.knopflerfish.org | jvm | low | 1 | evidence-needs-revalidation |
| satis.spatie.be | php | low | 1 | evidence-needs-revalidation |
| scala-ci.typesafe.com | jvm | low | 1 | evidence-needs-revalidation |
| static.mediadrop.video | python | low | 1 | evidence-needs-revalidation |
| tuist.dev | swift | low | 1 | evidence-needs-revalidation |
| usw1.packages.broadcom.com | jvm | low | 1 | evidence-needs-revalidation |
| vd.kaikeba.com | javascript | low | 1 | evidence-needs-revalidation |
| wheels.cua.ai | python | low | 1 | evidence-needs-revalidation |
| wheels.fermentrack.com | python | low | 1 | evidence-needs-revalidation |
| wpackagist.org | php | low | 1 | evidence-needs-revalidation |
| www.cursemaven.com | jvm | low | 1 | evidence-needs-revalidation |
| www.eecs.berkeley.edu | jvm | low | 1 | evidence-needs-revalidation |
| www.sparetimelabs.com | jvm | low | 1 | evidence-needs-revalidation |
| arch.mirror.marcusspencer.us:4443 | linux_mirrors | low | 0 | evidence-needs-revalidation, nonstandard-port |
| arch.syxpi.fr | linux_mirrors | low | 0 | evidence-needs-revalidation |
| at-vie.soulharsh007.dev | linux_mirrors | low | 0 | evidence-needs-revalidation |
| de-nue.soulharsh007.dev | linux_mirrors | low | 0 | evidence-needs-revalidation |
| f.matthieul.dev | linux_mirrors | low | 0 | evidence-needs-revalidation |
| files.hadiko.de | linux_mirrors | low | 0 | evidence-needs-revalidation |
| kacabenggala.uny.ac.id | linux_mirrors | low | 0 | evidence-needs-revalidation |
| m.lqy.me | linux_mirrors | low | 0 | evidence-needs-revalidation |
| mirror.mra.sh | linux_mirrors | low | 0 | evidence-needs-revalidation |
| os.codefionn.eu | linux_mirrors | low | 0 | evidence-needs-revalidation |
| prism.viarezo.fr | linux_mirrors | low | 0 | evidence-needs-revalidation |
| theswissbay.ch | linux_mirrors | low | 0 | evidence-needs-revalidation |
| us-mnz.soulharsh007.dev | linux_mirrors | low | 0 | evidence-needs-revalidation |
| wan.metrosg.ru | linux_mirrors | low | 0 | evidence-needs-revalidation |
| www.miraa.jp | linux_mirrors | low | 0 | evidence-needs-revalidation |
| www.sooftware.com | linux_mirrors | low | 0 | evidence-needs-revalidation |
| yonderly.org | linux_mirrors | low | 0 | evidence-needs-revalidation |
| zxcvfdsa.com | linux_mirrors | low | 0 | evidence-needs-revalidation |
