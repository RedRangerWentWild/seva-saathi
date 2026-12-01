# Seva Saathi

A bilingual (English / हिंदी) helper for people at the "last mile" of government services. Student prototype for the *Better Governance* project (Research Pack 4).

## What it does

- **Talk to Saathi** – a scripted voice agent. Speak or type in Hindi or English; it answers out loud. It covers late NREGA wages, failed thumbprints, CSC certificates, overcharging, rejected payments, status checks and making a complaint. It warns if anyone shares an OTP, PIN or Aadhaar number, and hands over to a human after two misunderstood answers.
- **CSC certificate guide** – official fee vs. what people actually pay, documents checklist, steps, what to do when something fails.
- **NREGA wages guide** – the 15-day payment rule, biometric failure alternatives, who to escalate to.
- **Make a record** – turns a spoken complaint into a dated written one, and tracks reference numbers against the deadline.
- **Helping someone** mode with larger text and prompts for a CSC operator, NGO worker or family member.

## How it is built

A single static `index.html`: no build step, no backend, no tracking. Everything a person types stays in their own browser (`localStorage`).

Voice uses the browser's Web Speech API. Voice input works in Chrome and Edge. Voice replies work in most browsers, and Hindi replies need a Hindi voice installed on the device. In other browsers you can type or tap the suggested phrases.

## Run locally

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Deploy

Import this repository in Vercel (Framework preset: **Other**, no build command, output directory `.`).

## Important limits

- The voice agent answers from a fixed script. It is not live AI.
- Fees, timelines and helpline numbers marked **"To verify"** come from research (mostly 2018 surveys in Jharkhand and other states). Check them against your state's official portal before real use.
- It never asks for Aadhaar numbers, bank details, PINs or OTPs. It cannot approve benefits or change government records.

## Evidence

Research Pack 4: Better governance (2 Nov 2026). Mainly Source 2 (CPGRAMS), 3 (Telecom survey), 4 (Common Service Centres), 5 (LibTech NREGA wages), and 6, 7 and 9 (intermediaries and digital verification).
