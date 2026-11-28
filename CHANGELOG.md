# Changelog

## 1.4.0

- Scores show the server-provided letter grade beside the number, with five colour bands. Purity uses five risk levels and matching bands. Shared report images use the same display.
- Older servers and saved reports without the new fields keep their three-band display.

## 1.3.3

- ASN and operator types, plus the usage and company types in the multi-source table, use coloured text without backgrounds. Risk values keep their existing text colours; IP properties, platform results and port 25 keep their solid labels.
- Long ASN and operator names wrap beneath the first character of the name, with the same alignment in the report image.
- Full text output (`-f`) shows the route prefix without the network name. JSON output is unchanged.

## 1.3.2

- YouTube Premium is no longer checked: Google's view of the IP already shows in the Gemini result. Eleven platforms remain.
- Prime Video is labelled "Prime".

## 1.3.1

- Side by side (two families on 120 columns), a source whose name contains a space (Abstract API, ProxyCheck) is no longer left out of the type and risk tables.
- The shared report image is now this text report itself: the same lines, columns, words and colours as the terminal.

## 1.3.0

- **One report on one screen.** On a terminal of 120 columns, IPv4 and IPv6 stand side by side; on a narrower one they follow each other. The order follows the website's result: IP score, basics (ASN, operator, IP property, AS number, ASN traffic, registration and use), multi-source IP types, multi-source IP risk, AI and streaming, outbound port 25. The report link is now at the top.
- **The website's colours.** Types, properties and platform results are solid labels with white text, as on the result page and in Professional Check. Risk values carry their level (low, medium, high risk).
- **More platforms.** Grok, HBO and Paramount+ join ChatGPT, Claude, Gemini, Netflix, Disney+, YouTube, Amazon Prime, TikTok and Reddit. Prime Video now reports a region where the service is restricted as blocked instead of a failed check.
- **IPv6 told apart.** A platform with no IPv6 address is left out of IPv6 results instead of showing as failed or blocked, so a blocked result always means the platform refused this IP.
- **Mail providers.** Where outbound port 25 is open, the servers of twelve mail providers (Gmail, Outlook, Yahoo, iCloud, QQ, Mail.ru, AOL, GMX, Mail.com, 163, Sohu, Sina) are looked up over Cloudflare DNS-over-HTTPS and tried on port 25, all at once.
- Reports use the `cli-report/2` contract (twelve platforms and the mail results); 1.2 clients keep using `cli-report/1`.

## 1.2.1

- Quick types follow the website: BIZ (business), EDU (education) and GOV (government) badges beside ISP and IDC, and the Business, Education and Government IP properties. EDU and GOV are blue; BIZ is yellow.
- The type words come from the server (`quickType_` and `proType_` labels), so a type the site adds later shows without a new client. With an older server, the raw type is shown.

## 1.2.0

- Five sections: basics with ASN traffic and registry; multi-source types; combined risk scores and seven factors; horizontal AI and streaming tables; outbound port 25. Long values wrap without truncation at 80 and 120 columns; a platform table too wide for the terminal splits into two. Chinese output names the client 命令行.
- IPv4 hides its last two octets; IPv6 keeps three groups and hides five. This also applies to JSON, files and differing-exit notices. `-f` shows complete addresses, network range/name and a system-DNS PTR result. Full-result links are removed.
- Report creation is on by default, using only the `cli-report/1` contract; reports last 30 days. `-p` and `-j` skip creation. Report failures leave the printed results and exit code intact.
- Each reachable IP family gets its own local checks. Terminal progress names each platform and clears the line; non-TTY, `-j` and `-o` never print progress.
- Port 25 resolves the mail server first and tests the current Bash's network-redirection support. Refusal, connection timeout, missing greeting and a non-220 greeting are unavailable; inability to initiate the test is failed. Connection and greeting each get five seconds.
- macOS `/bin/bash` 3.2: a family whose request arrived over the other family no longer runs local checks.
- Disney+: the legacy devices/token exchange intermittently rejected a newly issued assertion with HTTP 400 `invalid_grant` / `invalid-token`. One GraphQL `registerDevice` request now reads the session's country and support flag directly; its fixed browser description carries no machine details. The direct contract was verified against real responses.

## 1.1.1

Gemini and YouTube Premium checks, and the score's grade word.

- Gemini: Google now serves pages with and without the old experiment flags in every region, so the page alone no longer tells. The check asks NotebookLM over the same IP family without following its redirect: `location=unsupported` is unavailable, a redirect to notebook.google.com is available. A region Google restricts (AFG, CHN, RUS, BLR, CUB, IRN, PRK, SYR) stated on the page is unavailable before anything else, a Google sorry page is a failed check, HTTP 403 or 451 is unavailable, and the old flags remain a fallback. The region is shown when the page states exactly one.
- YouTube Premium: available only when the page carries the purchase button or offer cards (`premiumPurchaseButtonRenderer`, `lpOfferCardViewModel`), with the region shown when the page states exactly one; the not-available notice (country or region) and a redirect to google.cn are unavailable; a consent or sign-in page is a failed check. The page is requested with `?hl=en`.
- The IPLense score carries its grade word (Excellent, Good, Low), as on the result page, so a higher score does not read like a higher risk value. The self-check sends these three words; every key earlier clients read is unchanged.

## 1.1.0

Output redesign.

- A report with a bordered header (the IPs, the version and when the result was made) and numbered sections: basics, multi-source IP types, risk scores, risk factors, AI and streaming, outbound port 25; links to the full result and the CLI page at the end.
- Types, levels and check results are coloured labels, and the IPLense score and purity risk value have a 20-cell scale, all in the website's colours mapped to the 16 basic ANSI colours (README "Colours").
- Each source's risk value stands side by side with the others when they fit on one line.
- `-l cn` is the same as `-l zh`.
- The self-check sends five more words (section titles, registration region, IP property); every key 1.0.0 reads is unchanged, so 1.0.0 keeps working.

## 1.0.0

First release.

- Self-check of this machine's public IP over IPv4 and IPv6 (`/cli/v1/self`, schema `cli-self/1`): ASN, operator, location, IPLense score, purity risk value, network type, and each data source's location, types, risk value and risk factors.
- Local checks: ChatGPT and Claude regions against their official lists; Gemini, Netflix, Disney+, YouTube Premium, TikTok, Prime Video and Reddit; outbound port 25.
- Chinese and English output, 80–120 columns, colour only on terminals (`NO_COLOR` honoured), JSON with `-j`, saving with `-o`.
- A request a proxy carries out over the other IP family is reported as such (`X-IPLense-Family`) instead of repeating the other family's result, and is not counted against the limits.
- When the platforms leave through a different exit than the IP checked above (split routing), the local checks name that exit.
- Needs bash 3.2+ and curl; no root, no temporary files.
