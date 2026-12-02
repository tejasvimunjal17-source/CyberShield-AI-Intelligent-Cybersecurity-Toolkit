# CyberShield AI: CyberGuide AI knowledge base

This file is the documentation CyberGuide AI retrieves from. It describes only what is implemented. Planned items are labeled "planned". Each "##" section is one retrievable topic. A "Page:" line names the page key CyberGuide can offer a button for.

## Application overview
CyberShield AI is an educational cybersecurity toolkit built with Python and Streamlit. It combines local security tools (URL heuristics, file hashing, QR generation and decoding) with two optional external services: VirusTotal for reputation lookups and OpenRouter for AI explanations and CyberGuide AI. The local tools work without any API key. A new visitor first sees a landing page and enters the app with the Get Started button. The app does not guarantee safety and is not a replacement for professional security software.
Page: dashboard

## Feature registry
Implemented modules: Overview Dashboard, CyberShield Companion, URL Security Scanner, File Hash Analyzer, QR Code Generator, QR Code Security Analyzer, Cyber Hygiene, Security Learning Center, Courses, Roadmap, Internships, Websites, Explore, Settings & API Configuration, About CyberShield AI.
Threat intelligence lookups (VirusTotal) are built into the URL Security Scanner, File Hash Analyzer and QR Code Security Analyzer. There is no separate Threat Intelligence page.
Planned, not available yet: AI Security Assistant (full page), Phishing Awareness Lab, Security Reports. CyberGuide AI, the floating chat, is available today.

## Navigation map
When you open the app you first see the landing page. Press Get Started to enter the application, which opens on the Overview Dashboard. Inside the application, use the 🛡️ shield button in the top-left corner of every page to open the navigation sidebar, and press it again to close it (the Overview Dashboard also has Open buttons for each tool). The sidebar groups pages as Platform (Overview Dashboard), Analysis (URL Security Scanner, File Hash Analyzer), QR Tools (QR Code Generator, QR Code Security Analyzer), Protect (Cyber Hygiene), Learn (Security Learning Center, Courses, Roadmap, Internships, Websites) and System (Settings & API Configuration, About CyberShield AI). See the topic "Navigation sidebar and shield button" for details. CyberGuide AI is the chat button in the bottom-right corner of every page.
Page: dashboard

## Navigation sidebar and shield button
Inside the application, a 🛡️ shield button sits fixed in the top-left corner of every page. Press it to open the navigation sidebar. Press the shield again to close it. The tooltip reads "Open navigation" or "Close navigation". A subtle ripple animation plays around the shield; it is switched off if your device is set to reduce motion, and it never changes how the button works.
The sidebar lists all fifteen pages with icons: Overview Dashboard, CyberShield Companion, URL Security Scanner, File Hash Analyzer, QR Code Generator, QR Code Security Analyzer, Cyber Hygiene, Security Learning Center, Courses, Roadmap, Internships, Websites, Explore, Settings & API Configuration, and About CyberShield AI. The page you are on is highlighted and its tooltip says "Current page".
To go to a page, open the sidebar and press its name. The sidebar then closes by itself. Opening or closing the sidebar never changes the page you are on, and your chat history and tool results are kept. Choosing the page you are already on is harmless.
The sidebar is a panel that overlays the left side of the page rather than pushing the content aside, and it starts closed. On narrow phone screens it covers most of the width, so close it with the shield button or by choosing a page. The sidebar and shield are not shown on the landing page. CyberGuide AI, the chat button in the bottom-right corner, is separate from the sidebar. Planned features such as the Phishing Awareness Lab are not listed because they are not available yet.
Page: dashboard

## Landing page and entering the app
The landing page is the first screen for every new visit. It has a brand bar, a hero section, six feature cards (URL Security Scanner, File Hash Analyzer, QR Code Generator, QR Code Security Analyzer, CyberGuide AI and Security Learning Center), a How It Works section, an About section with limitations, and a footer. Features and About in the top bar scroll to those sections.
Get Started (in the hero section, or in the final section at the bottom) opens the application on the Overview Dashboard. A feature card's button opens that tool directly; the CyberGuide AI card enters the app with the chat open. The shield navigation button and the CyberGuide AI chat button are part of the application and are not shown on the landing page, so if you cannot see them, press Get Started.
Your place is kept only for the current browser session. Refreshing or reopening the page starts a new session and shows the landing page again; press Get Started to re-enter. There is no separate link back to the landing page from inside the app.
Page: dashboard

## How to generate a QR code
Open QR Code Generator from the shield navigation sidebar. The page runs top to bottom: Content, Preview, setting groups, then Export & Download.
1. Choose a Category and a Content type. Types: URL, Text, Email (optional subject and message), Phone call, SMS, Wi-Fi, WhatsApp chat link, Contact card (vCard), Instagram, Facebook, YouTube, LinkedIn, Other social profile (URL), Business contact (vCard), Link to a hosted file (PDF, Word, Excel, PowerPoint, text, CSV, ZIP, Python or another permitted document), Google Drive share link, and Calendar event.
2. Fill in the fields. The page validates them, shows the exact text that will be encoded (a Wi-Fi password is hidden on screen) and never opens a link.
3. Check the Preview and the read-back check under it.
4. Optionally open the setting groups. Design & Appearance: module shape (square, rounded, dots, diamonds), position-marker shapes and the presets Classic, Rounded, Circular and Modern geometric. Colors & Gradients: color presets, custom colors by picker or hex value, solid, linear, diagonal or radial gradients, and a transparent background. Logo & Branding: a PNG or JPG logo with size and clear space. Frames & CTA: simple border, rounded rectangle, badge, tag or speech bubble with a label such as Scan Me. Technical Settings: error correction L, M, Q or H, quiet zone, and output size from 512 to 4096 px.
5. Choose a download format (PNG, JPG, TIFF, SVG or PDF) and press the download button. Optionally show HTML embed code.
6. Test-scan the downloaded file with a phone before sharing it.
Page: qr_generator

## QR code limitations
A QR code stores text, usually a URL. It cannot contain an entire PDF or DOCX file. To share a document, upload it somewhere that already gives a public link, then use the Link to a hosted file or Google Drive share link type. CyberShield AI does not host files, so it never creates links to local files, and it never opens the links you enter.
Formats: PNG (can be transparent), JPG (never transparent, so the background color fills it), TIFF (lossless raster), SVG (vector) and PDF (vector). SVG and PDF stay vector, but a logo inside them is an embedded bitmap. EPS is not offered because it could not be checked, and background images are not offered because they cannot be made reliably scannable.
Logos must be PNG or JPG up to 1 MB, judged by file content. Error correction H is applied automatically with a logo unless you untick it, and a logo that would cover a position marker, timing pattern or format information is refused. Label text on frames supports letters, digits and basic punctuation, up to 30 characters.
Decorative shapes, gradients and circular outer marker rings can reduce scan reliability. After each change the app reads the picture back with a built-in decoder and reports whether it could be read. That is evidence, not a guarantee for every phone. Circular outer marker rings were not readable in testing and are labelled unverified. Light-on-dark colors and low contrast may not scan on every phone, so the app shows warnings and recommends a test scan.
Page: qr_generator

## How to analyze a suspicious URL
Open URL Security Scanner.
1. Paste the URL. The app never visits it.
2. Press "Analyze URL" to run offline heuristics on the text of the address.
3. Review the signal level and the findings. The link is shown in a defanged form (hxxp and [.]) so it cannot be clicked by accident.
4. Optionally press "Look up existing report" if a VirusTotal key is configured. This sends an encoded form of the URL to VirusTotal to read a report that already exists. It does not request a new scan. If you want a new analysis, open "Request a new analysis", read the privacy notes, tick the confirmation box, and press Submit. Then press "Check analysis status" later. Submitting shares the URL with VirusTotal and its security community, so avoid URLs with private tokens in them.
5. Optionally press "Explain findings with AI" if OpenRouter is configured. This sends the hostname and the finding titles, not the full URL.
6. Follow the recommended actions. When unsure, do not open the link; reach the organization through a website or app you already trust.
Page: url_scanner

## How to read URL heuristic findings
Heuristic findings come from the shape of the URL only. Examples: an IP address instead of a domain, punycode (xn--) hostnames, an '@' that hides the real host, URL shorteners, brand names inside unrelated domains, many subdomains or hyphens, account-related wording, unusual ports, plain http, very long URLs, and redirect URLs inside query strings.
The signal levels are "No strong heuristic signals", "Some suspicious signals" and "Many suspicious signals". None of them means safe or malicious. A clean result can still be a dangerous site, and a flagged result can be legitimate. The registered-domain detection is an approximation and does not use the full Public Suffix List.
Page: url_scanner

## How to interpret a VirusTotal report
A VirusTotal report shows how many security engines labeled the item malicious, suspicious, harmless or undetected, and how many timed out. Malicious means engines flagged it as a threat. Suspicious means weaker or uncertain flags. Undetected means the engine found nothing, which is not the same as confirmed safe. Harmless means the engine considered it clean.
Zero detections do not prove an item is safe. Newly created threats are often not detected yet. "No report found" means VirusTotal has no existing analysis for that item. Looking up only reads existing reports. A new URL or file analysis is sent to VirusTotal only if you explicitly confirm it for that item, so a missing report stays missing until you do. A report with no engine results is pending. Queued or in-progress analyses are not verdicts.
Single-engine detections can be false positives. Look at how many engines agree and the report date.
Page: url_scanner

## How to hash a file and verify a download
Open File Hash Analyzer.
1. Upload a file up to 25 MB. It is hashed locally with SHA-256, SHA-1 and MD5. It is never executed and never uploaded anywhere by hashing.
2. SHA-256 is the primary identifier. Copy it from the code box.
3. To verify a download, paste the hash published by the vendor into "Compare with a known hash". The app tells you whether it matches.
4. Optionally press "Look up existing report" to check the SHA-256 for an existing report. Only the hash is sent, not the file.
5. If VirusTotal has no report, you can optionally upload the file itself under "Upload this file to VirusTotal". This needs your explicit confirmation after you read the privacy notes. The upload limit is 25 MB. The original file name is not sent.
A matching hash proves the file is identical to what the publisher hashed. It does not prove the file is harmless. You can also paste a hash directly to look it up without uploading a file. A pasted hash cannot be uploaded. Hashing and lookup never upload the file. A file is uploaded to VirusTotal only when you tick the confirmation box and press the upload button, and VirusTotal shares uploaded files with its security community, so never upload personal or confidential files.
Page: file_analyzer

## How to inspect a QR code safely
Open QR Code Security Analyzer and upload a PNG, JPG, WebP or BMP image of the code.
1. The app decodes the image locally and shows the content as plain text. It does not open anything.
2. If the content is a URL, the same offline heuristics as the URL Security Scanner run automatically, and you can request a VirusTotal lookup.
3. Wi-Fi, email, phone and SMS codes are labeled by type so you can see what scanning them would do.
Never scan or open codes from unknown sources, and be careful with codes stuck over other codes in public places. If no code is found, try a sharper, well-lit, tightly cropped image.
Page: qr_analyzer

## Security Learning Center
The Security Learning Center has short static lessons: recognizing phishing, reading a URL, hashes and file integrity, QR code risks, interpreting VirusTotal results, passwords and multi-factor authentication, and using this toolkit responsibly. It is reading material, not interactive exercises. The interactive Phishing Awareness Lab is planned.
Page: learning_center

## Cyber Hygiene: security tips for Android, Windows, iOS and macOS
The Cyber Hygiene page (page key cyber_hygiene, in the Protect group of the navigation sidebar) is a static educational reference with practical security habits for four operating systems, shown as four tabs: Android Security, Windows Security, iOS Security and macOS Security. Cards are in two columns on wide screens and one column on phones. Each card explains what a feature is and why it matters. An expander gives step-by-step instructions and a security recommendation. A button opens the vendor's official documentation (Google, Microsoft or Apple help pages); one Android tip, avoiding unknown public Wi-Fi, has no documentation link.
Settings differ by operating-system version, edition, hardware and manufacturer, so a feature may not exist on every device. The page does not scan or change anything on your device, uses no API key, and sends nothing anywhere. Open it from the shield sidebar or from the Open Cyber Hygiene button on the Overview Dashboard. For links, use the URL Security Scanner. For downloads, use the File Hash Analyzer.
Page: cyber_hygiene

## Cyber Hygiene: main recommendations by operating system
Android: update Android and your apps, review app and accessibility permissions, turn on Google Play Protect, use a strong screen lock (a PIN of six or more digits), enable 2-Step Verification, review Google Account security, avoid APKs from untrusted websites, avoid unknown public Wi-Fi, set up Find Hub (formerly Find My Device), and learn to spot malicious apps and suspicious links.
Windows: Windows 10 reached end of support on October 14, 2025, and Microsoft's consumer Extended Security Updates program was scheduled to end on October 13, 2026, so antivirus does not make an unsupported Windows secure. Use Windows 11 where possible. Keep Windows updated, turn on Microsoft Defender Antivirus and Windows Firewall in the Windows Security app, use Windows Hello where the hardware supports it, enable Device Encryption or BitLocker (BitLocker is not available on Windows Home), avoid cracked software, use a standard account for everyday work, recognize phishing and keep backups.
iOS: keep iOS updated with automatic updates, use Face ID or Touch ID with a strong passcode, turn on Apple Account two-factor authentication and Find My, review app permissions, avoid suspicious configuration profiles, review Safari privacy settings, avoid unknown links and install apps from the App Store, and review the devices signed in to your Apple Account.
macOS: keep macOS updated, enable FileVault, configure the firewall, use Gatekeeper, rely on XProtect (it runs automatically), review permissions, use strong passwords and a standard account, turn on Apple Account two-factor authentication, avoid suspicious profiles, keep Time Machine backups, and recognize phishing and malicious downloads.
Page: cyber_hygiene

## Courses: cybersecurity course directory
The Courses page (page key courses, in the Learn group of the navigation sidebar next to the Security Learning Center) is a directory of cybersecurity courses and learning paths from Cisco Networking Academy, IBM SkillsBuild, Google, Microsoft Learn, Fortinet Training Institute and Palo Alto Networks, grouped by provider. Open it from the shield sidebar, or from the Open Courses button on the Overview Dashboard. Each card shows the provider, level, cost (Free, Paid or Unverified), credential, duration, eligibility, a verification status (Verified or Partially verified), a link to the official source page and a button to the provider's official course or catalogue page. You can search by course name and filter by provider, difficulty, cost and credential; Reset filters clears them. Search and filters run locally on built-in data, with no network request.
A digital badge, a completion certificate and a paid professional certification exam are different things, and free training does not include a free exam. Providers change offers at any time, and anything not confirmed is marked Unverified or Not stated, so confirm on the provider's site before enrolling.
Page: courses

## Courses: providers and what is listed
Cisco Networking Academy: Ethical Hacker (free; Cisco digital badge; Cisco's certificate also needs a Capture the Flag challenge in Cisco U.), Junior Cybersecurity Analyst Career Path (free, self-paced, about 120 hours, Cisco badge; the CCST Cybersecurity exam is separate and costs US$125), plus Introduction to Cybersecurity, Networking Essentials and Cybersecurity Essentials (partially verified, linked to Cisco's catalogue). Cybersecurity Essentials is an instructor-led course and is different from the Junior Cybersecurity Analyst Career Path.
IBM SkillsBuild: Cybersecurity Fundamentals (about 7.5 hours, IBM digital badge) and Cybersecurity Fluency Pathway (about 54 hours). Google: the Google Cybersecurity Certificate is a paid Coursera programme, not free; the Google Cloud learning catalogue is linked as a resource only. Microsoft Learn: three learning paths (security, compliance and identity concepts; Microsoft security solutions; Microsoft Entra identity and access); the SC-900 exam is separate and paid. Fortinet: the FCF Cybersecurity pathway (partially verified). Palo Alto Networks: free fundamentals education with a free Beacon account (partially verified; course names and credentials not listed).
Page: courses

## Roadmap: beginner cybersecurity learning path
The Roadmap page (page key roadmap, in the Learn group of the navigation sidebar after the Security Learning Center and Courses) is a step-by-step path for learning cybersecurity from zero. Open it from the shield sidebar, or from the Open Roadmap button on the Overview Dashboard. It has eight stages: Cybersecurity Fundamentals, Computer and Operating System Fundamentals, Networking Fundamentals, Linux and Command-Line Basics, Web Security Fundamentals, Cybersecurity Tools and Practical Skills, Security Operations and Threat Analysis, and Specialization and Career Preparation. A progress strip shows the order, and each stage is a card with an expandable details section: learning objectives, important concepts explained in simple English, skills to develop, recommended topics, practical activities, suggested learning resources, the expected learning outcome and the recommended next stage. Durations are shown as Self-paced.
Each stage has buttons that open the Courses page, the Security Learning Center and related tools. The courses it names are optional suggestions, not requirements, and finishing one does not guarantee a job or a certification. Hands-on practice should only be done on devices and networks you own or have written permission to test.
Page: roadmap

## Roadmap: stages and the resources they connect to
Stage 1 Fundamentals: Learning Center lessons Using this toolkit responsibly, Passwords and multi-factor authentication, Recognizing phishing; courses Introduction to Cybersecurity (Cisco, partially verified), Cybersecurity Fundamentals (IBM SkillsBuild) and the Microsoft Learn security, compliance and identity concepts path; Cyber Hygiene. Stage 2 Computers and OS: topic suggestions and Cyber Hygiene. Stage 3 Networking: Networking Essentials (Cisco, partially verified). Stage 4 Linux and command line: topic suggestions only.
Stage 5 Web security: lessons Reading a URL and Recognizing phishing, and the URL Security Scanner. Stage 6 Tools and practice: lessons Hashes and file integrity, Interpreting VirusTotal results and QR code risks ('quishing'), the File Hash Analyzer and QR Code Security Analyzer, and the Cisco Ethical Hacker course. Stage 7 Security operations: the lesson Interpreting VirusTotal results, the Cisco Junior Cybersecurity Analyst Career Path and the Microsoft Learn path on the capabilities of Microsoft security solutions. Stage 8 Specialization: the paid Google Cybersecurity Certificate and the Fortinet FCF Cybersecurity pathway (partially verified).
Stages without a verified course on the Courses page show topic suggestions instead. Course cost and verification labels come from the Courses page.
Page: roadmap

## Internships: cybersecurity internship directory
The Internships page (page key internships, in the Learn group of the navigation sidebar after Roadmap) is a directory of places to look for cybersecurity internships, with honest labels about what was verified. Open it from the shield sidebar or from the Open Internships button on the Overview Dashboard. Its sections are Government and National Internship Portals, Cybersecurity-Specific Programmes, Internship Discovery Websites, Application Preparation Tips, and Important Safety and Verification Advice. Each card shows the organiser, eligibility, location, format, pay or fee status, duration and certificate where verified, application status, verification status, the last verified date, a source link and an official button. You can search by name and filter by category, location, remote, in-person or hybrid format, paid or unpaid, application status and verification status; Reset filters clears them.
It is not a list of open positions. No entry is marked Applications Open, and no application link is shown unless an official source confirms an active application window. A discovery platform is not an internship provider, a training programme is not an employment internship, a completion certificate is not a professional certification, and fee-based placement services are not free internships. Never pay an unknown recruiter for a guaranteed internship or job.
Page: internships

## Internships: listings and what is verified
Government and national: the AICTE National Internship Portal (a discovery portal run by AICTE in India; availability unconfirmed, and its paid and unpaid mix is only reported by third parties) and CISA Cyber and IT Internships (a US federal agency; U.S. citizenship is required, so it is not open to international students including Indian students; the Cyber and IT Interns programme is described as paid and 10 to 12 weeks; no current window confirmed). Cybersecurity programme: the Gurugram Police Cyber Security Summer Internship (GPCSSI), a training programme organised with Gurugram Police. Its 13th edition applications were announced as open until 6 May 2026 and are closed. Next application cycle not yet officially announced; check official announcements for updates. Its button opens an announcement by Dr. Rakshit Tandon on X, which is not a government portal, and its fee, stipend and certificate are only reported by third parties.
Discovery websites: Simplify, Handshake, Indeed, Glassdoor and LinkedIn are discovery platforms, not providers; the GitHub Awesome Cybersecurity Internships list is community-maintained; API Intern Group (The Intern Group) is a fee-based international placement service marked Paid Programme. Most entries are Partially Verified and CISA is Verified.
Page: internships

## Websites: cybersecurity website directory
The Websites page (page key websites, in the Learn group of the navigation sidebar after Internships) is a curated directory of 32 cybersecurity websites in five categories: Learning, News and Official Advisories, Research and Vulnerability Resources, Practical Labs and Challenges, and Indian Cybersecurity and Digital Safety. Open it from the shield sidebar or from the Open Websites button on the Overview Dashboard. Each card shows who runs the site, its type, main purpose, audience and beginner suitability where supported, access (free, limited or paid), account needs, hands-on labs, certificates or badges, a verification status (Verified, Partially Verified or Access Limited), a source link, the last verified date and an official website button. You can search by name or keyword and filter by category, type of website and verification status; Reset filters clears them.
Safety: use cybersecurity tools and practical labs only in authorised environments, never test systems without permission, and never upload confidential information to public scanning services. Commercial services are labelled, and anything not confirmed is shown as Not stated or Not verified. Links were not live-tested.
Page: websites

## Websites: categories, official sources and safety
Learning: Cisco Networking Academy, IBM SkillsBuild, Microsoft Learn, Fortinet Training Institute, Google Skills and OWASP; course details are on the Courses page. News and advisories: CISA advisories and CERT-In are official advisories, while Krebs on Security, Dark Reading, BleepingComputer and The Hacker News are independent news sites, not official advisories. Research: MITRE ATT&CK, the CVE Program (cve.org), NVD and the CISA Known Exploited Vulnerabilities catalogue are databases or knowledge bases; Shodan is a commercial search engine to use only on systems you own or are authorised to assess; VirusTotal is a public scanning service, so never upload confidential files.
Labs: TryHackMe, Hack The Box, OverTheWire, CyLab Security Academy, PortSwigger Web Security Academy, CyberDefenders and Blue Team Labs Online. Practise only inside their authorised labs. India: the National Cyber Crime Reporting Portal is the official government reporting portal; type cybercrime.gov.in yourself, beware of fake copies and never pay anyone to unblock a device (helpline 1930 is for financial fraud). I4C (its page was not opened, so it is Partially Verified), Cyber Swachhta Kendra, infosecawareness.in, Sanchar Saathi, RBI and NPCI are information, technical or awareness resources, not complaint portals.
Page: websites

## CyberShield Companion: AI learning assistant
CyberShield Companion (key companion, in its own Companion group, listed directly after Platform) is a full-screen AI conversation for cybersecurity learning. Ask it to explain phishing, malware, ransomware, social engineering, encryption, hashing, authentication and safe online habits, in English, Hindi or Hinglish (choose the language at the top). It also explains what the CyberShield AI tools do and what their results mean, and tells you which tool to open. It is different from CyberGuide AI: CyberGuide AI is the small floating helper that explains how to use this app, while the Companion is the dedicated place to learn and ask security questions. The two keep separate conversations.
What it cannot do: it cannot open links, read files, scan QR codes or run any tool, so it never says a URL, file or QR code is safe; use the URL Security Scanner, File Hash Analyzer or QR Code Security Analyzer for real checks. It will not help with hacking accounts, stealing credentials, malware, phishing kits or attacking systems. It is not a security professional or an incident-response service.
Conversations: start with a suggested question or type your own. New conversation moves the current chat to Recent conversations; Clear conversation and Delete all conversations ask for confirmation first. Conversations are kept only in your browser session, are not written to a database or file, and disappear when you refresh. Your message (with secret-like text removed) and recent turns are sent to OpenRouter to generate an answer. It needs OPENROUTER_API_KEY; without it the Companion explains that the AI is not connected and the rest of the app still works.
Page: companion

## Explore: other projects
The Explore page (page key explore, in its own Discover group of the navigation sidebar, between Learn and System) shows three projects by the CyberShield AI author as cards: LearnMate AI (a personalized career-learning pathway agent), LearnMate Analytics AI (placement and structured-data analytics), and Sahay AI (a student wellbeing companion that is not a medical or clinical service). Each card has a photograph, the project name, a description and an Explore Project button that opens the live application in a new browser tab, so CyberShield AI stays open. These are separate projects, not features of CyberShield AI. CyberShield AI does not call them and does not send them any data. Open Explore from the shield sidebar or from the Open Explore button on the Overview Dashboard.
Page: explore

## Cyber Learning Streak: the fire counter
The small fire counter at the top right of the app shows your Cyber Learning Streak: how many calendar days in a row you did a real learning activity. Tap it to see the current streak number and a Monday-to-Sunday week: filled circles are active days, a ring is today, dim circles are missed days and dashed circles are days still to come.
What counts as an active day: a CyberShield Companion question that received a successful AI answer; a completed URL Security Scan; a completed File Hash Analyzer hash; or a completed QR Code Security Analyzer analysis. Several activities on the same day count as one day. Opening screens, refreshing, failed, blocked or empty attempts do not count.
How it is calculated: the streak is the number of consecutive active days ending today. If you were active yesterday but not yet today, the streak is still alive and keeps its number until the day ends; after a whole day with no activity it goes back to 0 and the next activity starts a new streak. Days follow your browser's timezone, or India Standard Time (Asia/Kolkata) if the browser's timezone cannot be read.
Where it is kept: only the list of active dates is saved, in your own browser's localStorage, so it survives refreshes and later visits on the same browser and device. It does not sync to other devices, clearing browser data or private browsing resets it, and if browser storage is blocked it only counts the current session and says so. No message text, URLs, file names, hashes or keys are stored. It is not verified by a server and is not an account or a certificate; it is a personal motivation aid.
Not tracked: opening the Learning Center or marking lessons complete.

## How to configure OpenRouter for CyberGuide AI
CyberGuide AI answers with an AI model through OpenRouter. The only required secret is OPENROUTER_API_KEY. OPENROUTER_MODEL is optional and defaults to openai/gpt-4o-mini. OPENROUTER_BASE_URL is optional and defaults to https://openrouter.ai/api/v1.
Locally, copy .env.example to .env or .streamlit/secrets.toml.example to .streamlit/secrets.toml and fill in the values. On Streamlit Community Cloud, paste the same keys into App settings, then Secrets. Restart or reboot the app after changing secrets. Never commit real keys to GitHub.
Without a key, CyberGuide AI still answers from this documentation but cannot write AI-generated explanations.
Page: settings

## How to configure VirusTotal
The only required secret is VIRUSTOTAL_API_KEY. Create a free VirusTotal account to get a key. Set it as described for OpenRouter: .env or secrets.toml locally, App settings then Secrets on Streamlit Community Cloud.
The free public API allows 4 requests per minute and 500 per day, and may not be used for commercial purposes. The app also applies its own 4 per minute guard. Without a key, the VirusTotal sections show a notice instead of buttons and every local tool still works. Lookups, URL submissions, file uploads and status checks all count toward the same limits.
Page: settings

## Troubleshooting: VirusTotal is not working
CyberGuide AI cannot test your connection. It can only see whether the key is set. Check these in order.
1. Settings & API Configuration shows whether VIRUSTOTAL_API_KEY is detected. If it says not configured, the secret name is wrong or the app was not restarted after adding it. The name must be exactly VIRUSTOTAL_API_KEY.
2. "VirusTotal rejected the API key" means the key is invalid, revoked, or has extra spaces or quotes.
3. A rate-limit message means the free quota (4 per minute, 500 per day) was used. Wait and retry.
4. "No report found" is not an error. VirusTotal has no existing report for that item.
5. Network or timeout messages mean VirusTotal could not be reached from the host running the app.
Page: settings

## Troubleshooting: CyberGuide AI or OpenRouter errors
1. If the answer is labeled "documentation", the AI was not used. The label states the reason, for example the key is missing.
2. "rejected the API key": check OPENROUTER_API_KEY.
3. "rejected the request": OPENROUTER_MODEL is probably not a valid model id on OpenRouter. Pick one from the OpenRouter models list.
4. Rate-limit or timeout messages are temporary. Wait and retry. Local tools are unaffected.
5. Messages over 1000 characters are cut off, and text that looks like a secret is redacted before it is sent.
Page: settings

## Troubleshooting: QR codes and uploads
A generated QR code will not scan: use the button that returns to the most reliable style and colors, raise contrast, avoid inverted colors, keep the quiet zone at 4 or more, use error correction Q or H with a logo, shrink the logo, or shorten the content. The read-back message says whether the built-in decoder could read the design and whether the data pattern is intact. A logo is refused: it is not a PNG or JPG, it is over 1 MB, or it would cover essential parts of a small code; use a smaller logo or longer content. A frame label is refused: it is over 30 characters or uses accents or emoji. A 4096 px raster file does not appear: press the button to prepare it, or choose SVG or PDF. An upload is rejected: the limit is 25 MB for hashing and about 25 megapixels for QR images. A QR image will not decode: use a flat, sharp, well-lit image with the whole code visible.
Page: qr_generator

## Privacy and external data sharing
Local-only operations: URL heuristics, file hashing, QR generation, QR decoding. These send nothing anywhere.
Sent to VirusTotal only when you press a button: a lookup sends a hash or an encoded URL. A new URL analysis sends the URL text, and a new file analysis uploads the file, but only after you tick a confirmation box and press the submit or upload button. Hashing, QR decoding and local heuristics send nothing.
Sent to OpenRouter only when you use CyberGuide AI or "Explain findings with AI": your chat message (secret-like text redacted), recent chat turns, relevant documentation, and for URL explanations the hostname and finding titles. Uploaded files and QR images are never sent.
The app does not store uploads or chat history on a server beyond the active browser session. Do not paste passwords or API keys into any field.
Page: about

## Security limitations
CyberShield AI is educational. URL analysis is heuristic and offline and never visits links. Hashes identify content; they do not decide whether it is malicious. VirusTotal results can lag behind new threats. AI explanations can be wrong and are not scan results. The app does not provide complete protection or guarantee safety.
Page: about

## Run locally and deploy
Local run: install Python 3.10 or newer, create a virtual environment, run pip install -r requirements.txt, then streamlit run streamlit_app.py. Optionally add keys as described in the configuration topics.
Deploy: push the repository to GitHub without secrets, create an app on Streamlit Community Cloud pointing at streamlit_app.py, and paste secrets into App settings. Deployment preparation is included in this project, but whether any particular instance is live can only be confirmed by opening it.
Page: settings

## Planned features
These are planned and not implemented: AI Security Assistant full page, Phishing Awareness Lab, Security Reports (exportable session reports), EPS export and background images for QR codes (deliberately not offered), and uploads larger than 25 MB to VirusTotal. CyberGuide AI cannot perform them today. URL and file submission to VirusTotal do exist, but only on the tool pages and only after your explicit confirmation.
Page: dashboard

## Frequently asked questions
Where are the security tips for my Android phone, Windows PC, iPhone or Mac? On the Cyber Hygiene page, in the Protect group of the shield sidebar.
Where can I find cybersecurity courses and learning paths? On the Courses page, in the Learn group of the shield sidebar.
Where do I start if I am new to cybersecurity? Open the Roadmap page, in the Learn group of the shield sidebar.
Where can I look for cybersecurity internships? On the Internships page, in the Learn group of the shield sidebar.
Where can I find trustworthy cybersecurity websites, labs and Indian reporting portals? On the Websites page, in the Learn group of the shield sidebar.
Why don't I see the shield button or CyberGuide AI? You are on the landing page. Press Get Started to enter the app, where both appear. After a refresh you return to the landing page.
Where did the ☰ Menu go? It was replaced by the 🛡️ shield button, which opens the navigation sidebar.
Can CyberGuide AI scan a URL or run a tool for me? No. It explains how to use the tools and answers from documentation. Scans happen only when you press the buttons on the tool pages.
Does the app open the links I analyze? No, never.
Is a URL with no findings safe? Not necessarily. No heuristic signals is not a safety guarantee.
Can I put a PDF inside a QR code? No. Link to a hosted copy instead.
Does the QR generator send my content anywhere? No. Generation, the preview, the read-back check and every download happen locally.
Which QR download formats exist? PNG, JPG, TIFF, SVG and PDF. SVG and PDF are vector files.
Is a QR code that the app can read back guaranteed to scan? No. It is evidence from one decoder. Test-scan the downloaded file.
Does hashing upload my file? No. Hashing is local.
