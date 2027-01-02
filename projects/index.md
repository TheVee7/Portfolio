## Chess Lens

AI · Android

Oct 2026 · Open source · GPL-3.0

https://thevee7.github.io/Portfolio/projects/chess-lens/

I built a free Android app that explains chess mistakes for players who struggle with engine scores.

Players can now review a game and read explanations offline without a Gemini key.

### The problem

A chess engine can tell a beginner that a position is worth +1.8. How does that help them spot what they missed? The free tools I tried showed scores, while the explanations I wanted were behind a paywall.

### My role

I designed and built the Android app independently in Flutter.

### What I built

Players import a saved game in PGN format and replay it move by move. Stockfish 16 analyses the game on the phone. The app labels moves from Best to Blunder and shows accuracy scores and a graph of how the position changed.

### What testing revealed

I tested the app with six or seven players. Without a Gemini API key, players could see the engine analysis but missed the explanations that made it useful.

### Key decisions

I added rules that explain mistakes offline. Players who opt into deeper coaching supply their own key and send game data to Gemini.

I let players choose how many seconds to spend analysing each move. That’s a choice a beginner can make without knowing what engine search depth means.

I left puzzles, game history and iOS out of the first release to finish the review experience.

### Outcome

I released version one as a free, open-source Android app. A player can review a whole game and read basic explanations offline. Bundling Stockfish’s neural network brought the app to about 140 MB.

### What I learned

The most useful test was trying the app without a key. It showed me exactly which part of the experience had to work without AI.

Chess Lens website — https://thevee7.github.io/Chess-lens/

Try the sample review — https://thevee7.github.io/Chess-lens/#review

Download for Android (arm64 APK) — https://github.com/TheVee7/Chess-lens/releases/download/0.1.0/ChessLens-arm64-v8a-release.apk

Demo video — https://youtu.be/hi1pc6OsTMk

GitHub — https://github.com/TheVee7/Chess-lens

Skills · Flutter, Stockfish 16, Offline engine analysis, Gemini API, GPL-3.0

Screenshot of the Chess Lens website. https://thevee7.github.io/Portfolio/assets/images/projects/chess-lens/chess-lens-website.png

Screenshot of the interactive review on the Chess Lens website. https://thevee7.github.io/Portfolio/assets/images/projects/chess-lens/chess-lens-move.png

## CuriousPi

Product discovery

Sep 2025 · Paused

https://thevee7.github.io/Portfolio/projects/curiouspi/

I led a pilot to help children ask better questions. When it proved hard to sell, we tried tutor matching.

The platform reached 20+ tutors at its peak.

### The problem

We thought we could help children ask better questions through hands-on activities. We also needed to find out whether parents would pay for a programme built around curiosity.

### My role

I led an eight-person team for my MBA dissertation. We designed the sessions with an education professor.

### What we tested

We surveyed parents and ran a pilot that included hands-on electronics. We watched how the children’s questions changed as the sessions progressed.

### The numbers

75+ parents surveyed

3 students in the pilot

5 weeks of sessions

### Why we pivoted

All three students finished. We noticed better questions after week three, but a small pilot couldn’t tell us whether we had a business. When we struggled to sell the programme to parents, we changed the offer.

We built a platform where parents could find tutors and qualified students could list their services and get coaching leads.

### Outcome

We paused the project during my internship.

### What I learned

The child attended the session and the parent made the purchase. I needed to test what each of them valued.

CuriousPi on LinkedIn — https://www.linkedin.com/company/curiouspi/

Skills · Product Management, User Research, Program Design, Team Leadership

Photo of the CuriousPi Curiosity Sessions webpage (www.curiouspi.in/curiosity-sessions/; site currently closed). Shows navigation (Home, Find a Tutor, Curiosity Sessions, Work With Us, Blog, Shop, About Us) and the waitlist landing section. https://thevee7.github.io/Portfolio/assets/images/projects/curiouspi/curiouspi-website.jpg

## Compost360

Hardware · ML

2024–2025 · Still a prototype

https://thevee7.github.io/Portfolio/projects/compost360/

I helped build a sensor kit that fits existing composters and shows whether waste is breaking down.

The prototype worked in campus tests and won third prize at the Anveshana regional competition.

### The problem

A pile of waste can look like compost during an inspection. Municipal teams need evidence of decomposition, and the people managing the pile need to know when to intervene.

### My role

I helped build and test the monitoring prototype. My fieldwork with Agra Nagar Nigam gave me a perspective on what inspectors needed to verify.

### What I built

We connected a DS18B20 temperature sensor and a capacitive moisture sensor to an ESP32. A Python and Flask backend used a k-nearest neighbours model to estimate the stage of decomposition from the readings.

### Campus testing

We collected temperature and moisture readings from real compost on the Dayalbagh campus and used them to test the model.

### Key decisions

We designed the kit to fit composters people already owned. It could prompt the operator to turn the pile or adjust moisture, leaving the physical work to them.

### Outcome

The prototype worked in campus tests. We pitched it to municipal officers, but they were transferred before a field pilot could begin.

In 2025, our team won third prize at the Anveshana regional competition. I mentored two school students who presented with us.

### What I learned

The campus test showed we could monitor a pile. We still needed to find out whether inspectors could use those readings in their day-to-day work.

### Extras

Dr. Yogita Jain mentored the project.

Compost360 on GitHub — https://github.com/TheVee7/Compost360

Skills · DS18B20, Capacitive Moisture Sensor, Python / Flask, K-Nearest Neighbors, Prototyping

Compost360 hardware device prototype held in hand. The white enclosure is labeled Cloud storage, Powered by Python, and Wifi Connectivity, with USB power and sensor jumper leads. https://thevee7.github.io/Portfolio/assets/images/projects/compost360/compost360-device.jpg

Award ceremony photo from Anveshana regional (30 Jan 2025), organized by Agastya International Foundation and Synopsys. Shows the team and two mentored school students holding the 3rd Prize cheque for Compost 360 (prize amount blurred). https://thevee7.github.io/Portfolio/assets/images/anveshna-2025.jpg

Media interview photo from Anveshana 2025 with GNS News, Vidhan Kesari, UP Super Fast News 24, and AIN microphones. https://thevee7.github.io/Portfolio/assets/images/projects/compost360/anveshna-2025-interview.jpg

## Second Chance

Partnerships

2023–2024 · Ended

https://thevee7.github.io/Portfolio/projects/second-chance/

I led a campus campaign against litter and recruited three cafés to reward bottle returns.

Students could earn a café discount by returning five bottles in ten days.

### The problem

We wanted students to put discarded bottles in the right bin. Our challenge was to give them a reason to do it repeatedly.

### My role

I started Second Chance and led a team with two other students during my first year at college.

### How it worked

I built the campaign website and ran the online outreach. In our Punar Nirman campaign, students scanned QR codes on the bottle and the bin. Returning five bottles within ten days earned a café discount on their phone.

### The numbers

3 local café partners

500+ combined reach across the blog and social platforms

### The café pitch

I visited local cafés, ordered coffee and pitched the idea when the bill arrived. My offer was simple. A student with ten places to choose from now had a reason to pick theirs.

### Outcome

The college banned mobile phones, which students needed to scan the codes and receive coupons. Reach fell and we ended the campaign.

### What I learned

I learned to pitch the partnership from the café owner’s point of view. The discount made sense when I could explain how it might bring in a customer.

Second Chance Website — https://secondchancedei.wixsite.com/secondchance

Skills · Campaigns, Digital Outreach, Partnerships

Printed campus poster for Second Chance showing News and Updates, Blogs and Articles, Video and Media, Interactive Campaigns, Online Store, the Punar Nirman flow (5 bottles within 10 days for discount coupons), Instagram @secondchance.dei, email secondchance.dei@gmail.com, team (Varun, Anushka, Chandrakant), and co-ordinator Prof Soami P. Satsangee. https://thevee7.github.io/Portfolio/assets/images/projects/second-chance/second-chance-poster.jpg

## E-commerce analysis

SQL · Analytics

2026 · Practice project

https://thevee7.github.io/Portfolio/projects/data-analytics/

I analysed 585K online orders to find where purchases fell through and how much they were worth.

Cancellations accounted for PKR 2.91 billion in order value.

### The problem

How much of the value of orders placed on a Pakistani e-commerce platform came from completed purchases? I wanted to see where cancellations and refunds made the biggest difference.

### My role

I analysed a public Kaggle dataset independently as a practice project.

### What I analysed

I checked missing values, prices, discounts and order totals in Excel. In MySQL, I grouped orders by status, payment method, category and discount range, and looked at repeat buyers.

I used Python and Power BI to visualise the results and put the findings into a 12-slide report.

### The numbers

585K orders

115,327 customers

15 product categories

18 payment methods

### How I compared orders

I compared the proportion of orders completed with their total value. That helped me spot categories with high sales where many orders still fell through.

### Outcome

Completed orders totalled PKR 1.64 billion. About PKR 3.39 billion in order value fell outside that group, including PKR 2.91 billion in cancellations and PKR 453.1 million in refunds.

Mobiles and tablets accounted for PKR 624.5 million in completed orders, yet only 43% of orders in that category were completed. Completion also varied by payment method, from 71% for cash on delivery to 33% for Easypay.

### What I learned

I’d investigate the payment flow before recommending a change. These comparisons show where orders fell through, but the data alone can’t tell me why.

GitHub Repo (PPTX + SQL + README) — https://github.com/TheVee7/Pakistan-E-Commerce-Analytics-Project

Power BI Dashboard — https://vs8273-my.sharepoint.com/:u:/g/personal/vee_vs8273_onmicrosoft_com/IQCY4ntiIDKkT4RnAsXKwAXzAUYOLvnpdbog2DCiqA9Mcp8?e=caZTmK

Skills · SQL (MySQL), Python (Pandas, Matplotlib), Power BI, Excel

## The Helping App

Peer marketplace

2023–2024 · Launched

https://thevee7.github.io/Portfolio/projects/the-helping-app/

I built an app and website to match students who needed project help with peers who could offer it.

The platform supported 150+ students and onboarded 20+ student providers.

### The problem

Students needed help with college projects, but finding a peer who could handle a particular request was difficult.

### My role

I started The Helping App, identified the kinds of requests students had and took the service through launch.

### What I built

I built the app and website around matching each request with a student who could help. I also recruited students to offer their skills on the platform.

### Outcome

150+ students supported

20+ student providers onboarded

### What I learned

I had to work on both sides of the match. Knowing what students were asking for helped me decide which peers to bring on board.

GitHub — https://github.com/TheVee7/web-app-

Skills · Product Ideation, User Research, App + Web Launch

The Helping App brand logo: yellow background with black lettering reading THE HELPING APP (HELPING in white inside a black box). https://thevee7.github.io/Portfolio/assets/images/projects/the-helping-app/the-helping-app-logo.jpg

## BamBeats

Physical products

Aug–Dec 2024 · Completed

https://thevee7.github.io/Portfolio/projects/bambeats/

I sourced local bamboo and tested speakers we built from discarded electronics to reduce e-waste.

We built working speakers without using virgin materials.

### The problem

Repairable speakers can end up as electronic waste even when their components still work. We wanted to see what we could build from those parts.

### My role

I handled procurement, vendor communication and product testing for BamBeats.

### What I built

We paired salvaged speaker components with locally sourced bamboo. I worked with vendors to source the materials and tested the speakers we assembled.

### What I learned

When I’m designing around reused parts, I need to know what I can source and test before settling on a design.

BamBeat on GitHub — https://github.com/TheVee7/BamBeat

Skills · Circular Design, Testing, Procurement, Vendor Ops

## MotionAI

Python · Automation

2024 · Hobby project

https://thevee7.github.io/Portfolio/projects/motion-ai/

I built a Python assistant to cut down on switching apps for everyday searches, notes and music.

I could search, take notes and control music from one assistant.

### The problem

I kept switching tools for small tasks like looking something up, making a note or playing music.

### My role

I built MotionAI on my own as a personal Python project.

### What I built

I brought search, note-taking and music controls into one assistant and automated the steps I repeated in my daily routine.

### What I learned

To decide what to automate, I started by asking which steps I repeated every day.

AI-assistant-Motion-AI- on GitHub — https://github.com/TheVee7/AI-assistant-Motion-AI-

Skills · Python, AI Automation
