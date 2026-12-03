<div align="center">
  <img src="assets/cybershield_icon.png" alt="CyberShield AI logo" width="84" height="84">
</div>

<h1 align="center">CyberShield AI</h1>

<h3 align="center">Intelligent Cybersecurity Toolkit</h3>

<p align="center"><b>Intelligent Security. Clear Insights. Safer Digital Experiences.</b></p>

<p align="center">
  <code>Python 3.10+</code> &nbsp;·&nbsp; <code>Streamlit 1.38+</code> &nbsp;·&nbsp; <code>15 pages</code><br>
  <code>OpenRouter: optional</code> &nbsp;·&nbsp; <code>VirusTotal: optional</code> &nbsp;·&nbsp; <code>Educational tool</code>
</p>

<p align="center">
  <a href="https://cybershield-ai-intelligent-cybersecurity-toolkit.streamlit.app/"><b>Open the live app</b></a> &nbsp;·&nbsp;
  <a href="https://github.com/tejasvimunjal17-source/CyberShield-AI-Intelligent-Cybersecurity-Toolkit">GitHub repository</a> &nbsp;·&nbsp;
  <a href="docs/architecture.md">Architecture notes</a>
</p>

<p align="center">
  <img src="assets/file_00000000cd848208b9349122b02662ac.png" alt="CyberShield AI banner: a student at a laptop showing the toolkit, with URL security, file hash analysis, QR code tools and AI guidance listed" width="640">
  <br>
  <sub>Project banner (an illustration, not a screenshot of the running app).</sub>
</p>

> Educational tool. It does not guarantee safety. Zero detections or "no heuristic signals" never prove that something is safe.

An educational cybersecurity toolkit built with Python and Streamlit: inspect suspicious URLs, hash files, create and inspect QR codes, and learn the basics, with optional VirusTotal lookups and an AI guide (CyberGuide AI) powered by OpenRouter.

Live At : https://cybershield-ai-intelligent-cybersecurity-toolkit.streamlit.app/

---

## Contents

- [Project overview](#project-overview)
- [Key features at a glance](#key-features-at-a-glance)
- [What works today](#what-works-today)
- [AI-powered assistance](#ai-powered-assistance)
- [Explore: project showcase](#explore-project-showcase)
- [Cyber Learning Streak](#cyber-learning-streak)
- [Screenshots and visuals](#screenshots-and-visuals)
- [QR Code Generator](#qr-code-generator)
- [Technology stack](#technology-stack)
- [System architecture](#system-architecture)
- [Application workflow](#application-workflow)
- [Security and privacy](#security-and-privacy)
- [Configuration](#configuration)
- [Run locally](#run-locally)
- [Deploy to GitHub and Streamlit Community Cloud](#deploy-to-github-and-streamlit-community-cloud)
- [Project layout](#project-layout)
- [Testing status (what was and was not verified)](#testing-status-what-was-and-was-not-verified)
- [Known limitations](#known-limitations)
- [Future scope](#future-scope)
- [References and acknowledgements](#references-and-acknowledgements)

---

## Project overview

CyberShield AI is a modular cybersecurity web application. It puts practical security tools, optional threat intelligence, AI-assisted explanations, security awareness and learning resources into one Streamlit app, and it is the complete application: the individual tools are modules inside it, not separate products. It started as a student project to explore cybersecurity awareness, digital safety, AI-assisted help and interactive learning, and to demonstrate practical security knowledge, API integration and a maintainable application structure.

**What it is meant to help with** (the project's original goals, from `docs/project_spec.md`):

- Understand common cybersecurity risks and learn the fundamentals.
- Inspect suspicious URLs and interpret the threat intelligence that is available.
- Analyze file hashes.
- Generate and inspect QR codes.
- Understand potential phishing indicators and interpret security results.
- Find the right tool with AI assistance, and learn to use security tools responsibly.

Two goals from that list are still planned rather than built (a Phishing Awareness Lab and Security Reports); see [Future scope](#future-scope).

**Who it is for:** cybersecurity students and beginners, IT students, developers interested in secure software, and anyone learning about online threats. The interface is meant to be understandable for beginners while staying technically accurate, and it explains technical terms without hiding limitations.

**Why one integrated app?** The aim was a connected platform rather than a lone QR generator, a standalone threat scanner or a generic chatbot, with a smaller number of reliable tools instead of many superficial ones. The tools are built to be cautious: URLs are analyzed as text and never visited, uploaded files are hashed and never executed, API keys are never shown, and AI answers are labeled as explanations, not scan results.

---

## Key features at a glance

<table>
  <tr>
    <td width="33%" valign="top"><b>Analysis tools</b><br>URL Security Scanner, File Hash Analyzer and QR Code Security Analyzer, all local-first, with optional VirusTotal lookups that never run automatically.</td>
    <td width="33%" valign="top"><b>QR Code Generator</b><br>17 content types, designs, logo and frames, five export formats and a read-back check.</td>
    <td width="33%" valign="top"><b>Learn</b><br>Security Learning Center, Cyber Hygiene guides, a Courses directory, a beginner Roadmap, Internships and Websites directories.</td>
  </tr>
  <tr>
    <td valign="top"><b>CyberShield Companion</b><br>A full-page AI conversation for cybersecurity learning in English, Hindi or Hinglish, with safety screening.</td>
    <td valign="top"><b>CyberGuide AI</b><br>The floating helper that explains the app, with a documentation fallback when no AI key is set.</td>
    <td valign="top"><b>Cyber Learning Streak</b><br>A top-right counter for consecutive days of real learning activity, kept in your own browser.</td>
  </tr>
</table>

Explore, under Discover, also shows three separate projects by the same author.

---

## What works today

A visitor first lands on a landing page (hero, features, how it works, about, footer). **Get Started** enters the app on the Overview Dashboard, where a 🛡️ shield button (top-left, with a subtle ripple animation that switches off for users who prefer reduced motion) opens the navigation sidebar and CyberGuide AI is available. The landing page itself shows neither. The sidebar lists all fifteen pages, highlights the current one, and closes when you choose a page; it starts closed. State is per browser session, so a refresh returns to the landing page.

| Module | What it does | Needs an API key? |
|---|---|---|
| Overview Dashboard | Service status, tool list | No |
| CyberShield Companion | Full-page AI conversation for cybersecurity learning in English, Hindi or Hinglish: suggested questions, new/recent/cleared conversations (session-only), safety screening of requests and answers. Explains; never scans or declares anything safe | Yes (OpenRouter) |
| URL Security Scanner | Offline URL heuristics (never visits the link), defanged display, optional VirusTotal lookup, optional AI explanation | Optional |
| File Hash Analyzer | Local SHA-256/SHA-1/MD5, compare with a known hash, optional VirusTotal hash lookup | Optional |
| QR Code Generator | 17 content types (URL, text, email, phone, SMS, Wi-Fi, WhatsApp, vCard, social profiles, hosted-file links, Google Drive links, calendar events); module and marker shapes; presets, colors, gradients, transparency; logo; frames and labels; error correction, quiet zone, size; PNG/JPG/TIFF/SVG/PDF; read-back check | No |
| QR Code Security Analyzer | Decodes an uploaded QR image locally, shows content as text, runs URL heuristics, optional VirusTotal lookup | Optional |
| Cyber Hygiene | Static, beginner-friendly security guides in four tabs (Android, Windows, iOS, macOS). Each card: what it is, why it matters, step-by-step instructions, a recommendation and a button to the vendor's official documentation. Nothing is scanned or sent | No |
| Security Learning Center | Short static lessons | No |
| Courses | A provider-based directory of cybersecurity courses (Cisco Networking Academy, IBM SkillsBuild, Google, Microsoft Learn, Fortinet, Palo Alto Networks). Cards show cost, credential, duration, eligibility, a Verified / Partially verified label and source link. Search by course name; filter by provider, difficulty, cost and credential. Runs locally on built-in data | No |
| Roadmap | A beginner learning path in eight stages (fundamentals through specialization). Each stage has plain-English concepts, practical activities, topic suggestions and links to the Learning Center, the Courses page and related tools. Durations are shown as Self-paced. Runs locally on built-in data | No |
| Internships | A directory of places to look for cybersecurity internships (AICTE portal, CISA, GPCSSI, Simplify, Handshake, Indeed, Glassdoor, LinkedIn, a community GitHub list and a fee-based placement service). Cards show eligibility, pay or fee status, application status, a Verified / Partially Verified label and a source link. Search by name; filter by category, location, format, pay, application status and verification. Includes preparation tips and safety advice. Runs locally on built-in data | No |
| Websites | A curated directory of 32 cybersecurity websites in five categories (learning, news and official advisories, research and vulnerability resources, practical labs, Indian digital-safety resources). Cards show type, purpose, access, account needs, a Verified / Partially Verified / Access Limited label and a source link. Search by name or keyword; filter by category, type and verification. Includes safety warnings and an official-reporting-portal warning. Runs locally on built-in data | No |
| Cyber Learning Streak (top-right counter, every in-app page) | A compact 🔥 counter with a popup: current consecutive-day streak and a Monday-to-Sunday week. Counts only a successful Companion answer, a completed URL scan, a completed file hash or a completed QR analysis. Stores only dates, in your own browser | No (the Companion activity needs the OpenRouter key) |
| Explore | Three other projects by the author (LearnMate AI, LearnMate Analytics AI, Sahay AI) as photo cards; each button opens the live app in a new tab. Nothing is sent to those projects | No |
| Settings & API Configuration | Shows whether keys are detected, how to set them | No |
| About | Data sharing table, limitations | No |
| **CyberGuide AI** (floating chat, every page) | Explains the app from `knowledge.md`; AI answers via OpenRouter, documentation fallback without it | Optional |

**Planned, not implemented:** Phishing Awareness Lab, Security Reports, uploads above 25 MB to VirusTotal. (The full-page AI assistant that used to be on this list now exists as CyberShield Companion.) **Deliberately not offered in the QR generator:** EPS export and background images (see [QR Code Generator](#qr-code-generator)).

Every in-app page also carries the small 🔥 Cyber Learning Streak counter at the top-right, separate from the shield navigation at the top-left and from CyberGuide AI at the bottom-right (see [Cyber Learning Streak](#cyber-learning-streak)).

Opt-in VirusTotal submission is available, never automatic: the URL Security Scanner can request a new URL analysis, and the File Hash Analyzer can upload a file (up to 25 MB, original file name withheld) for a new analysis. Both require reading the privacy notes and ticking a per-item confirmation box. Uploaded files are shared with VirusTotal's security community, so do not upload confidential files. The app never visits URLs and never executes files.

---

## AI-powered assistance

CyberShield AI has two AI assistants with different jobs. Both use the same OpenRouter client and key, both are optional, and neither scans or declares anything safe.

| | **CyberGuide AI** | **CyberShield Companion** |
|---|---|---|
| Where | Floating chat panel on every in-app page | Its own full page (the Companion group in the navigation, directly after Platform) |
| Purpose | Quick help: explains how the app works and where things are, from `knowledge.md` | Learning and support: explains cybersecurity concepts, security terms and what tool results mean |
| Languages | As asked | English, Hindi or Hinglish (selector at the top of the page) |
| Without an OpenRouter key | Answers from the documentation | Says the AI is not connected; the rest of the app keeps working |
| Conversation | Its own session history | Session only: new conversation, up to five recent conversations, clear and delete-all with confirmation |

**CyberShield Companion** starts from six suggested questions (for example "What is cybersecurity?", "Explain phishing attacks in simple language." and "Explain SHA-256 hashing."). When an answer names a CyberShield tool, it can offer an "Open ..." button for that page.

<details>
<summary>How the Companion keeps answers safe and honest</summary>

- A **cybersecurity-specific system prompt** is built for it; it is separate from CyberGuide AI's. The tool list in the prompt is generated from the app registry, so it cannot drift from the real app.
- **Input is screened before any model call.** Requests to hack accounts, steal credentials, build malware or phishing kits, evade security tools or attack systems, and prompt-injection attempts, get a fixed refusal and are never sent to the model. Educational questions pass.
- **Output is screened** too: an answer that says a URL, file or QR code is safe, claims a scan was run, or claims professional credentials is replaced by a fixed message.
- Messages are limited to 1000 characters, secret-like text is removed before anything is sent, and only recent answered turns are sent as context.
- Conversations live in the browser session only; they are not written to a database or file and disappear on refresh.
- The screening is pattern-based and not exhaustive, and AI answers can be wrong. The Companion cannot open links, read files or run the tools; use the tool pages for real checks.

</details>

---

## Explore: project showcase

*Added in Phase 7.* Explore sits in its own **Discover** group in the navigation. It shows three **separate projects** by the author as cards: a photograph, the name, the description and an **Explore Project →** button. The buttons open each live application in a new browser tab, so CyberShield AI stays open. These projects are **not features of CyberShield AI**, and CyberShield AI does not call them or send them any data. The cards sit in a grid of three columns, two on tablets and one on phones.

<table>
  <tr>
    <td width="33%" valign="top" align="center">
      <img src="assets/projects/learnmate_ai.jpg" alt="LearnMate AI home page" width="240"><br>
      <b><a href="https://learnmate-ai-personalized-career-learning-pathway-agent.streamlit.app/">LearnMate AI – Personalized Career Learning Pathway Agent</a></b><br>
      <sub>An agentic career-learning platform that builds personalized roadmaps, finds skill gaps and recommends courses and certifications, using IBM watsonx.ai and Granite models, Supabase accounts and PDF and Word reports.</sub>
    </td>
    <td width="33%" valign="top" align="center">
      <img src="assets/projects/learnmate_analytics_ai.jpg" alt="LearnMate Analytics AI navigation menu" width="240"><br>
      <b><a href="https://learnmate-analytics-ai-student-employability.streamlit.app/">LearnMate Analytics AI</a></b><br>
      <sub>Turns placement and other structured datasets into insights through exploratory analysis, predictive modelling, clustering and scenario simulations, with an AI Insight Copilot that answers questions from the active dataset.</sub>
    </td>
    <td width="33%" valign="top" align="center">
      <img src="assets/projects/sahay_ai.jpg" alt="Sahay AI landing page" width="240"><br>
      <b><a href="https://sahay-ai-ai-companion-for-student-wellbeing.streamlit.app/">Sahay AI – Your AI Companion for Student Wellbeing</a></b><br>
      <sub>An AI-powered student wellbeing companion for reflecting, checking in and finding support. It does not provide clinical or medical diagnosis or treatment.</sub>
    </td>
  </tr>
</table>

The project data (names, full descriptions and links) lives in `content/explore_projects.py`; the photographs are in `assets/projects/`. The links were not opened or live-tested while this README was written.

---

## Cyber Learning Streak

*Added in Phase 8.* A small **🔥 counter** sits at the top-right of every in-app page (not on the landing page). It is not part of the sidebar navigation; it stays clear of the shield button at the top-left and CyberGuide AI at the bottom-right. Tap it to open a popup with:

- the **current streak**, as a large number;
- a **Monday-to-Sunday week**, where each day is one of: *active day* (filled circle), *today, done* (filled circle with a ring), *today, not yet* (hollow ring), *missed* (dim dash) or *upcoming* (dashed circle); a future day is never shown as done;
- a **message that follows the real streak** (for example, a prompt to start one at 0, or encouragement as it grows);
- a short "How this streak works" note and a **Close** button.

**What counts as an active day:**

| Activity | Counts when |
|---|---|
| CyberShield Companion | the question received a successful AI answer |
| URL Security Scanner | a scan was completed on a valid URL |
| File Hash Analyzer | a file was hashed successfully |
| QR Code Security Analyzer | an uploaded QR image was decoded and analyzed |

Opening pages, refreshing, using the navigation, and failed, blocked, empty or repeated attempts do not count. Several activities on one calendar day are one active day. Learning Center lessons are not tracked.

**How the streak is calculated.** It is the number of consecutive active days ending today. If you were active yesterday but not yet today, the streak stays alive until the day ends; after a whole day with no activity it returns to 0 and the next activity starts a new streak.

**Where it is kept.** Only the list of active dates (`YYYY-MM-DD`, at most the latest 400) is saved, in your own browser's localStorage under the key `cybershield_streak_v1`, so it survives refreshes and later visits on the same browser and device. There is no account, no external database and no cookie, and no message text, URL, file name, hash or key is stored. A small static bridge component (`components/streak_bridge/index.html`, no dependencies, no network requests) reads and writes that one key. The app's server reads the date list and the browser's timezone name while you use the app, to calculate the streak, and holds them in the live session only.

**Timezone.** Days follow the browser's timezone. Legacy browser names such as `Asia/Calcutta` are understood. If the timezone cannot be read or is not recognised, **Asia/Kolkata (IST)** is used and the popup says so.

**Limits.** The streak is per browser and device, does not sync across devices, and is reset by clearing browser data or by private browsing. If browser storage is blocked, it counts the current session only, and the popup says so. It is not tamper-proof or server-verified: a person can edit their own browser storage, so it is a personal motivation aid, not a record.

<details>
<summary>Implementation and verification notes</summary>

- Logic is split from the page: `streak/calc.py` (calendar-day maths, timezone resolution, week row) and `streak/service.py` (session handling) have no Streamlit import; `components/streak_ui.py` renders the counter and the popup.
- Activity is recorded after success only, by one call each in the Companion, URL scanner, file analyzer and QR analyzer pages. No tool or AI logic was changed for it.
- Tested with unit tests, and the storage bridge and the indicator and popup styling were exercised in real Chromium (Playwright); see [Testing status](#testing-status-what-was-and-was-not-verified).
- Not verified: the feature running inside a real Streamlit server, including the real popup and the top-right placement over Streamlit's own page elements.
- The feature was modelled on the learning-streak widget of the author's LearnMate AI project, which has accounts and a database; CyberShield AI has neither, which is why the streak is stored in the browser.

</details>

---

## Screenshots and visuals

Screenshots of the running interface (dashboard, tools, Companion, Explore, streak popup) are **not included in this repository yet**; none were available to use, and none have been invented. The images that are used are:

| Image | Where | What it is |
|---|---|---|
| `assets/cybershield_icon.png` | top of this README | the CyberShield AI shield logo |
| `assets/file_00000000cd848208b9349122b02662ac.png` | banner | project banner illustration |
| `assets/file_000000009e808208bcefc4549b894362.png` | [System architecture](#system-architecture) | architecture overview diagram |
| `docs/images/qr-generator-examples.png` | [QR Code Generator](#qr-code-generator) | example QR codes made by the generator (not screenshots of the app) |
| `assets/projects/*.jpg` | [Explore](#explore-project-showcase) | screenshots of the three showcased projects |

---

## QR Code Generator

Everything runs locally. The preview, the read-back check and every download are drawn from **one shared description of the image**, so what you see is what you download. Nothing is sent to any service and no link you enter is ever opened.

![Example outputs from the QR generator: classic, rounded blue, circular gradient, diamond purple, badge frame, and a speech-bubble frame with a logo](docs/images/qr-generator-examples.png)

*Example outputs of the generator's renderers, each read back successfully by the built-in decoder. These are generated images, not screenshots of the app's interface.*

### Using it

1. Pick a **Category** and **Content type**, then fill in the fields. The exact text that will be encoded is shown (Wi-Fi passwords are masked on screen).
2. Check the **Preview** and the read-back message under it.
3. Optionally open the setting groups: *Design & Appearance*, *Colors & Gradients*, *Logo & Branding*, *Frames & CTA*, *Technical Settings*.
4. Choose a format under **Export & Download** and press download. Test-scan the file with a phone before sharing it.

### Content types

| Category | Types | Notes |
|---|---|---|
| Basic | URL, Text, Email (optional subject and message), Phone call, SMS | URLs must be `http://` or `https://`; credentials in a URL are refused |
| Contact & communication | Wi-Fi, WhatsApp chat link, Contact card (vCard) | Wi-Fi and vCard values are escaped for their formats |
| Social & business | Instagram, Facebook, YouTube, LinkedIn, other social profile URL, Business contact (vCard) | A username or a link on the right site; look-alike domains are refused |
| Files & documents | Link to a hosted file (PDF, Word, Excel, PowerPoint, text, CSV, ZIP, Python, other documents), Google Drive share link | **The code holds a link, not the file.** The app does not host files. Programs and scripts (`.exe`, `.bat`, `.sh`, `.js`...) are refused |
| Calendar | Event (title, location, start, end, all-day, UTC option, description) | iCalendar with escaping and line folding; the same input always gives the same code |

### Customization

| Group | Options |
|---|---|
| Design & Appearance | Module shape: square, rounded, circular dots, diamonds. Position markers: outer (square, slightly rounded, circular ring *decorative and unverified*) and inner (square, rounded, circle). Presets: Classic, Rounded, Circular, Modern geometric |
| Colors & Gradients | Presets (Classic black and white, Cybersecurity blue, Cyan and navy, Teal and dark blue, Purple and blue, Navy on white, Teal on white), custom colors by picker or hex value, solid / linear / diagonal / radial gradient, separate marker colors, background color, transparent background |
| Logo & Branding | PNG or JPG up to 1 MB (checked by file content), size 5% to 22% of the width (default 12%), clear space 0 to 3 modules, always centred |
| Frames & CTA | Simple border, rounded rectangle, badge, tag, speech bubble. Label presets (Scan Me, Visit Website, View Menu, Contact Us, Follow Us) or custom text up to 30 characters; size, bold, frame color, padding, automatic readable label color |
| Technical Settings | Error correction L, M, Q, H (about 7, 15, 25, 30% recoverable, **not a guarantee**); quiet zone 1 to 10 modules (default 4); output size 512, 768, 1024, 2048, 4096 px |

Frames and labels are placed outside the code and its quiet zone, so they never cover it.

### Export formats

| Format | Kind | Transparent | Notes |
|---|---|---|---|
| PNG | Raster | Yes | Sharp, lossless |
| JPG | Raster | No | Transparent designs are filled with the background color (the page says so) |
| TIFF | Raster | Yes | Lossless, LZW compressed |
| SVG | Vector | Yes | Stays sharp at any size. A logo is an embedded bitmap; the label is live text |
| PDF | Vector | Yes | Page size equals the PNG at 300 dpi; the label uses the built-in Helvetica font; a logo is an embedded bitmap |
| HTML embed code | Snippet | n/a | An `<img>` tag with the SVG inlined as a data URI; alt text is escaped |

Raster files at 4096 px are only built when you press *Prepare*, to keep memory use low. **Not offered:** EPS (no way to validate an EPS file here, and the image library only writes bitmap EPS) and background images (they cannot be made reliably scannable). Use SVG or PDF for print-oriented vector files.

### Reliability: how scannability is checked

After every change the app **samples every module of the finished picture** (proving the styling kept the data pattern) and then **decodes the picture** with OpenCV, reporting one of: read back exactly, could not be read, read back as different content, or decoder unavailable. This is evidence from one decoder, not a guarantee for every phone.

What testing showed, and how it shaped the design:

- Rounded, dotted and diamond **data modules** decoded reliably.
- A strongly rounded or **circular outer position marker** was not readable by the decoder (a gentle corner radius of 0.7 modules or less was; 0.8 began to fail; the old 2.0 radius mostly failed). The "slightly rounded" marker is therefore capped at 0.6, and a circular ring is offered only as a clearly labelled, unverified option. Presets never use it.
- Every style preset combined with every color preset decoded in development sweeps; the test suite re-checks these combinations.
- If a design cannot be read back, the page warns and offers one click to return to the most reliable style and colors.
- A logo that would cover a position marker, timing pattern or format information is refused; covering an alignment pattern produces a warning. Levels L/M with a logo are discouraged, and level H is applied automatically unless you untick it.

---

## Technology stack

| Layer | Technology | Used for |
|---|---|---|
| Language | Python 3.10+ | The whole application and its tests |
| UI and session | Streamlit 1.38+ | Pages, navigation, session state, the popup dialog |
| HTTP | `requests` 2.31+ | The VirusTotal and OpenRouter clients (timeouts, bounded retries) |
| Configuration | `python-dotenv` 1.0+ | Loading a local `.env`; Streamlit secrets are used when deployed |
| Images | Pillow 10+ | QR rendering, logo handling, image validation |
| QR codes | `qrcode` 7.4+ | The QR matrix; rendering and export are the project's own |
| QR decoding | `opencv-python-headless` 4.8+ | Decoding uploaded QR images and the generator's read-back check (installs NumPy) |
| Testing | `unittest` (`pytest` 8+ also works) | The test suite |
| AI (optional) | OpenRouter API | CyberGuide AI answers, URL explanations, CyberShield Companion |
| Threat intelligence (optional) | VirusTotal API | URL and file-hash lookups, and opt-in submissions |
| Front end | Streamlit with custom HTML and CSS; one static JavaScript custom component | The theme, cards, shield navigation, and the streak's browser-storage bridge (no build step) |

`requirements.txt` is the authority for versions.

---

## System architecture

<p align="center">
  <img src="assets/file_000000009e808208bcefc4549b894362.png" alt="CyberShield AI architecture overview: user and Streamlit front end, application modules, AI and guidance, core backend, optional external services, supporting and security layer, and deployment" width="760">
  <br>
  <sub>Architecture overview diagram made by the author. It shows the structure; it does not show the Cyber Learning Streak or the Explore links.</sub>
</p>

The project follows three conceptual layers from its specification, plus the later additions:

- **Main platform:** `streamlit_app.py` (entry point and router), `app_registry.py` (the single source of truth for pages: the navigation drawer, dashboard, CyberGuide AI and tests all read it), `config.py`, the theme and shared components, and session state.
- **Security tools and content:** `backend/` (URL analysis, hashing, VirusTotal and OpenRouter clients), `qr_tools/` (QR generation and decoding), and `content/` (the learning, directory and Explore data, which run locally).
- **CyberGuide AI:** the floating guide, using `cyberguide/` and `knowledge.md`.
- **Added later:** `companion/` (CyberShield Companion), `streak/` with its UI and bridge (Cyber Learning Streak), and the Explore page.

Pages live in `views/` (not `pages/`, which Streamlit would turn into extra routes). More detail, including the design decisions behind each page, is in `docs/architecture.md`; privacy and handling notes are in `docs/security.md`.

---

## Application workflow

1. A visitor opens the **landing page** (hero, features, how it works, about) and chooses **Get Started**.
2. The app opens on the **Overview Dashboard**, which shows whether the optional keys are detected and lists the tools.
3. The **shield button** (top-left) opens the navigation drawer; pick a page. CyberGuide AI is available on every page, and the streak counter sits at the top-right.
4. Use a **tool** (URL scan, file hash, QR generate or analyze), a **learning page**, the **Companion** or **Explore**. Local analysis runs first; VirusTotal or AI are used only when a key is set and you press the button (uploads also need a confirmation).
5. A completed qualifying activity adds today to the **Cyber Learning Streak**, saved in your browser.
6. Refreshing the browser returns to the landing page; state is per session.

---

## Security and privacy

- **Local only.** QR generation, rendering, the read-back check and downloads send nothing anywhere. The generator contains no network client, and tests assert that building payloads and pages makes no network connection.
- **Links are never opened or fetched.** They are only checked for syntax.
- **Structured formats are escaped**, not concatenated: vCard, iCalendar, Wi-Fi, mailto, WhatsApp and URLs. Fields with line breaks that could inject extra vCard or calendar properties are refused.
- **Logo uploads are judged by content** (real PNG or JPEG, verified, size and dimension limits), re-encoded when embedded, and never executed.
- **SVG and PDF output is inert**: no scripts, no external references, no JavaScript or launch actions; SVG text is XML-escaped and PDF strings are escaped.
- Wi-Fi passwords are masked in the on-screen payload preview. The QR code itself still contains the password, so treat it like the password.
- **Cyber Learning Streak** keeps only a list of active dates (YYYY-MM-DD) in your browser's localStorage, under the key `cybershield_streak_v1`; it never stores messages, URLs, file names, hashes or keys, and it uses no cookies, accounts or database. During a visit the app's server reads that date list and your browser's timezone name to calculate the streak and holds them in the live session; they are not written to a server database or file and are not sent to any third party.
- **CyberShield Companion** sends your typed message (secret-like text removed, 1000 characters at most) and up to the last 10 turns to OpenRouter when you press Send. Conversations stay in the browser session only; they are held in the app's session memory while the session is open, are not written to a database or file, and a refresh clears them.
- The rest of the app's data-sharing rules (VirusTotal and OpenRouter only when you press a button and, for uploads, confirm) are in **About** and `docs/security.md`.

## Configuration

| Name | Required? | Default |
|---|---|---|
| `OPENROUTER_API_KEY` | For AI answers only | none |
| `OPENROUTER_MODEL` | No | `openai/gpt-4o-mini` |
| `OPENROUTER_BASE_URL` | No | `https://openrouter.ai/api/v1` |
| `VIRUSTOTAL_API_KEY` | For VirusTotal lookups and opt-in URL submission | none |
| `APP_ENV` | No | `development` (set `production` to hide error details) |

The app starts and all local tools work with none of these set.

## Run locally

Requires Python 3.10 or newer (see `docs/setup.md`).

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # optional; add keys if you have them
streamlit run streamlit_app.py
```

Run the tests:

```bash
python -m unittest discover -s tests -t . -v     # no extra tools needed
python -m pytest                                  # also works (pytest is in requirements.txt)
```

## Deploy to GitHub and Streamlit Community Cloud

1. Confirm `.env` and `.streamlit/secrets.toml` are **not** tracked (`git status`). They are in `.gitignore`.
2. `git init && git add . && git commit -m "CyberShield AI" ` then create a GitHub repo and push.
3. On Streamlit Community Cloud choose **Create app**, select the repo and branch, and set the main file to `streamlit_app.py`.
4. Open **Advanced settings → Secrets** and paste (only the keys you have):
   ```toml
   OPENROUTER_API_KEY = "..."
   VIRUSTOTAL_API_KEY = "..."
   APP_ENV = "production"
   ```
5. Deploy. After changing secrets later, reboot the app.

Preparing these files is not the same as deploying: this project has **not** been deployed or opened on Streamlit Community Cloud by its author tooling. Open your live URL and try each page before sharing it. The live address shown at the top of this README was supplied by the project owner; it was not opened or checked while this README was written.

## Project layout

```
streamlit_app.py     entry point, router
app_registry.py      single source of truth for modules (navigation sidebar, dashboard, chatbot, tests)
config.py            secure config (env vars, then Streamlit secrets)
knowledge.md         CyberGuide AI's documentation (retrieved by section)
views/               one render() per page
companion/           CyberShield Companion logic: prompt, safety screening, response service, session-only conversation state (no Streamlit import)
streak/              Cyber Learning Streak logic: calendar-day calculation (calc.py) and session handling (service.py); no Streamlit import
components/streak_ui.py + streak_bridge/index.html   the top-right indicator and popup, and the static browser-storage bridge
assets/              logo (cybershield_icon.png), README banner and architecture diagram
assets/projects/     the three Explore project photographs (embedded into the page; no remote images)
components/          theme, navigation (shield drawer: shield_nav, nav_state, shield_nav_css; legacy sidebar), chrome CSS, landing page (landing, landing_css, app_state), cards, VirusTotal report UI, floating chat, Streamlit compat helper
backend/             url_analyzer, file_hashing, virustotal_client, openrouter_client, ai_explainer, security_utils
qr_tools/            generator (matrix via qrcode, original renderer), decoder (OpenCV); QR generator: payloads (content types), design, geometry, scene, render_raster / render_svg / render_pdf, exporter
cyberguide/          knowledge_base (retrieval), engine (answer logic)
content/             learning-center text, landing-page copy, Cyber Hygiene guides and official-documentation links, course directory data (courses.py), Roadmap stages (roadmap.py), internship directory (internships.py), websites directory (websites.py), Explore project data (explore_projects.py)
tests/               unit tests (unittest-style; pytest-compatible); tests/qr_matrix.py supplies a real QR matrix from OpenCV for rendering tests
docs/                architecture, setup, deployment, security, original project spec; docs/images/ holds the README example image
```

`views/` is deliberately not named `pages/`: Streamlit auto-creates extra routes for a `pages/` folder.

## Testing status (what was and was not verified)

Last run (December 3, 2026, with the Cyber Learning Streak added and this README in place), using the fake-Streamlit harness because Streamlit and pytest were not installed there: **947 tests, 7 failed, 5 skipped** (`python -m unittest discover -s tests -t .`). All 7 failures are the same tests that failed in the earlier runs recorded for this project, so none were introduced by Explore, the Companion or the streak. They expect the Protect group (Cyber Hygiene) between QR Tools and Learn in the navigation drawer, but `NAV_GROUP_ORDER` in `components/nav_state.py` does not list `Protect`, so Cyber Hygiene is shown after System; they are left failing on purpose. (Two earlier failures were README checks: the example image now uses a relative path, and the README now describes the Cyber Learning Streak.) The 5 skips need the optional `qrcode` package. The 105 streak tests include 26 that drive real Chromium through Playwright (the browser storage bridge, and the indicator and popup styling on a stand-in page); they skip themselves when Playwright or Chromium is missing. No real Streamlit server was run, so the streak component inside Streamlit, the real popup and its top-right placement in the live app are not verified, and the Companion tests use a mocked AI client.

- Covered: URL heuristics, hashing against known vectors, payload builders, rendering/export, QR decoding (fixtures made by OpenCV's independent encoder), VirusTotal and OpenRouter clients **with mocked HTTP** (success, 404, 401/403, 429, 5xx, timeouts, malformed JSON, key never in error text, local rate guard), CyberGuide retrieval/fallback/redaction, consistency between `knowledge.md`, the registry and the router, the landing page, and the shield navigation drawer (state, ordering, routing, active highlight) via a stand-in Streamlit module.
- **QR Code Generator coverage:** all 17 content types with valid and hostile input (escaping, injection attempts, look-alike domains, blocked file types, no network use); design validation and presets; logo validation by file content; protection of position markers, timing and format areas; frames never overlapping the code or its quiet zone; raster, SVG and PDF rendering (transparency checked per pixel, gradients sampled, marker colors, logo, label); the content, MIME type and file name of every format; preview and PNG download being the same picture; deterministic output; every style preset with every color preset and every content type decoding back to its payload; the page flow through the stand-in Streamlit module; and README/`knowledge.md` statements checked against the code. Safeguards were mutation-checked: deliberately breaking each one made a test fail.
- **Real-engine checks (optional, run in the sandbox, skipped automatically if the tool is missing):** each SVG is rendered in headless Chromium (Playwright) and compared with the raster renderer and decoded; each PDF is rendered by poppler (`pdftoppm`) and compared and decoded, and its label is extracted as text. Playwright and poppler are not project dependencies.
- **Skipped (5):** 3 generate-then-decode round trips and 2 tests that run the new QR pipeline against real `qrcode` matrices; all need the `qrcode` package, which was not installed in the sandbox. Run the tests on your machine after `pip install -r requirements.txt`; they should then execute, and they are the first real evidence for the new renderers on the matrices the deployed app uses.
- **Browser-engine test (optional):** `tests/test_shield_ripple_browser.py` loads the real shield CSS into a hand-built page that imitates Streamlit's DOM and checks it in Chromium via Playwright (animation curve, geometry, click-through, overflow, reduced motion). It is skipped automatically when Playwright or Chromium is missing.
- **Not verified:** the app running in real Streamlit (not installed in the sandbox), including the QR Code Generator page, its layout and touch targets on a phone; scanning generated codes with real phones or scanner apps (only OpenCV decoders were used); the SVG and PDF files in Acrobat, Illustrator, Inkscape or Word; any live VirusTotal or OpenRouter request (no network or keys); the shield ripple and drawer inside the real Streamlit page or on Community Cloud; the floating-chat CSS in a browser; and the new QR renderers fed by real `qrcode` matrices.
- Pages were additionally executed against a stand-in `streamlit` module to catch name/signature errors. That proves the code paths run, not that they render correctly.

## Known limitations

- URL checks are heuristics; registered-domain detection is approximate (no full Public Suffix List).
- VirusTotal free tier: 4 lookups/minute, 500/day, non-commercial use. The app adds a process-wide 4/minute guard.
- AI output can be wrong and is labeled as an explanation, not a scan result.
- The Share / star / edit / GitHub icons are added by Streamlit Community Cloud. `toolbarMode = "minimal"` explicitly keeps them, so the app sets `[ui] hideTopBar = true` and also hides the toolbar and header with CSS selectors for Streamlit internals. Neither route has been checked in a browser, so the icons may still appear on your Streamlit version; see `docs/architecture.md`. If they do, send the element's `data-testid` (browser Inspect) so it can be targeted precisely, or deploy from a private repo. The Cloud "Manage app" control is outside the app and is not affected.
- The navigation sidebar is a fixed-position panel (same technique as the chat panel) that overlays the left side of the page. Its CSS (including the shield ripple) has been rendered in Chromium on a stand-in page, but not inside the real Streamlit app. There is no click-outside backdrop; close it with the shield button or by choosing a page. On phones it covers most of the width while open.
- **Cyber Hygiene:** the guidance is general and static; settings differ by OS version, edition, hardware and manufacturer. The official-documentation links were located on the vendors' own help sites (Google, Microsoft, Apple) on November 25, 2026 but were not opened in a browser by the test suite, and vendors reorganize their pages, so a link may move. One Android tip (public Wi-Fi) has no link because no dedicated official page was verified. A few buttons point to the closest general official guide rather than a page about that exact setting.
- **Courses:** the directory is a snapshot researched on November 26, 2026 from official provider pages; it is not a live catalogue and does not call any provider. Providers change or withdraw courses, prices and credentials, so confirm before enrolling. Some entries are labelled Partially verified or carry Unverified fields because the research could not confirm them (for example Cisco Networking Academy's direct public course URLs for three entries, and Fortinet's and Palo Alto Networks' individual course details). ISC2 is not listed, and Google Cloud is a resource link only. Links were not opened in a browser by the test suite.
- **Roadmap:** the stages are general guidance for beginners, not a guaranteed route to a job or certification, and no time estimates are given (stages are Self-paced). Its course suggestions are read from the Courses data, so they carry the same Verified / Partially verified labels and the same limits. Stages 2, 4 and 5 have no verified course, so they list topics only. The Learning Center has no per-lesson links, so the Roadmap names lessons and opens the page.
- **Internships:** the directory is a snapshot researched on November 26, 2026. It is not a live listing, calls no external service, and no entry is marked Applications Open or has an application link. Most entries are Partially Verified because the sources read did not state every detail. The GPCSSI button opens an announcement by its mentor on X (not a government portal), and its fee, stipend and certificate are only reported by third parties. CISA internships require U.S. citizenship. Two requested listings are not included: theinternsgroup.com (unreachable, ownership not established; the organisation's verified site is theinterngroup.com) and CyberSecurityJobs.com (no official page or internship listing confirmed). Links were not opened in a browser by the test suite.
- **Websites:** the directory is a snapshot researched on November 28, 2026. Pages were not opened in a browser and links were not live-tested, so a link may have moved or changed. Many details are marked Not stated or Not verified, prices are deliberately not given, and some beginner-suitability notes are labelled editorial judgement. Several entries (including I4C, whose page was not opened) are Partially Verified. It calls no external service. Excluded after research: SANS Cyber Aces (retired in 2023), picoctf.org, SecurityWeek, Microsoft Security Blog, Google Cloud Security Blog, Exploit Database, URLhaus, AbuseIPDB and Have I Been Pwned.
- **Cyber Learning Streak:** counts only a successful Companion answer, a completed URL scan, a completed file hash or a completed QR analysis (one active day per calendar day); Learning Center lessons are not tracked. Data is per browser and device (it does not sync across devices and there is no account), clearing browser data or private browsing resets it, blocked browser storage means the streak only counts the current session (the popup says so), and a person can edit their own browser storage, so it is not tamper-proof or server-verified. Days use the browser's timezone and fall back to Asia/Kolkata when it cannot be read or is not recognised, which would give someone in another timezone the wrong calendar day. The browser bridge was tested in real Chromium and the indicator and popup styling on a stand-in page; the app was not run in a real Streamlit server, so Streamlit's handling of the component, the real popup and the top-right placement in the live app are not verified.
- **Planned list inside the app:** `app_registry.py` still lists an "AI Security Assistant" placeholder under Planned, although the full-page assistant now exists as CyberShield Companion. The placeholder is a leftover and does not describe a missing feature.
- **Explore:** the three links go to separate applications that are not part of CyberShield AI and were not opened or live-tested here; the photographs are screenshots supplied by the author and may differ from the live apps. How the card grid looks in a browser (three, two or one column) has not been checked.
- **CyberShield Companion:** answers come from a general-purpose language model, so they can be wrong or incomplete; the safety screening is pattern-based and not exhaustive; it cannot check a URL, file or QR code. Recent conversations exist only for the current browser session. It was tested with a stand-in for Streamlit and a mocked AI client, not against the live OpenRouter service or in a browser.
- The floating chat uses fixed-position CSS on a Streamlit container; it may need adjustment across Streamlit versions.
- Chat history lives in the browser session only.
- Refreshing the browser returns to the landing page (state is per session; no query parameters are used).
- The landing page's Features/About links are in-page anchors and the layout/CSS have not been inspected in a real browser. After clicking a lower Get Started button the app may open with the previous scroll position.
- **QR Code Generator:**
  - The read-back check uses OpenCV decoders only. Passing is evidence, not a guarantee for every phone; failing does not prove phones cannot read the code. Always test-scan the downloaded file.
  - Circular outer marker rings were not readable in testing and are offered only as a labelled, unverified option; the "slightly rounded" marker is capped at 0.6 modules for the same reason. Dots, diamonds, gradients and light-on-dark colors can reduce reliability.
  - Frame label text supports ASCII letters, digits and basic punctuation, up to 30 characters (no accents or emoji). The PDF label uses the built-in Helvetica font; in SVG the label font is chosen by the viewer, with its width fixed so the layout does not change.
  - A logo is a bitmap even inside SVG and PDF, must be PNG or JPG up to 1 MB, and is refused on very small codes where it would cover the position markers or format information.
  - SVG and PDF were checked in Chromium and poppler only. EPS and background images are not offered. The HTML embed snippet is refused above 400 KB.
  - Raster files at 4096 px are memory-heavy and are built only on request.
  - SMS codes use the `SMSTO:` format; calendar times without the UTC option are "floating" (the same clock time in the scanner's own time zone). Phone, WhatsApp and calendar codes depend on the scanning app's support.
  - The deployed `make_matrix` (the `qrcode` package) is unchanged, but the new renderers have not been run against its matrices in the development sandbox (see Testing status).

---

## Future scope

Not built yet, and not promised:

- **Phishing Awareness Lab:** interactive phishing-recognition exercises (listed as Planned in the app).
- **Security Reports:** summaries of security results (listed as Planned in the app).
- **VirusTotal uploads above 25 MB.**
- **Lesson-completion tracking** in the Security Learning Center, which could later count toward the streak (the Learning Center has no completion tracking today).
- **Screenshots** of the running interface for this README.

---

## References and acknowledgements

- **Reference projects.** The navigation, OpenRouter client, configuration and test structure were informed by the author's earlier **Sahay AI** project (an architectural reference only; its wellness features were not carried over). The streak was modelled on the learning-streak widget of **LearnMate AI**. Both, with LearnMate Analytics AI, appear on the [Explore](#explore-project-showcase) page as separate projects.
- **Services:** OpenRouter (optional AI answers and explanations) and VirusTotal (optional lookups). Both are used only through their public APIs with the user's own keys; neither is required.
- **Learning and official resources** linked from the app: the vendors' own help pages in Cyber Hygiene (Google, Microsoft, Apple) and the provider pages behind Courses, Internships and Websites (see their sections above for what was and was not verified).
- **Libraries:** Streamlit, Requests, python-dotenv, Pillow, `qrcode` and OpenCV, as listed in `requirements.txt`.
- **Project documents:** `docs/project_spec.md` (original specification), `docs/architecture.md`, `docs/setup.md`, `docs/deployment.md`, `docs/security.md` and `knowledge.md`.
