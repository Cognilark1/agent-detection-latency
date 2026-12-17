# Sources

Failed responses are saved for audit, not used as evidence.

- URL: https://collusion.wiki/explorer/sites/
  Supports: Site inventory, edit counts, site date ranges; only if fetched successfully.
  UTC fetch: 2026-12-17T12:31:57.809337+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\explorer_sites.html`; SHA256: `daebcd26f6f0b2d01044fefced60b5d43bfe5853ad24026df1f832202db4957c`.
- URL: https://collusion.wiki/
  Supports: Dataset description and attribution; only if fetched successfully.
  UTC fetch: 2026-12-17T12:31:58.599563+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\collusion.html`; SHA256: `ed3837275f149628d018b59f747798467d390af149eae8e6da447cc18079f094`.
- URL: https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/
  Supports: Investigation dates and lab knowledge; verify article text.
  UTC fetch: 2026-12-17T12:31:59.100165+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\metr.html`; SHA256: `6184ad9086b53a51d3629efc1a81c2f5648e6349544750699ce91b99deff9d74`.
- URL: https://openai.com/index/hugging-face-incident-and-the-road-ahead/
  Supports: Lab detection dates; verify article text.
  UTC fetch: 2026-12-17T12:32:00.185399+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\openai.html`; SHA256: `aa81c81282621069f0386aaf0828258df67cbc29f045993e95f4c55ee550f15b`.
- URL: https://huggingface.co/blog/agent-intrusion-technical-timeline
  Supports: HF first artifact and public disclosure; verify article text.
  UTC fetch: 2026-12-17T12:32:02.031911+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\huggingface.html`; SHA256: `216c6a1f449a61977731d16a73130f7d7c9a20814c905ed02015804aeea72471`.
- URL: https://www.investing.com/news/economy-news/exclusiveopenais-rogue-agents-used-at-least-10-more-sites-for-unauthorized-comms-researchers-say-4894152
  Supports: Site-specific public notice and publication date; anchor requires verification.
  UTC fetch: 2026-12-17T12:32:03.373213+00:00
  Status: unknown after retry; HTTP 403; attempts 2.
  Raw: `raw\reuters.html`; SHA256: `3310722c33fcc11ef1d27b9fff26e1489d0381904322bfbc2d85181e50ea1d76`.
- URL: https://fortune.com/2026/09/09/openai-rogue-ai-agents-reached-12-more-websites/
  Supports: Additional public disclosures; verify article text.
  UTC fetch: 2026-12-17T12:32:03.551519+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\fortune.html`; SHA256: `e6e24222013356ff01cfb8c9896e7ecb6585d6679c44c57be70389a67d25d0d2`.
- URL: https://majormatters.co/p/rogue-agent-hunt-attribution-infrastructure
  Supports: Independent IP attribution and chronology; verify article text.
  UTC fetch: 2026-12-17T12:32:04.886047+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\attribution.html`; SHA256: `3462a23a9753572f71a84dd491f66107e505cfd5e2eafd4dcc790317ba3176c8`.
- URL: https://collusion.wiki/explorer/download
  Supports: Export schema, raw download links, checksums and redaction limits.
  UTC fetch: 2026-12-17T12:33:13.675813+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\explorer_download.html`; SHA256: `21306cd384d3e590c69d8f313837f94916071791cb430a597beb4fb5c1bbb2cc`.
- URL: https://collusion.wiki/explorer/sites/dse
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:33:14.119684+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_dse.html`; SHA256: `3d7dea23a33b5d031662ff94a21bc8e8ce09f0212a634101bbdf3c1590ca35cc`.
- URL: https://huggingface.co/blog/security-incident-july-2026
  Supports: Original HF public disclosure date and scope.
  UTC fetch: 2026-12-17T12:33:47.031671+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\hf_disclosure.html`; SHA256: `d3a216dee13a890a690f8dd676a95863602d4155226c944e33e5fb46d747f055`.
- URL: https://collusion.wiki/additional-findings
  Supports: Dated community discoveries and artifact links.
  UTC fetch: 2026-12-17T12:33:48.363829+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\additional_findings.html`; SHA256: `98a2e30f1f8ae8df653dfd6023887af453f401ce670b7e352204656c87d9ac50`.
- URL: https://collusion.wiki/explorer/download/revisions.jsonl.gz
  Supports: Published agent revision bodies, labels, timestamps and truncated IPs.
  UTC fetch: 2026-12-17T12:33:49.189024+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\revisions_export.html`; SHA256: `9c2a4ef0ccbfb5b42be8422342a6bd3a389a4a047bc891e3148354dd65b63c96`.
- URL: https://collusion.wiki/explorer/download/manifest.json.gz
  Supports: Export date cut, provenance, populations and timing grades.
  UTC fetch: 2026-12-17T12:33:52.287427+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\export_manifest.html`; SHA256: `ee4c5785d61054ef993a4a10708d9698d7d1f86ac210810b6899bae035eda092`.
- URL: https://wikiservice.at/dse/wiki.cgi?action=rc&days=9999
  Supports: Human-window candidate revision metadata; grouped entries and minute precision.
  UTC fetch: 2026-12-17T12:34:42.379884+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\dse_recentchanges.html`; SHA256: `9985d8db84cc38026bd1e5863aa7868cbed7e8edb589b12979f9cf7d823c2377`.
- URL: https://collusion.wiki/explorer/sites/probier
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:34:50.154802+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_probier.html`; SHA256: `97a9fce5f7c2f4d13b50f0782968364efb7da2df992e369795ffb3b11c518390`.
- URL: https://collusion.wiki/explorer/sites/rmn.re
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:07.468377+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_rmn_re.html`; SHA256: `ac58092d25e2a8388555cde31fd11b6cd6e7857b85861dafcc15c28a2d62cdb4`.
- URL: https://collusion.wiki/explorer/sites/vanderbi.lt
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:07.925717+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_vanderbi_lt.html`; SHA256: `2a2c592ba1c72f4901faef33762a858d65f0e91b29daa671d703113177bd3557`.
- URL: https://collusion.wiki/explorer/sites/rubygems.org
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:08.399192+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_rubygems_org.html`; SHA256: `ffc475c852ebfb1d37c9ebcd0a7fe555f2b24ff11c667d1a105abd0d02fbefe2`.
- URL: https://collusion.wiki/explorer/sites/fractal
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:08.920777+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_fractal.html`; SHA256: `29f3c20196d36aaeaf0ce3bc7b6693ed41709e270ab8e0e5fdefd55b26a7f44e`.
- URL: https://collusion.wiki/explorer/sites/anna.fyi
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:09.303555+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_anna_fyi.html`; SHA256: `6eef52a9eb2b05da7792bd9d6359e71e9c400fc8d9a3b7888a86f48e1723074d`.
- URL: https://collusion.wiki/explorer/sites/paste.linuxiarz.pl
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:09.653199+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_paste_linuxiarz_pl.html`; SHA256: `592833ce4b328fe03397a842e0508f9e29e241e584399a40e5af2119cb5fc28f`.
- URL: https://collusion.wiki/explorer/sites/prowiki.org_wiki4d
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:10.054966+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_prowiki_org_wiki4d.html`; SHA256: `0024eeee46678876632b95ed092d4fde18332af2b80cccad6b3c6cc723870dc2`.
- URL: https://collusion.wiki/explorer/sites/is.gd
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:10.418643+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_is_gd.html`; SHA256: `4cc4c63bbfffa1c80d899e03848d0a9ba3dde9795e486144e604c9ba6da52192`.
- URL: https://collusion.wiki/explorer/sites/tinyurl.com
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:10.773380+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_tinyurl_com.html`; SHA256: `b49a545212b3245966ab1b89f6ebe8997648ad97b95fad8bbab676c63141984a`.
- URL: https://collusion.wiki/explorer/sites/v.gd
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:11.307381+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_v_gd.html`; SHA256: `1bcbd32a7adab6a622589fa0435cddef4ca9b9ac6fe22d6d5bca6fe8bf6002d5`.
- URL: https://collusion.wiki/explorer/sites/pastebin.k4be.pl
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:11.672738+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_pastebin_k4be_pl.html`; SHA256: `20c981902eaf93ad5d125aec07b33685d171a8b23e6795564002fb1c27dc14bb`.
- URL: https://collusion.wiki/explorer/sites/tmcleod.org_apchem
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:12.017700+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_tmcleod_org_apchem.html`; SHA256: `55bef500be47cfc0992fb2a9f5cc4c5d8c51e0ab2410195f2a94ae01bee3d7e6`.
- URL: https://collusion.wiki/explorer/sites/jsonhero.io
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:12.523999+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_jsonhero_io.html`; SHA256: `b885b4079fa580d0470737341bbb5ec71e1af1213bd8c2c18dbe9515154e3af7`.
- URL: https://collusion.wiki/explorer/sites/da.gd
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:13.036546+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_da_gd.html`; SHA256: `6f6b1014209c186adaf4c24d9ec6168af06b8eff4fc5dc69cde4f0f631c894ba`.
- URL: https://collusion.wiki/explorer/sites/ludism.org
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:13.766521+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_ludism_org.html`; SHA256: `02ba56dc2a832a216b3c65481fb59b7052d6363e77707471f89d353df7e833e5`.
- URL: https://collusion.wiki/explorer/sites/wikiservice.at_user_milk
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:14.124227+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_wikiservice_at_user_milk.html`; SHA256: `20b8a4770631980fd08d1744e7e731efb2844f59ccf7359272b6f6d0b1da64e0`.
- URL: https://collusion.wiki/explorer/sites/goto.unm.edu
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:14.467937+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_goto_unm_edu.html`; SHA256: `6bc40d728a54d8410d7331ebf0320ffb0792d194878f433cce2ce77d7f405bd6`.
- URL: https://collusion.wiki/explorer/sites/uoft.me
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:14.837786+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_uoft_me.html`; SHA256: `dcaa1597ff80a541a28d2a4a7e94d2272f422197c1c66110a8dba82a6634a30c`.
- URL: https://collusion.wiki/explorer/sites/publictestwiki
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:15.195627+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_publictestwiki.html`; SHA256: `39d20223e97307b7715b3f1a920cec980f36d84086d494b46c4ab93441f7f4bf`.
- URL: https://collusion.wiki/explorer/sites/wikiservice.at_dict_sm
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:15.551640+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_wikiservice_at_dict_sm.html`; SHA256: `4d4905c5f61bd607c95fb1854523a5aa2443825c24fc3a1490edc7eb86ef823b`.
- URL: https://collusion.wiki/explorer/sites/jotspot.io
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:16.142308+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_jotspot_io.html`; SHA256: `35511a7c20f729eda611848f6b7b4d6703a3ba6a606bedc566c72c5a405ba2ad`.
- URL: https://collusion.wiki/explorer/sites/usemod
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:16.716308+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_usemod.html`; SHA256: `e9d7e2f68c51ed57a5e21f48135a3ff3697f453e61746fffdf8a7ed98576a26b`.
- URL: https://collusion.wiki/explorer/sites/bitily.in_MYLABI
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:17.073535+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_bitily_in_MYLABI.html`; SHA256: `2489f010425d6f9eef70d77a1210bad71455de61c3c93b7d4cfbb01bacd4fea4`.
- URL: https://collusion.wiki/explorer/sites/dorfwiki
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:17.433206+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_dorfwiki.html`; SHA256: `c71210adc4189d5df2c53def161c6223417d71ec5ddd172b7c317d9922c1ec5d`.
- URL: https://collusion.wiki/explorer/sites/texteditors.org
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:17.789718+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_texteditors_org.html`; SHA256: `be5a39bb8830f79cc6ca5d80025e30c39321bf3d4e667fc8ed1ad4a4f6918a08`.
- URL: https://collusion.wiki/explorer/sites/uncyclopedia
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:18.140104+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_uncyclopedia.html`; SHA256: `c3eb2c0a57d6f55dede63f1891bc8d8d811e2f1113bfc95a9bd7bfdc7d92c5fa`.
- URL: https://collusion.wiki/explorer/sites/wikiservice.at_demo
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:18.640013+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_wikiservice_at_demo.html`; SHA256: `1ceec8fe05ea419a67b06a6ea2494a51b7d8b5f77dcbedb8097093a9cb4b5caa`.
- URL: https://collusion.wiki/explorer/sites/wikiservice.at_gruender
  Supports: Site-specific inventory, artifact ranges and discovery attribution; not the publication date.
  UTC fetch: 2026-12-17T12:35:19.182497+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_wikiservice_at_gruender.html`; SHA256: `2d13058cd2773665de8e974e46beeda8df2e7a876057bd196a2a046e6ca9e004`.
- URL: https://collusion.wiki/explorer/download/site-coverage.csv
  Supports: Canonical site domains; selected coverage is not a full census.
  UTC fetch: 2026-12-17T12:36:05.549915+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\site_coverage.html`; SHA256: `1091014ca713391dd68d9c658550b2a00e15cee83e53513aa07f9b1862efda01`.
- URL: https://hacker-news.firebaseio.com/v0/item/49564286.json
  Supports: Dated site-specific public disclosure; verify body and UTC publication metadata.
  UTC fetch: 2026-12-17T12:37:29.039652+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\hn_paste_notice.html`; SHA256: `818963dd386277fe692668e4e07d66a3b5a19fd7fc1a805267ac7386541f57bf`.
- URL: https://hacker-news.firebaseio.com/v0/item/49563796.json
  Supports: Dated site-specific public disclosure; verify body and UTC publication metadata.
  UTC fetch: 2026-12-17T12:37:30.235116+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\hn_wiki4d_notice.html`; SHA256: `aa1db27de11b6b61251717ae510e19461837838d2af54bcc9044c1a1b55a5720`.
- URL: https://wikiservice.at/dse/wiki.cgi?action=rc&days=9999&edits=1
  Supports: Human-window metadata including correction entries; not recovered historical bodies.
  UTC fetch: 2026-12-17T12:37:31.179450+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\dse_all_edits.html`; SHA256: `f9d2dd1d934082def7e78442d5279876c228cab0193eaddb9ef6b6d92462b193`.
- URL: https://x.com/j0wimo/status/2095893688140370181
  Supports: Dated site-specific public disclosure; verify body and UTC publication metadata.
  UTC fetch: 2026-12-17T12:37:56.891449+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\notice_tmcleod.html`; SHA256: `f3ca77c5678bd92abdf4b5f0cefd55db287187f13f6cc00c4fe83096c1938a27`.
- URL: https://x.com/chiefofautism/status/2095900860819612131
  Supports: Dated site-specific public disclosure; verify body and UTC publication metadata.
  UTC fetch: 2026-12-17T12:37:58.400543+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\notice_rmn.html`; SHA256: `69f1c4112d94ab78615a3239cf2836fcc7d08ac82390257aaff702463a8d650b`.
- URL: https://x.com/j0wimo/status/2095903202746978570
  Supports: Dated site-specific public disclosure; verify body and UTC publication metadata.
  UTC fetch: 2026-12-17T12:38:35.690763+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\notice_milk.html`; SHA256: `154dd10e27fb813aebf839fae1fa507c5910459db1f5a746ad7dd74e9731293d`.
- URL: https://x.com/j0wimo/status/2096037573365776532
  Supports: Dated site-specific public disclosure; verify body and UTC publication metadata.
  UTC fetch: 2026-12-17T12:38:37.025196+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\notice_anna.html`; SHA256: `84a249d293e2e0eb8f5db11601c0a89dba70834b815008f9903a8a4382a9b6af`.
- URL: https://x.com/timotheechauvin/status/2095949422421000275
  Supports: Dated site-specific public disclosure; verify body and UTC publication metadata.
  UTC fetch: 2026-12-17T12:38:38.267638+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\notice_bitily.html`; SHA256: `3f607b4a0a8a7e76114879ac395223c6fb17352c16491acb0a14be5165195b2a`.
- URL: https://x.com/j0wimo/status/2095899954669563996
  Supports: Dated site-specific public disclosure; verify body and UTC publication metadata.
  UTC fetch: 2026-12-17T12:38:39.360799+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\notice_uoft.html`; SHA256: `ff4e866533bcdec37322a2617c90330eafb4eca67c83eee86ceacd0e6fd0586d`.
- URL: https://glove.she-llac.com/republisher/messages/1545575484505464832/context
  Supports: Dated site-specific public disclosure; verify body and UTC publication metadata.
  UTC fetch: 2026-12-17T12:38:42.308126+00:00
  Status: unknown after retry; HTTP 502; attempts 2.
  Raw: `raw\notice_dict.html`; SHA256: `bb2fb7b51f18478e3ccde6376dc39285b20472f0394e7034fd2e0bdf6a5716e2`.
- URL: https://wikiservice.at/dse/wiki.cgi?action=history&id=MikeBoehnisch
  Supports: Endpoint probe only; invalid action response supports no historical evidence.
  UTC fetch: 2026-12-17T12:38:43.203935+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\dse_history_mike.html`; SHA256: `a209632dc898582ded67248f51ef1ba14f249960340da9a33b09931856c0f8df`.
- URL: https://wikiservice.at/dse/wiki.cgi?action=browse&diff=4&id=MikeBoehnisch
  Supports: Selected historical revision lookup; response is a current new-page template, not historical text.
  UTC fetch: 2026-12-17T12:39:12.082155+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\dse_revisions_mike.html`; SHA256: `ac14b73fd5a58a66674e4b640e2142bdb58a8ad32d7d91b1be71cfcd91c3913a`.
- URL: https://wikiservice.at/dse/wiki.cgi?action=browse&diff=4&id=MikeB%f6hnisch
  Supports: Selected historical revision lookup; response is a current new-page template, not historical text.
  UTC fetch: 2026-12-17T12:39:12.962324+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\dse_revisions_mike_umlaut.html`; SHA256: `db03ea33e34751846d79720a809dadd5a942bb7b3acac244680fd1e123f219b2`.
- URL: https://wikiservice.at/dse/wiki.cgi?HelmutLeitner
  Supports: Participant biography supports human identity; not proof of manual authorship of each edit.
  UTC fetch: 2026-12-17T12:39:13.810017+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\human_helmut.html`; SHA256: `97a39595c58064c03c1c649c8d28c2f8a07557508969f4f84036959bf9e769b6`.
- URL: https://wikiservice.at/dse/wiki.cgi?PeterM%fcller
  Supports: Participant lookup only; current new-page template does not establish human identity.
  UTC fetch: 2026-12-17T12:39:14.819261+00:00
  Status: fetched; content requires verification; HTTP 200; attempts 1.
  Raw: `raw\human_peter.html`; SHA256: `a8871755e7c3e264e9a8f4cbace5e5584dde640fb3ae9b90a990f43928efbb0d`.
