# cyberseeker

Personal portfolio and write-up site for **Ahmed Mahmoud (svfear)** — Offensive Security Engineer.

Live: https://svfear.github.io/cyberseeker/

## What is here

| Path | What it is |
| --- | --- |
| `index.html` | Portfolio: hero, about, experience, projects, HTB rank, capabilities, write-up highlights, colophon, contact |
| `writeups.html` | Write-up index with live search, category and tag filters |
| `web-pen-methedology.html` | Web application penetration testing methodology |
| `htb-footprinting-lab-hard.html` | HTB Academy footprinting lab (hard) |
| `htb-footprinting-lab-medium.html` | HTB Academy footprinting lab (medium) |
| `information-gathering-web-skill-assessment.html` | HTB Academy information gathering skills assessment |
| `cat-htb-writeup.html` | Hack The Box Cat (Medium, Linux) machine write-up |
| `administrator-htb-writeup.html` | Hack The Box Administrator (Medium, Windows) machine write-up |
| `smarthire-htb-writeup.html` | Hack The Box SmartHire (Medium, Linux) machine write-up |
| `variatype-htb-writeup.html` | Hack The Box Variatype (Medium, Linux) machine write-up |
| `eureka-htb-writeup.html` | Hack The Box Eureka (Hard, Linux) machine write-up |
| `cowboyhacker.html` | TryHackMe CowBoyHacker walkthrough |
| `fowsniff.html` | TryHackMe FowSniff walkthrough |
| `learn-cybersec.html` | Getting-started guide for beginners |
| `ui.css`, `ui.js` | Shared interface layer: scroll progress, section spy, reveals, counters, write-up search and filters, copy controls, reading time |
| `article.css` | Shared article theme so write-up pages match the main site |
| `assets/`, `assets2/` | Screenshots used by the write-ups |
| `resume.pdf` | CV |
| `ahmed-hero.jpg`, `ahmed-about.jpg` | Photos used in the home page hero and About section |
| `favicon.ico`, `favicon.svg`, `favicon-32.png`, `apple-touch-icon.png`, `cyber-security.png`, `icon-512.png` | Favicons and app icons (SVFEAR mark), referenced by every page and `manifest.json` |
| `manifest.json` | Web app manifest (name, theme colour, icons) |
| `og-image-svfear.png`, `og-writeups-svfear.png` | Social share cards for the home page and the write-ups index (1200x630) |
| `og-administrator.jpg`, `og-cat.jpg`, `og-eureka.jpg`, `og-smarthire.jpg`, `og-variatype.jpg` | Social share cards for each HTB machine write-up (1200x630) |
| `sitemap.xml`, `robots.txt` | Crawler files: every page is listed in the sitemap, all crawling is allowed |
| `googlef2ba1d353c991d65.html` | Google Search Console ownership file (keep) |

## How it is built

Hand-written HTML, CSS and vanilla JavaScript. No framework, no build step, no package manager, no trackers.

- On `writeups.html`, press `/` to focus the write-up search field. Search and category or tag filters update the URL so filtered views can be shared directly.
- Motion respects `prefers-reduced-motion`. Content is visible without JavaScript: the script only adds classes.
- Keyboard: skip link, focus-visible outlines, native control behavior, and `/` to focus write-up search.

## Contact

- Email: ahmedmahmou5577@gmail.com
- GitHub: https://github.com/svfear
- HTB: https://profile.hackthebox.com/profile/019c50c2-1b66-726c-9c02-517ea6343702
- LinkedIn: https://www.linkedin.com/in/ahmed-mahmoud-svfear4036742bb/
